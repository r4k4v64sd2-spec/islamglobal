'use strict';
(()=>{const $=id=>document.getElementById(id);let count=0,timer=null;
 const draw=()=>{$('count').textContent=String(count);$('minus').disabled=count===0;$('add').disabled=count>=999999};
 const time=()=>{const now=new Date();$('clock').textContent=new Intl.DateTimeFormat(document.documentElement.lang||'tr',{hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).format(now);$('clock').dateTime=now.toISOString()};
 const tick=()=>{if(timer!==null){clearTimeout(timer);timer=null}if(document.hidden)return;time();timer=setTimeout(tick,60000-Date.now()%60000)};
 $('add').addEventListener('click',()=>{if(count<999999)count++;draw()});$('minus').addEventListener('click',()=>{if(count>0)count--;draw()});$('reset').addEventListener('click',()=>{count=0;draw()});
 document.addEventListener('visibilitychange',tick);window.addEventListener('pagehide',()=>{if(timer!==null)clearTimeout(timer);timer=null});window.addEventListener('pageshow',tick);
 draw();tick();
 // D-pad arrows navigate visible enabled controls, never activate automatically.
 document.addEventListener('keydown',e=>{if(!['ArrowDown','ArrowRight','ArrowUp','ArrowLeft'].includes(e.key)||e.altKey||e.ctrlKey||e.metaKey||e.shiftKey)return;const controls=[...document.querySelectorAll('button:not(:disabled),a[href]')];const i=controls.indexOf(document.activeElement);if(i<0)return;const delta=['ArrowDown','ArrowRight'].includes(e.key)?1:-1;const next=i+delta;if(next<0||next>=controls.length)return;e.preventDefault();controls[next].focus()});
})();
