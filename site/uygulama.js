(()=>{
 'use strict';
 const el=id=>document.getElementById(id);
 const replies={0:'İki vakit aynı olsaydı fark sıfır olurdu. Saatler aynı, dakika değerlerini karşılaştır.',12:'Tekrar dene. 24 dakikadan 6 dakikayı çıkar.',18:'Doğru. 18.24 ile 18.06 arasındaki fark 18 dakika. B şehrinde henüz akşam vakti başlamadı.'};
 for(const key of Object.keys(replies))el('city'+key).onclick=()=>{el('clockAnswer').textContent=replies[key]};
 el('cities').hidden=false;
 const example=el('exampleSet');
 const compare=()=>{
  const [cash,gold]=[[120,40],[200,80],[160,40],[240,0]][example.selectedIndex]||[120,40];
  el('assetAnswer').textContent='Ziynet dâhilken '+(cash+gold)+' ÷ 40 = '+((cash+gold)/40)+' birim. Yalnız nakit için '+cash+' ÷ 40 = '+(cash/40)+' birim. Fark '+(gold/40)+' birim.';
 };
 example.onchange=compare;compare();el('assets').hidden=false;
 let step=0;
 const more=el('walkNext'),undo=el('walkUndo'),clear=el('walkReset');
 function move(delta){
  step=Math.max(0,Math.min(7,step+delta));
  const place=step%2?'Merve':'Safâ';
  el('walkAnswer').textContent=step+' / 7 · '+place+'. '+(step===7?'Yedi geçişi tamamladın.':(7-step)+' geçiş kaldı.');
  el('walk').querySelectorAll('.tally b').forEach((b,i)=>b.classList.toggle('reached',i<step));
  const focus=document.activeElement;
  more.disabled=step===7;undo.disabled=clear.disabled=step===0;
  if(focus===more&&step===7)undo.focus();
  if((focus===undo||focus===clear)&&step===0)more.focus();
 }
 more.onclick=()=>move(1);undo.onclick=()=>move(-1);clear.onclick=()=>move(-7);
 move(0);el('walk').hidden=false;el('tools-nav').hidden=false;
})();
