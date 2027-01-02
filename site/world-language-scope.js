/* Open-ended language inventory. Catalogue rows never grant translation/publication status. */
(function(root){
 'use strict';
 const categories=new Set(['living|individual','ancient|individual','extinct|individual','historical|individual','constructed|individual','living|macrolanguage','special|special']);
 const validName=s=>typeof s==='string'&&s.trim()&&s.length<=200&&!/[\u0000-\u001f\u007f-\u009f\u202a-\u202e\u2066-\u2069]/u.test(s);
 function parse(c,p){
  if(!c||!Array.isArray(c.rows)||!p||p.ultimate_scope!=='all_world_languages'||p.fixed_target_limit!==null||p.catalog_is_snapshot_not_ceiling!==true||
   p.default_evidence_status!=='not_registered'||p.verified_complete_languages!==null||p.verified_published_languages!==null)throw Error('invalid world policy');
  if(JSON.stringify(c.columns)!==JSON.stringify(['iso6393','referenceName','type','scope','iso6391']))throw Error('invalid columns');
  if(!p.catalog||p.catalog.upstream_blob!==c.upstreamBlob||p.catalog.snapshot!==c.snapshot)throw Error('catalog version mismatch');
  const first=p.initial_delivery_wave,byId=new Set(),firstIds=new Set(first.ids);
  if(firstIds.size!==first.ids.length||firstIds.size!==first.iso_identities)throw Error('invalid delivery wave');
  const counts={catalog_records:0,individual_languages:0,living_individual_languages:0,historical_individual_languages:0,ancient_individual_languages:0,extinct_individual_languages:0,constructed_individual_languages:0,macrolanguage_groups:0,special_codes_not_languages:0};
  let initialIndividuals=0,initialMacros=0;
  const rows=c.rows.map(r=>{
   if(!Array.isArray(r)||r.length!==5||typeof r[0]!=='string'||!(/^[a-z]{3}$/).test(r[0])||byId.has(r[0])||!validName(r[1])||!categories.has(r[2]+'|'+r[3])||(r[4]!==null&&(typeof r[4]!=='string'||!(/^[a-z]{2}$/).test(r[4]))))throw Error('invalid language record');
   byId.add(r[0]);counts.catalog_records++;
   if(r[3]==='individual'){counts.individual_languages++;counts[r[2]+'_individual_languages']++;if(firstIds.has(r[0]))initialIndividuals++}
   else if(r[3]==='macrolanguage'){counts.macrolanguage_groups++;if(firstIds.has(r[0]))initialMacros++}
   else{counts.special_codes_not_languages++;if(firstIds.has(r[0]))throw Error('special code in delivery wave')}
   return {id:r[0],name:r[1],type:r[2],scope:r[3],short:r[4],initial:firstIds.has(r[0])};
  });
  if([...firstIds].some(i=>!byId.has(i))||first.individual_identities!==initialIndividuals||first.macrolanguage_identities!==initialMacros)throw Error('initial wave drift');
  for(const k of Object.keys(counts))if(counts[k]!==p.snapshot_counts[k])throw Error('catalog count drift');
  return {counts,rows:rows.filter(r=>r.scope!=='special')};
 }
 const norm=s=>String(s).normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
 function filter(rows,q,type,stage){
  const terms=norm(q).trim().split(/\s+/u).filter(Boolean);
  return rows.filter(r=>(type==='all'||(type==='macro'?r.scope==='macrolanguage':r.scope==='individual'&&r.type===type))&&
    (stage==='all'||(stage==='initial'?r.initial:stage==='other'?!r.initial:false))&&
    terms.every(t=>norm([r.name,r.id,r.short||''].join(' ')).includes(t)));
 }
 if(typeof module==='object'&&module.exports)module.exports={parse,filter};
 if(!root.document)return;
 const d=root.document,$=id=>d.getElementById(id);
 const area=$('all-language-inventory');if(!area)return;
 const controls=['all-language-query','all-language-type','all-language-stage','all-language-clear'].map($);
 const [q,type,stage,clear]=controls,prev=$('all-language-prev'),next=$('all-language-next'),list=$('all-language-results'),status=$('all-language-status');
 const labels={living:'Yaşayan / Living',ancient:'Antik / Ancient',historical:'Tarihî / Historical',extinct:'Nesli tükenmiş / Extinct',constructed:'Yapılandırılmış / Constructed'};
 const get=async path=>{const r=await fetch(path,{credentials:'same-origin',cache:'no-cache'});if(!r.ok)throw Error('unavailable');return r.json()};
 Promise.all([get('/locales/world-catalog.json'),get('/locales/world-language-scope.json')]).then(([c,p])=>{
  const {counts,rows}=parse(c,p);$('all-language-individual').textContent=String(counts.individual_languages);
  $('all-language-living').textContent=String(counts.living_individual_languages);
  $('all-language-macro').textContent=String(counts.macrolanguage_groups);
  $('all-language-other').textContent=String(counts.individual_languages-counts.living_individual_languages);
  let page=0;const size=30;
  const element=(tag,txt,cls)=>{const el=d.createElement(tag);el.textContent=txt;if(cls)el.className=cls;return el};
  function render(){
   const hits=filter(rows,q.value,type.value,stage.value),last=Math.max(0,Math.ceil(hits.length/size)-1);
   page=Math.min(Math.max(page,0),last);list.replaceChildren();list.start=page*size+1;
   for(const r of hits.slice(page*size,(page+1)*size)){
    const li=element('li','','world-language');const title=element('strong',r.name,'world-name');title.dir='auto';li.append(title);
    li.append(element('span','ISO '+r.id+(r.short?' · '+r.short:'')+' · '+(r.scope==='macrolanguage'?'Makro dil grubu / Language group':labels[r.type]),'world-code'));
    li.append(element('span',r.initial?'İlk teslim dalgası / Initial wave':'Kapsamda, kanıt bekleniyor / In scope, evidence pending','world-state'));
    li.append(element('small','Tam içerik ve yayın doğrulanmadı / Full content and release not verified'));
    list.append(li);
   }
   status.textContent=hits.length+' / '+rows.length+' kayıt / records · '+(hits.length?'Sayfa / Page '+(page+1)+' / '+(last+1):'Sonuç yok / No results');
   prev.disabled=page===0;next.disabled=page===last;
  }
  controls.forEach(el=>el.disabled=false);
  q.addEventListener('input',()=>{page=0;render()});[type,stage].forEach(el=>el.addEventListener('change',()=>{page=0;render()}));
  clear.addEventListener('click',()=>{q.value='';type.value='all';stage.value='all';page=0;render();q.focus()});
  prev.addEventListener('click',()=>{page--;render();list.focus()});next.addEventListener('click',()=>{page++;render();list.focus()});
  render();
 }).catch(()=>{status.textContent='Dünya dil kataloğu doğrulanamadı. / World language inventory could not be verified.'});
})(typeof globalThis==='object'?globalThis:this);
