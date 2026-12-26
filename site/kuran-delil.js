(()=>{
 'use strict';
 const el=id=>document.getElementById(id);
 const buttons=Array.from(el('letter-grid').querySelectorAll('button'));
 const rows=Array.from(el('delil').querySelectorAll('[data-seq]'));
 function select(active){
  const l=active?.dataset.ltr;
  for(const b of buttons)b.setAttribute('aria-pressed',String(b===active));
  for(const r of rows)r.hidden=!!l&&!r.dataset.seq.includes(l);
  const count=rows.filter(r=>!r.hidden).length;
  el('letter-hits').textContent=l?l+' · '+count+' sûre başlangıcında geçiyor.':count+' sûre · '+buttons.length+' farklı harf';
 }
 for(const b of buttons)b.addEventListener('click',()=>select(b));
 el('letter-all').addEventListener('click',()=>select());
 el('letter-tools').hidden=false;
})();