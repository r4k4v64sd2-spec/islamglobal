(()=>{
 'use strict';
 const el=id=>document.getElementById('mini'+id);
 const rows=Array.from(el('-stack').querySelectorAll('details'));
 const toggle=el('-circle');
 let i=0;
 function show(move){
  rows.forEach((d,n)=>{d.open=false;d.hidden=n!==i});
  el('-index').textContent=(i+1)+' / '+rows.length+' · '+(i<9?'Gençlik':'Psikoloji');
  if(move){
   const heading=rows[i].querySelector('summary');
   heading.focus({preventScroll:true});heading.scrollIntoView({block:'center',behavior:'instant'});
  }
 }
 function shape(){el('').classList.toggle('round',toggle.checked)}
 toggle.checked=typeof matchMedia==='function' && matchMedia('(shape: round)').matches;
 toggle.onchange=shape;shape();
 el('-back').onclick=()=>{i=(i+rows.length-1)%rows.length;show(true)};
 el('-next').onclick=()=>{i=(i+1)%rows.length;show(true)};
 show(false);el('-tools').hidden=false;el('-nav').hidden=false;
})();