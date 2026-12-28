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
(()=>{
 'use strict';
 const nav=document.getElementById('omur-tools');
 const controls=Array.from(nav.querySelectorAll('[data-omur]'));
 const rows=Array.from(document.querySelectorAll('#omur [data-lifepair]'));
 function apply(button){
  for(const b of controls)b.setAttribute('aria-pressed',String(b===button));
  const key=button.dataset.omur;
  for(const card of rows)card.hidden=key!=='all'&&card.dataset.lifepair!==key;
  document.getElementById('omur-hits').textContent=rows.filter(r=>!r.hidden).length+' soru · '+button.textContent;
 }
 for(const b of controls)b.addEventListener('click',()=>apply(b));
 nav.hidden=false;
})();

(()=>{
 'use strict';
 const section=document.getElementById('yakin');
 if(!section)return;
 const data=[
  ['Bugün kimseyle görüşecek hâlim yok.','Zaten yakındayım. Beş dakika uğrarım.','Anlıyorum. Dinlen. İstersen sonra yazışırız.',1,'Ziyaretin kısalığı kişinin izin verdiği anlamına gelmez.','Dinlenme isteğini duydun ve görüşme zamanını ona bıraktın.','/cenaze-dersleri.html#hasta-ziyareti','IG-42-T003','Hasta ziyareti'],
  ['Eve gelecek kişiyi kendim seçmek istiyorum.','İstersen seçeneklere birlikte bakalım.','Yorulma diye birini çoktan seçtim.',0,'Kararı ona bıraktın. İsterse seçenekleri karşılaştırırken yanında olabilirsin.','Yardım niyetin olsa da seçme hakkını atladın. Önce tercihini sor.','/omur-dersleri.html#bakim-sorumlulugu','IG-41-T007','Bakım sorumluluğu'],
  ['Bugün konuşmak istemiyorum.','Ne olduğunu şimdi anlatırsan rahatlarsın.','Başın sağ olsun. Dilediğin zaman buradayım.',1,'İyi geleceğini tahmin ediyorsun ama konuşmayı seçmek ona ait.','Anlatma zorunluluğu yüklemeden yanında olduğunu söyledin.','/cenaze-dersleri.html#taziye','IG-42-T006','Taziye']
 ];
 const $=q=>section.querySelector(q);
 const topics=[...section.querySelectorAll('[data-yk]')],choices=[...section.querySelectorAll('[data-reply]')];
 let current;
 function open(i){
  current=data[i];
  topics.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));
  choices.forEach((b,j)=>{b.textContent=current[1+j];b.setAttribute('aria-pressed','false')});
  $('#yk-voice').textContent='“'+current[0]+'”';
  $('#yk-note').textContent='İki cevabı da deneyebilirsin.';
  $('#yk-note').removeAttribute('data-fit');
  $('#yk-link').href=section.hasAttribute('data-portable')?'#'+current[7]:current[6];
  $('#yk-link').textContent=current[8]+' →';
 }
 topics.forEach((b,i)=>b.addEventListener('click',()=>open(i)));
 choices.forEach((b,i)=>b.addEventListener('click',()=>{
  choices.forEach((other,j)=>other.setAttribute('aria-pressed',String(i===j)));
  $('#yk-note').textContent=current[4+i];
  $('#yk-note').dataset.fit=String(current[3]===i);
 }));
 $('#yk-clear').addEventListener('click',()=>{open(0);$('#yk-all').open=false;topics[0].focus()});
 open(0);$('#yk-tools').hidden=false;
})();

(()=>{
 'use strict';
 const nav=document.getElementById('deliller-tools');
 const controls=Array.from(nav.querySelectorAll('[data-deliller]'));
 const rows=Array.from(document.querySelectorAll('#deliller [data-currentpair]'));
 function apply(button){
  for(const b of controls)b.setAttribute('aria-pressed',String(b===button));
  const key=button.dataset.deliller;
  for(const card of rows)card.hidden=key!=='all'&&card.dataset.currentpair!==key;
  document.getElementById('deliller-hits').textContent=rows.filter(r=>!r.hidden).length+' soru · '+button.textContent;
 }
 for(const b of controls)b.addEventListener('click',()=>apply(b));
 nav.hidden=false;
})();

(()=>{
 'use strict';
 const root=document.getElementById('dayanak');
 if(!root)return;
 const cases=[
  ['“Bu hesabı on bin kişi paylaştı. Rivayetten kıyametin gününü bulmuşlar.”','İlk paylaşımı kaç kişi beğendi?','Asıl metinde tarih hangi ifadeye dayanıyor?',1,'Çok sayıda kişi aynı kaynağı aktarabilir. Paylaşım sayısı bu tarihi doğrulamaz.','Metni, açıklamayı ve sonradan yapılan hesabı ayırabilirsin. Kaynakta gün belirtilmiyorsa tarih ekleme.','/ahiret-dersleri.html#kiyamet-tarihi','IG-43-T010','Kıyamet tarihi'],
  ['“İki sayfa için anlaştık. Yeni mesajda altı sayfa daha isteniyor.”','Ek işi, bedeli ve zamanı iki taraf da kabul etti mi?','Mesaj akşam mı geldi?',0,'Teklif ile kabulü ayırdın. İşi büyütmeden önce yeni kapsamı iki taraf da netleştirsin.','Zaman kaydı yararlı olabilir. Yine de diğer tarafın neyi kabul ettiğini göstermiyor.','/guncel-fikih-dersleri.html#calisma-hayati','IG-44-T004','Çalışma hayatı'],
  ['“Amacımız yalnızca otuz sandalyenin kaçının boş olduğunu bilmek.”','Kimlik belgesini hangi biçimde saklayalım?','Kişileri tanımadan koltukları sayabilir miyiz?',1,'Önce kimlik belgesine ihtiyaç olup olmadığını sorgula. Belgeyi saklamanın kendisi risk doğurabilir.','İsimsiz bir sayaç yeterli olabilir. Yeni bir amaç eklenirse gerekliliği ayrıca değerlendir.','/guncel-fikih-dersleri.html#kisisel-veriler','IG-44-T009','Kişisel veriler']
 ];
 const find=id=>root.querySelector('#dy-'+id);
 const tabs=Array.from(find('stops').querySelectorAll('button')),answers=Array.from(root.querySelectorAll('.dy-answers button'));
 let current;
 function choose(n){
  current=cases[n];
  tabs.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===n)));
  answers.forEach((b,i)=>{b.setAttribute('aria-pressed','false');b.textContent=current[1+i]});
  find('case').textContent=current[0];
  find('reason').textContent='İki soruyu da deneyip gerekçelerini karşılaştırabilirsin.';
  find('reason').removeAttribute('data-fit');
  find('go').href=root.hasAttribute('data-portable')?'#'+current[7]:current[6];
  find('go').textContent=current[8]+' ↗';
 }
 tabs.forEach((b,i)=>b.addEventListener('click',()=>choose(i)));
 answers.forEach((b,i)=>b.addEventListener('click',()=>{
  answers.forEach((t,j)=>t.setAttribute('aria-pressed',String(i===j)));
  find('reason').dataset.fit=String(current[3]===i);
  find('reason').textContent=(current[3]===i?'Yerinde bir soru. ':'Tekrar düşün. ')+current[i+4];
 }));
 find('restart').addEventListener('click',()=>{choose(0);find('notes').open=false;tabs[0].focus()});
 choose(0);
 find('controls').hidden=false;
})();
