'use strict';
(()=>{const tiles=[...document.querySelectorAll('#tiles a')];const center=e=>{const r=e.getBoundingClientRect();return{x:r.left+r.width/2,y:r.top+r.height/2}};
document.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||e.shiftKey||!['ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.key))return;
 if(!tiles.includes(document.activeElement)){e.preventDefault();tiles[0]?.focus();return}
 const current=document.activeElement,origin=center(current),horizontal=e.key==='ArrowLeft'||e.key==='ArrowRight',sign=e.key==='ArrowRight'||e.key==='ArrowDown'?1:-1;
 const candidates=tiles.filter(x=>x!==current).map(x=>{const c=center(x),dx=c.x-origin.x,dy=c.y-origin.y;return{x,primary:sign*(horizontal?dx:dy),secondary:Math.abs(horizontal?dy:dx)}}).filter(x=>x.primary>4).sort((a,b)=>(a.primary+3*a.secondary)-(b.primary+3*b.secondary));
 if(candidates.length){e.preventDefault();candidates[0].x.focus()}
});
})();
