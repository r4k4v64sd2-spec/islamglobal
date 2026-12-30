import assert from 'node:assert/strict';import http from 'node:http';import fs from 'node:fs/promises';import {chromium,webkit} from 'playwright';
const root=new URL('../review/devices/',import.meta.url),types={'index.html':'text/html; charset=utf-8','device.css':'text/css','device.js':'text/javascript','watch-notifications.html':'text/html; charset=utf-8','watch-notifications.css':'text/css','watch-notifications.js':'text/javascript'};
const server=http.createServer(async(req,res)=>{const n=req.url?.slice(1);if(!Object.hasOwn(types,n))return res.writeHead(404).end();res.writeHead(200,{'Content-Type':types[n],'Cache-Control':'no-store'}).end(await fs.readFile(new URL(n,root)))});
await new Promise(r=>server.listen(0,'127.0.0.1',r));const base='http://127.0.0.1:'+server.address().port;
try {for(const engine of [chromium,webkit]){const b=await engine.launch();try{
 for(const [w,h] of [[160,160],[192,192],[240,240],[320,568],[390,844],[768,1024],[1440,900],[1920,1080]]){
 const c=await b.newContext({viewport:{width:w,height:h},serviceWorkers:'block'});try{
  const external=[],errors=[];await c.route(/^https?:\/\//,r=>{if(r.request().url().startsWith(base+'/'))return r.continue();external.push(r.request().url());return r.abort()});
  const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(base+'/index.html');
  assert.match(await p.locator('#clock').textContent(),/^\d{2}:\d{2}$/);assert.equal(await p.locator('#minus').isDisabled(),true);
  await p.locator('#add').click();assert.equal(await p.locator('#count').textContent(),'1');await p.locator('#add').click();assert.equal(await p.locator('#count').textContent(),'2');
  await p.locator('#minus').click();assert.equal(await p.locator('#count').textContent(),'1');await p.locator('#reset').click();assert.equal(await p.locator('#count').textContent(),'0');
  assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));assert.ok(await p.locator('#add').evaluate(a=>a.getBoundingClientRect().height>=44));
  await p.locator('#add').focus();await p.keyboard.press('ArrowDown');assert.equal(await p.locator('#reset').evaluate(a=>a===document.activeElement),true);
  await p.keyboard.press('ArrowDown');assert.equal(await p.locator('nav a').first().evaluate(a=>a===document.activeElement),true);
  assert.deepEqual(external,[]);assert.deepEqual(errors,[]);
  await p.reload();assert.equal(await p.locator('#count').textContent(),'0');
  console.log(engine.name(),w+'x'+h,'layout, local counter, keyboard remote focus and no external automatic requests');
 }finally{await c.close()}}
 const c=await b.newContext({viewport:{width:390,height:844},serviceWorkers:'block',acceptDownloads:true});try{
 const external=[],errors=[];await c.route(/^https?:\/\//,r=>{if(r.request().url().startsWith(base+'/'))return r.continue();external.push(r.request().url());return r.abort()});
 const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(base+'/watch-notifications.html');
 const time=new Date(Date.now()+86400000).toISOString().slice(0,16)+'Z';
 await p.locator('#times').fill(time+' | quran');await p.locator('#confirm-times').check();
 const downloadPromise=p.waitForEvent('download');await p.locator('button[type=submit]').click();const download=await downloadPromise;
 assert.equal(download.suggestedFilename(),'ISLAMGLOBAL-hatirlatmalar.ics');const calendar=await fs.readFile(await download.path(),'utf8');
 assert.ok(calendar.includes('BEGIN:VALARM')&&calendar.includes('ACTION:DISPLAY')&&calendar.includes('SUMMARY:ISLAMGLOBAL hatırlatma'));
 assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));assert.deepEqual(external,[]);assert.deepEqual(errors,[]);
 await p.locator('#times').fill(time+' | dhikr');assert.equal(await p.locator('#confirm-times').isChecked(),false);
 console.log(engine.name(),'local wearable calendar download, explicit consent reset, privacy and no external automatic requests; physical watch NOT RUN');
 }finally{await c.close()}
 }finally{await b.close()}}}finally{await new Promise(r=>server.close(r))}
