import assert from 'node:assert/strict';
import fs from 'node:fs';
import {chromium,webkit} from 'playwright';
const html=fs.readFileSync('site/progress.html','utf8');
const s=JSON.parse(html.match(/<script type="application\/json" id="snapshot">([\s\S]*?)<\/script>/)[1]);
const root='https://raw.githubusercontent.com/r4k4v64sd2-spec/islamglobal/';
for(const engine of [chromium,webkit]){
 const b=await engine.launch({headless:true});
 try{
  const p=await b.newPage({viewport:{width:390,height:844}}),errors=[];
  p.on('pageerror',e=>errors.push(e.message));
  let fixture=structuredClone(s),fail=false;
  for(const [path,key] of [['main/portfolio/work-queue.json','queue'],['gw-040-flagship-design-v3/portfolio/islamglobal-2027-features.json','features'],['gw-040-flagship-design-v3/portfolio/islamglobal-expansion-30.json','expansion']]){
   await p.route(root+path,r=>r.fulfill({status:fail?503:200,contentType:'application/json',headers:{'access-control-allow-origin':'*'},body:JSON.stringify(fixture[key])}));
  }
  await p.route('http://127.0.0.1:8000/__progress-test',r=>r.fulfill({status:200,contentType:'text/html',body:html}));
  await p.goto('http://127.0.0.1:8000/__progress-test');
  await p.waitForFunction(()=>document.querySelector('#source').textContent.startsWith('GitHub main'));
  const baseline=fixture.queue.epics.concat(fixture.queue.islam_areas,fixture.queue.vaulta_modules,fixture.queue.crypto_profiles).filter(t=>t.status==='done').length;
  const target=fixture.queue.islam_areas.find(t=>t.status!=='done');assert.ok(target);
  const display=n=>'%'+Math.round(n/257*1000)/10;
  const result=p.locator('#overview .tile').first().locator('b');
  assert.equal(await result.innerText(),display(baseline));
  target.status='done';
  await p.locator('#refresh').click();await p.waitForFunction(()=>document.querySelector('#source').textContent.startsWith('GitHub main'));
  assert.equal(await result.innerText(),display(baseline+1));
  await p.locator('#search').fill(target.id);await p.locator('#filter').selectOption('done');
  assert.equal(await p.locator('#tasks details').count(),1);
  assert.match(await p.locator('#tasks summary').innerText(),/Tamamlandı/);
  fixture.queue.islam_areas[0].id='IG-999';
  await p.locator('#refresh').click();await p.waitForFunction(()=>document.querySelector('#source').textContent.startsWith('Güncelleme başarısız'));
  assert.equal(await result.innerText(),display(baseline+1));
  assert.match(await p.locator('#source').innerText(),/Son başarılı okuma/);
  fail=true;await p.locator('#refresh').click();await p.waitForFunction(()=>document.querySelector('#source').textContent.startsWith('Güncelleme başarısız'));
  assert.equal(await result.innerText(),display(baseline+1));
  assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
  assert.deepEqual(errors,[]);
 }finally{await b.close()}
}
console.log('Progress dashboard Chromium/WebKit: mocked refresh, task completion, filter, invalid identity and network failure retention, mobile overflow');
