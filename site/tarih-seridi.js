(()=>{
 'use strict';
 const section=document.getElementById('zaman');
 const find=id=>section.querySelector('#ig-'+id);
 const first=find('first'),second=find('second');
 const rows=[...section.querySelectorAll('.ig-moment')];
 const buttons=[...find('filters').querySelectorAll('button')];
 function compare(){
  const a=Number(first.value),b=Number(second.value);
  const describe=year=>{
   const row=rows.find(item=>Number(item.dataset.year)===year);
   return row.querySelector('.ig-year').textContent+' · '+row.querySelector('h2,h3').textContent;
  };
  find('gap').textContent=a===b?'Aynı olay seçildi. Karşılaştırmak için farklı bir yıl seç.':
    Math.abs(b-a)+' yıl fark var. '+Math.min(a,b)+' önce, '+Math.max(a,b)+' sonra. '+describe(a)+' / '+describe(b)+'.';
 }
 function show(button){
  const theme=button.dataset.filter;
  for(const entry of buttons)entry.setAttribute('aria-pressed',String(entry===button));
  for(const row of rows)row.hidden=theme!=='Tümü'&&row.dataset.theme!==theme;
  find('hits').textContent=rows.filter(r=>!r.hidden).length+' olay gösteriliyor.';
 }
 for(const button of buttons)button.addEventListener('click',()=>show(button));
 for(const select of [first,second])select.addEventListener('change',compare);
 compare();show(buttons[0]);find('controls').hidden=false;
})();
