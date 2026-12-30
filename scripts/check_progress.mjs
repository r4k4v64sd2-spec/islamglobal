import assert from 'node:assert/strict';import fs from 'node:fs';import vm from 'node:vm';const h=fs.readFileSync('review/globalwep-progress-legacy.html','utf8');const s=JSON.parse(h.match(/<script type="application\/json" id="snapshot">([\s\S]*?)<\/script>/)[1]);const js=h.split('</script><script>')[1].split('</script>')[0];const ctx=vm.createContext({document:{},console});vm.runInContext(js.slice(0,js.indexOf('let data=')),ctx);assert.doesNotThrow(()=>ctx.validate(s));const bad=structuredClone(s);bad.features.features.pop();assert.throws(()=>ctx.validate(bad));const dup=structuredClone(s);dup.queue.epics[1].id=dup.queue.epics[0].id;assert.throws(()=>ctx.validate(dup));assert.equal(vm.runInContext('closed({status:"done",implementation_verified:true})',ctx),false);assert.equal(vm.runInContext('closed({status:"done",implementation_verified:true,expert_review:true,license_review:true,production_verified:true})',ctx),true);assert.ok(h.includes('noindex,nofollow')&&h.includes('setInterval(refresh,3600000)')&&!h.includes('innerHTML'));console.log('Progress dashboard: canonical snapshot, invalid inputs, strict completion and refresh configuration passed');

// Exercise the actual reading controller in an isolated DOM/storage harness.
const readingSource=fs.readFileSync('site/study.js','utf8');
function readingHarness(initial){
 let raw=initial,writes=0,scrolls=0;
 const next={disabled:false,addEventListener(name,fn){this[name]=fn}};
 const progress={dataset:{},after(){}};
 const card={closest(){return null},focus(){},scrollIntoView(){scrolls++}};
 const days=[1,2].map(day=>({dataset:{day:String(day)},closest(){return card}}));
 const notice={setAttribute(){},hidden:false};
 const doc={documentElement:{lang:'tr'},getElementById(id){return ({progress,'reading-next':next})[id]||null},querySelectorAll(s){return s==='[data-day]'?days:[]},querySelector(){return null},createElement(){return notice}};
 const handlers={};
 const storage={getItem(){return raw},setItem(k,v){raw=v;writes++},removeItem(){raw=null;writes++}};
 vm.runInNewContext(readingSource,{document:doc,localStorage:storage,window:{addEventListener(k,fn){handlers[k]=fn}},console});
 return {next,days,notice,handlers,get raw(){return raw},get writes(){return writes},get scrolls(){return scrolls}};
}
for(const raw of ['[1,366]','[1,"2"]','[0]','[1.5]','null','{']){
 const t=readingHarness(raw);
 assert.equal(t.next.disabled,true);
 assert.equal(t.days.every(x=>x.disabled),true);
 assert.equal(t.notice.hidden,false);
 t.next.click();t.days[1].checked=true;t.days[1].onchange();
 assert.equal(t.scrolls,0);assert.equal(t.writes,0);assert.equal(t.raw,raw);
}
const validReading=readingHarness('[1]');
assert.equal(validReading.next.disabled,false);
assert.equal(validReading.days[0].checked,true);
validReading.next.click();assert.equal(validReading.scrolls,1);
validReading.days[1].checked=true;validReading.days[1].onchange();
assert.equal(validReading.raw,'[1,2]');assert.equal(validReading.writes,1);
console.log('Reading storage rejects malformed arrays and preserves valid progress; next-day action fails closed.');

// Run the actual dashboard with no network implementation. Exercise explicit
// refresh, opt-in/out and navigation with the embedded, validated snapshot.
{
 const nodes=new Map(), intervals=new Set(), requested=[];
 const make=()=>({
  value:'', style:{}, checked:false, append(){}, setAttribute(){},
  replaceChildren(...children){this.children=children},
  addEventListener(event,fn){this[event]=fn}
 });
 function element(id){
  if(!nodes.has(id))nodes.set(id,make());
  return nodes.get(id);
 }
 element('snapshot').textContent=JSON.stringify(s);
 const win=make();
 const machine={
  window:win,document:{getElementById:element,createElement:make},console,
  setInterval(fn,ms){assert.equal(ms,3600000);intervals.add(fn);return fn},
  clearInterval(fn){intervals.delete(fn)},AbortSignal,
  fetch:async(url,options)=>{requested.push({url,options});return {ok:false,status:503}}
 };
 vm.runInNewContext(js,machine);
 win.pageshow();
 element('search').value='private-lookup';element('search').input();
 assert.equal(requested.length,0);
 assert.equal(intervals.size,0);
 const previous=element('overview').children;
 await element('refresh').click();
 assert.equal(requested.length,3);
 assert.equal(intervals.size,0);
 assert.equal(element('overview').children,previous);
 assert.match(element('source').textContent,/Güncelleme başarısız/);
 const hourly=element('hourly');
 hourly.checked=true;hourly.change();hourly.change();
 assert.equal(intervals.size,1);
 assert.equal(requested.length,3);
 await [...intervals][0]();
 assert.equal(requested.length,6);
 for(const {url,options} of requested){
  assert.equal(new URL(url).hostname,'raw.githubusercontent.com');
  assert(!url.includes('private-lookup'));
  assert.equal(options.referrerPolicy,'no-referrer');
  assert.equal(options.credentials,'omit');
  assert.equal(options.redirect,'error');
 }
 hourly.checked=false;hourly.change();assert.equal(intervals.size,0);
 hourly.checked=true;hourly.change();win.pagehide();
 assert.equal(intervals.size,0);assert.equal(hourly.checked,false);
 console.log('Dashboard: no automatic traffic, explicit refresh, timer opt-out and navigation cleanup passed.');
}
