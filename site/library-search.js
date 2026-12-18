(()=>{
 const $=id=>document.getElementById(id);
 const list=$('library-catalog'),controls=$('library-controls'),query=$('library-query'),clear=$('library-clear'),count=$('library-count');
 if(!list||!controls||!query||!clear||!count)return;
 const norm=s=>s.toLocaleLowerCase('tr').normalize('NFKD').replace(/\p{M}/gu,'').replace(/[ı]/g,'i').replace(/[أإآ]/g,'ا').trim();
 const rows=Array.from(list.querySelectorAll('li'),el=>{const link=el.querySelector('a[href]');let domain='';try{const u=new URL(link?.getAttribute('href'));if(u.protocol==='https:'&&!u.username&&!u.password)domain=u.hostname}catch{}return {el,key:norm(el.textContent+' '+domain),link}});
 const panel=$('library-saved-controls'),only=$('library-saved-only'),reset=$('library-reset'),status=$('library-saved-status');
 const key='islamglobal-library-saved-v1';
 const valid=new Set(rows.map(r=>r.link?.getAttribute('href')).filter(x=>x&&x.startsWith('https://')));
 let saved=new Set(),available=false;
 function read(){
  const raw=localStorage.getItem(key);
  if(raw===null)return new Set();
  const data=JSON.parse(raw);
  if(!Array.isArray(data)||!data.every(x=>typeof x==='string'))throw Error('Invalid list');
  // Keep retired catalogue entries in storage; a routine toggle must not erase them.
  return new Set(data);
 }
 function apply(){
  const terms=norm(query.value).split(/\s+/).filter(Boolean);let n=0;
  for(const r of rows){const match=terms.every(t=>r.key.includes(t))&&(!only?.checked||saved.has(r.id));r.el.hidden=!match;if(match)n++;}
  count.textContent=n+' / '+rows.length+' kayıt'+(n===0?' — Eşleşme bulunamadı.':'');
 }
 function notice(msg){if(status){const visible=[...saved].filter(x=>valid.has(x)).length,retired=saved.size-visible;status.textContent=msg||visible+' kaynak bu cihazdaki listenizde.'+(retired?' '+retired+' eski katalog kaydı korunuyor; yalnız listeyi temizleme işlemi bunları kaldırır.':'');}}
 function refresh(){
  // Drop only the stale in-memory selection when storage cannot be verified.
  if(!available)saved.clear();
  for(const r of rows)if(r.button){const active=saved.has(r.id);r.button.disabled=!available;r.button.setAttribute('aria-pressed',String(active));r.button.textContent=!available?'Liste kullanılamıyor':active?'Listemde ✓':'Listeye ekle';}
  if(only){only.disabled=!available;if(!available)only.checked=false;}apply();
 }
 function load(){try{saved=read();available=true;notice();}catch{available=false;notice('Liste okunamadı. Temizleyip yeniden deneyebilirsiniz.');}refresh();}
 function persist(next){
  try{if(next.size)localStorage.setItem(key,JSON.stringify([...next]));else localStorage.removeItem(key);saved=next;available=true;notice();}
  catch{available=false;notice('Liste kaydedilemedi. Kaynak araması çalışmaya devam eder.');}
  refresh();
 }
 if(panel&&only&&reset&&status){
  for(const r of rows){
   r.id=r.link?.getAttribute('href');if(!valid.has(r.id))continue;
   const b=document.createElement('button');b.type='button';b.setAttribute('aria-label',r.link.textContent.trim()+' — okuma listesi');
   b.style.marginInlineStart='.5rem';b.style.minHeight='44px';b.style.maxWidth='100%';b.style.whiteSpace='normal';r.button=b;r.el.append(' ',b);
   b.addEventListener('click',()=>{
    if(!available)return;
    let next;try{next=read();}catch{available=false;notice('Liste okunamadı. Temizleyip yeniden deneyebilirsiniz.');refresh();return;}
    if(next.has(r.id))next.delete(r.id);else next.add(r.id);persist(next);
   });
  }
  reset.addEventListener('click',()=>{if(!window.confirm('Bu cihazdaki kaynak listeniz temizlensin mi?'))return;only.checked=false;persist(new Set());});only.addEventListener('change',apply);
  window.addEventListener('storage',e=>{if(e.key===key||e.key===null)load();});
  window.addEventListener('pageshow',load);
  load();panel.hidden=false;
 }
 query.addEventListener('input',apply);clear.addEventListener('click',()=>{query.value='';apply();query.focus();});apply();controls.hidden=false;
})();
