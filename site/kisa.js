(()=>{
 'use strict';
 const el=id=>document.getElementById('mini'+id);
 const rows=Array.from(el('-stack').querySelectorAll('details'));
 const toggle=el('-circle');
 const jump=el('-jump');
 const starts=Array.from(jump.options,option=>Number(option.value));
 let i=0;
 jump.addEventListener('change',()=>{i=Number(jump.value);show(true)});
 el('').addEventListener('keydown',event=>{
  if(event.defaultPrevented||event.altKey||event.ctrlKey||event.metaKey||event.shiftKey||!event.target.matches('summary,button'))return;
  const group=jump.selectedIndex;
  const move={PageUp:starts[Math.max(0,group-1)],PageDown:starts[Math.min(starts.length-1,group+1)],ArrowLeft:i-1,ArrowRight:i+1,Home:0,End:rows.length-1}[event.key];
  if(!Number.isInteger(move))return;
  event.preventDefault();i=(move+rows.length)%rows.length;show(true);
 });
 function show(move){
  rows.forEach((d,n)=>{d.open=false;d.hidden=n!==i});
  let group=0;
  while(group+1<starts.length&&i>=starts[group+1])group++;
  jump.selectedIndex=group;
  el('-index').textContent=(i+1)+' / '+rows.length+' · '+jump.options[group].textContent;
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