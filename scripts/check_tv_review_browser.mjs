import assert from 'node:assert/strict';import http from 'node:http';import fs from 'node:fs/promises';import {chromium,webkit} from 'playwright';
const root=new URL('../review/devices/',import.meta.url),types={'tv.html':'text/html; charset=utf-8','tv.css':'text/css','tv.js':'text/javascript'};
const server=http.createServer(async(req,res)=>{const n=req.url?.slice(1);if(!Object.hasOwn(types,n))return res.writeHead(404).end();res.writeHead(200,{'Content-Type':types[n],'Cache-Control':'no-store'}).end(await fs.readFile(new URL(n,root)))});
await new Promise(r=>server.listen(0,'127.0.0.1',r));const base='http://127.0.0.1:'+server.address().port;
try{for(const engine of [chromium,webkit]){const b=await engine.launch();try{
 for(const [w,h] of [[1280,720],[1920,1080],[3840,2160]]){const c=await b.newContext({viewport:{width:w,height:h},serviceWorkers:'block'});try{
  const external=[],errors=[];await c.route(/^https?:\/\//,r=>{if(r.request().url().startsWith(base+'/'))return r.continue();external.push(r.request().url());return r.abort()});const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(base+'/tv.html');
  const tiles=p.locator('.tile');assert.equal(await tiles.count(),6);await tiles.nth(0).focus();await p.keyboard.press('ArrowRight');assert.ok(await tiles.nth(1).evaluate(x=>document.activeElement===x));
  await p.keyboard.press('ArrowDown');assert.ok(await tiles.nth(4).evaluate(x=>document.activeElement===x));
  await p.keyboard.press('ArrowLeft');assert.ok(await tiles.nth(3).evaluate(x=>document.activeElement===x));
  await p.keyboard.press('ArrowUp');assert.ok(await tiles.nth(0).evaluate(x=>document.activeElement===x));
  assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
  const normal=await tiles.first().locator('strong').evaluate(e=>parseFloat(getComputedStyle(e).fontSize));await p.locator('#zoom').click();assert.equal(await p.locator('#zoom').getAttribute('aria-pressed'),'true');assert.ok(await tiles.first().locator('strong').evaluate(e=>parseFloat(getComputedStyle(e).fontSize))>normal);
  assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));await p.locator('#zoom').click();assert.equal(await p.locator('#zoom').getAttribute('aria-pressed'),'false');
  assert.deepEqual(external,[]);assert.deepEqual(errors,[]);console.log(engine.name(),w+'x'+h,'TV spatial D-pad, large text, no external automatic requests passed');
 }finally{await c.close()}}
 }finally{await b.close()}}}finally{await new Promise(r=>server.close(r))}
