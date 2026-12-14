(()=> {
const $=id=>document.getElementById(id),q=$('world-query'),type=$('world-type'),list=$('world-results'),status=$('world-status'),prev=$('world-prev'),next=$('world-next');
if(!q||!type||!list||!status||!prev||!next)return;
const norm=s=>String(s).toLowerCase().normalize('NFKD').replace(/\p{M}/gu,'').replace(/ı/g,'i');
fetch('/locales/current-languages.json').then(r=>{if(!r.ok)throw Error('catalog unavailable');return r.json()}).then(d=>{
let page=0;const size=50;const rows=d.rows.map(row=>({row,key:norm([row.tag,row.name,row.iso6393].join(' '))}));
function render(){
 const terms=norm(q.value).trim().split(/\s+/).filter(Boolean);
 const hits=rows.filter(x=>(type.value==='all'||x.row.level===type.value)&&terms.every(t=>x.key.includes(t)));
 const max=Math.max(0,Math.ceil(hits.length/size)-1);page=Math.max(0,Math.min(page,max));list.replaceChildren();list.start=page*size+1;
 for(const {row:r} of hits.slice(page*size,(page+1)*size)){
 const li=document.createElement('li'),b=document.createElement('strong');b.textContent=r.name+' ('+r.tag+')';li.append(b,document.createTextNode(' — '+r.level+' · '));
 if(!r.existingGuide)li.append(document.createTextNode('Çeviri bekliyor / Translation pending'));
 else{const a=document.createElement('a');a.href=r.tag==='tr'?'/':r.tag==='en'?'/en':'/locale?lang='+encodeURIComponent(r.tag);a.textContent='Mevcut rehber / Existing guide';li.append(a);}
 list.append(li);}
 status.textContent=hits.length+' / '+rows.length+' hedef / targets · '+(hits.length?'Sayfa / Page '+(page+1)+' / '+(max+1):'Sonuç yok / No results');
 prev.disabled=page===0;next.disabled=page===max;
}
q.disabled=false;type.disabled=false;q.addEventListener('input',()=>{page=0;render()});type.addEventListener('change',()=>{page=0;render()});prev.addEventListener('click',()=>{page--;render()});next.addEventListener('click',()=>{page++;render()});render();
}).catch(()=>{status.textContent='Katalog yüklenemedi. JSON bağlantısını deneyin. / Catalog unavailable. Try the JSON link.'});
})();