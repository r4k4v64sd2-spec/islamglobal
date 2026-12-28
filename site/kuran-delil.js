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

(()=>{
 'use strict';
 const nav=document.getElementById('hk-tools');
 const controls=Array.from(nav.querySelectorAll('[data-hk]'));
 const rows=Array.from(document.querySelectorAll('#hak [data-lawpair]'));
 function apply(button){
  for(const b of controls)b.setAttribute('aria-pressed',String(b===button));
  const key=button.dataset.hk;
  for(const card of rows)card.hidden=key!=='all'&&card.dataset.lawpair!==key;
  document.getElementById('hk-hits').textContent=rows.filter(r=>!r.hidden).length+' soru · '+button.textContent;
 }
 for(const b of controls)b.addEventListener('click',()=>apply(b));
 nav.hidden=false;
 const net=document.getElementById('net-step');
 function compare(){
  const n=Number(net.value);
  if(![120,240,480].includes(n))return;
  const first=n/8,rest=(n-first)/3,second=n/4,each=(n-second)/2;
  if(first+3*rest!==n||second+2*each!==n)return;
  const put=(id,t)=>{document.getElementById(id).textContent=t;};
  put('net-size',n+' birim');
  put('fiqh-out','Eş '+first+' · Oğul '+2*rest+' · Kız '+rest);
  put('legal-out','Eş '+second+' · Oğul '+each+' · Kız '+each);
 }
 net.addEventListener('change',compare);
 compare();
 document.getElementById('net-tools').hidden=false;
})();

(()=>{
 'use strict';
 const nav=document.getElementById('iz-tools');
 const controls=Array.from(nav.querySelectorAll('[data-iz]'));
 const rows=Array.from(document.querySelectorAll('#iz [data-readpair]'));
 function apply(button){
  for(const b of controls)b.setAttribute('aria-pressed',String(b===button));
  const key=button.dataset.iz;
  for(const card of rows)card.hidden=key!=='all'&&card.dataset.readpair!==key;
  document.getElementById('iz-hits').textContent=rows.filter(r=>!r.hidden).length+' soru · '+button.textContent;
 }
 for(const b of controls)b.addEventListener('click',()=>apply(b));
 nav.hidden=false;
})();

(()=>{
 'use strict';
 const nav=document.getElementById('ufuk-tools');
 const controls=Array.from(nav.querySelectorAll('[data-ufuk]'));
 const rows=Array.from(document.querySelectorAll('#ufuk [data-skypair]'));
 function apply(button){
  for(const b of controls)b.setAttribute('aria-pressed',String(b===button));
  const key=button.dataset.ufuk;
  for(const card of rows)card.hidden=key!=='all'&&card.dataset.skypair!==key;
  document.getElementById('ufuk-hits').textContent=rows.filter(r=>!r.hidden).length+' soru · '+button.textContent;
 }
 for(const b of controls)b.addEventListener('click',()=>apply(b));
 nav.hidden=false;
})();

(()=>{
 const input=document.getElementById('sky-input'),result=document.getElementById('sky-result');
 if(!input||!result)return;
 function show(){
  const k=Number(input.value),sq=k*k;
  const pct=(100/sq).toLocaleString('tr-TR',{maximumFractionDigits:2});
  result.textContent=k+' kat uzaklık · 1/'+sq+' ışık · %'+pct;
  input.setAttribute('aria-valuetext',k+' kat uzaklık');
  document.querySelectorAll('.sky-orbit i').forEach((v,i)=>v.classList.toggle('chosen',i+1===k));
 }
 input.addEventListener('input',show);input.addEventListener('change',show);show();
 document.getElementById('sky-controls').hidden=false;
})();
(()=>{
 'use strict';
 const nav=document.getElementById('pusula-tools');
 const controls=Array.from(nav.querySelectorAll('[data-pusula]'));
 const rows=Array.from(document.querySelectorAll('#pusula [data-tracepair]'));
 function apply(button){
  for(const b of controls)b.setAttribute('aria-pressed',String(b===button));
  const key=button.dataset.pusula;
  for(const card of rows)card.hidden=key!=='all'&&card.dataset.tracepair!==key;
  document.getElementById('pusula-hits').textContent=rows.filter(r=>!r.hidden).length+' soru · '+button.textContent;
 }
 for(const b of controls)b.addEventListener('click',()=>apply(b));
 nav.hidden=false;
})();

(()=>{
 'use strict';
 const root=document.getElementById('iz-sur');
 if(!root)return;
 const choices=[...root.querySelectorAll('button[data-roots]')];
 const answer=root.querySelector('#trail-feedback'),initial=answer.textContent;
 const hints={
  '1':'C kaydında öğrenci kendi sayımını yapıyor. Onu ayrıca düşün.',
  '2':'Doğru. A ve B aynı bülteni kullandı. C ayrı bir gözleme dayanıyor. Sayılar farklıysa tarihleri ve ölçütleri karşılaştır.',
  '3':'Üç yazı var. A ile B kartlarını açıp bülten numaralarını karşılaştır.'
 };
 function choose(value){
  for(const b of choices)b.setAttribute('aria-pressed',String(b.dataset.roots===value));
  answer.textContent=hints[value]||initial;
  answer.dataset.solved=String(value==='2');
 }
 for(const b of choices)b.addEventListener('click',()=>choose(b.dataset.roots));
 choose('');
 root.querySelector('#trail-reset').addEventListener('click',()=>{
  root.querySelectorAll('details').forEach(d=>d.open=false);choose('');
  root.querySelector('summary').focus();
 });
 root.querySelector('#trail-interactive').hidden=false;
})();