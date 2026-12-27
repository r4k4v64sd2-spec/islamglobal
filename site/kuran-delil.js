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
(()=>{
 'use strict';
 const tools=document.getElementById('sf-tools'),cards=Array.from(document.querySelectorAll('#sofra [data-scope]'));
 const controls=Array.from(tools.querySelectorAll('[data-sf]'));
 function choose(target){
  const key=target.dataset.sf;
  let count=0;
  for(const b of controls)b.setAttribute('aria-pressed',String(b===target));
  for(const card of cards){
   card.hidden=key!=='all'&&card.dataset.scope!==key;
   if(!card.hidden)count++;
  }
  document.getElementById('sf-hits').textContent=count+' âyet · '+target.textContent;
 }
 for(const b of controls)b.addEventListener('click',()=>choose(b));
 tools.hidden=false;
})();

(()=>{
 'use strict';
 const nav=document.getElementById('em-tools');
 const controls=Array.from(nav.querySelectorAll('[data-em]'));
 const rows=Array.from(document.querySelectorAll('#emek [data-pair]'));
 function apply(button){
  for(const b of controls)b.setAttribute('aria-pressed',String(b===button));
  const key=button.dataset.em;
  for(const card of rows)card.hidden=key!=='all'&&card.dataset.pair!==key;
  document.getElementById('em-hits').textContent=rows.filter(r=>!r.hidden).length+' soru · '+button.textContent;
 }
 for(const b of controls)b.addEventListener('click',()=>apply(b));
 nav.hidden=false;
})();
