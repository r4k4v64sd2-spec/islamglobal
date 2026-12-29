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
  const requests=[];
  p.on('request',r=>{if(r.url().startsWith(root))requests.push(r.url())});
  let fixture=structuredClone(s),fail=false;
  for(const [path,key] of [['main/portfolio/work-queue.json','queue'],['gw-040-flagship-design-v3/portfolio/islamglobal-2027-features.json','features'],['gw-040-flagship-design-v3/portfolio/islamglobal-expansion-30.json','expansion']]){
   await p.route(root+path,r=>r.fulfill({status:fail?503:200,contentType:'application/json',headers:{'access-control-allow-origin':'*'},body:JSON.stringify(fixture[key])}));
  }
  await p.route('https://preview.invalid/__progress-test',r=>r.fulfill({status:200,contentType:'text/html',body:html}));
  await p.goto('https://preview.invalid/__progress-test');
  // Loading must stop at the embedded snapshot, even when the provider is available.
  assert.match(await p.locator('#source').textContent(),/^Gömülü kayıt/);
  assert.equal(await p.locator('#hourly').isChecked(),false);
  assert.deepEqual(requests,[]);
  await p.locator('#refresh').press('Enter');
  await p.waitForFunction(()=>document.querySelector('#source').textContent.startsWith('GitHub main'));
  assert.equal(requests.length,3);
  assert.equal(new Set(requests).size,3);
  const baseline=fixture.queue.epics.concat(fixture.queue.islam_areas,fixture.queue.vaulta_modules,fixture.queue.crypto_profiles).filter(t=>t.status==='done').length;
  const target=fixture.queue.islam_areas.find(t=>t.status!=='done');assert.ok(target);
  const display=n=>'%'+Math.round(n/257*1000)/10;
  const result=p.locator('#overview .tile').first().locator('b');
  assert.equal(await result.innerText(),display(baseline));
  target.status='ready';
  await p.locator('#refresh').click();await p.waitForFunction(()=>document.querySelector('#source').textContent.startsWith('GitHub main'));
  await p.locator('#search').fill(target.id);await p.locator('#filter').selectOption('ready');
  assert.equal(await p.locator('#tasks details').count(),1);
  assert.match(await p.locator('#tasks summary').innerText(),/Hazır/);
  const priorCheckpoints=target.checkpoints;
  target.checkpoints=[null];
  await p.locator('#refresh').click();await p.waitForFunction(()=>document.querySelector('#source').textContent.startsWith('Güncelleme başarısız'));
  assert.equal(await p.locator('#tasks details').count(),1);
  assert.match(await p.locator('#tasks summary').innerText(),/Hazır/);
  if(priorCheckpoints===undefined)delete target.checkpoints;else target.checkpoints=priorCheckpoints;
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
console.log('Progress dashboard Chromium/WebKit: offline start, opt-in mocked refresh, ready and done task states, filter, malformed checkpoint and invalid identity and network failure retention, mobile overflow');
