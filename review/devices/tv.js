'use strict';
(()=>{const zoom=document.getElementById('zoom'),tiles=[...document.querySelectorAll('#tiles a')],controls=[zoom,...tiles];
 zoom.addEventListener('click',()=>{const enlarged=document.body.classList.toggle('large');zoom.setAttribute('aria-pressed',String(enlarged));zoom.textContent=enlarged?'Normal yazı':'Büyük yazı'});
 const center=e=>{const r=e.getBoundingClientRect();return {x:r.left+r.width/2,y:r.top+r.height/2}};
 document.addEventListener('keydown',e=>{
  if(e.altKey||e.ctrlKey||e.metaKey||e.shiftKey||!['ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.key))return;
  if(!controls.includes(document.activeElement)){e.preventDefault();tiles[0].focus();return}
  const src=document.activeElement,o=center(src),horizontal=e.key==='ArrowLeft'||e.key==='ArrowRight',sign=e.key==='ArrowRight'||e.key==='ArrowDown'?1:-1;
  const candidates=controls.filter(c=>c!==src).map(c=>{const n=center(c),dx=n.x-o.x,dy=n.y-o.y;return {c,primary:sign*(horizontal?dx:dy),secondary:Math.abs(horizontal?dy:dx)}}).filter(x=>x.primary>4).sort((a,b)=>(a.primary+3*a.secondary)-(b.primary+3*b.secondary));
  if(candidates.length){e.preventDefault();candidates[0].c.focus()}
 });
})();
