import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {readFile} from 'node:fs/promises';
import {chromium,webkit} from 'playwright';
const files={'/':['index.html','text/html'],'/qibla.css':['qibla.css','text/css'],'/qibla-core.mjs':['qibla-core.mjs','text/javascript'],'/qibla-ui.mjs':['qibla-ui.mjs','text/javascript']};
const server=createServer(async(req,res)=>{const f=files[req.url];if(!f){res.writeHead(404).end();return;}try{const b=await readFile(new URL('../review/qibla/'+f[0],import.meta.url));res.writeHead(200,{'Content-Type':f[1],'Cache-Control':'no-store','X-Robots-Tag':'noindex,nofollow'}).end(b);}catch{res.writeHead(500).end();}});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));const base='http://127.0.0.1:'+server.address().port;
try{for(const engine of [chromium,webkit]){const browser=await engine.launch();try{for(const width of [390,768,1440]){const context=await browser.newContext({viewport:{width,height:900}});try{
await context.addInitScript(()=>{Object.defineProperty(navigator,'geolocation',{configurable:true,value:{getCurrentPosition(ok,fail){window.__gpsCalls=(window.__gpsCalls||0)+1;window.__gpsSuccess=ok;window.__gpsFailure=fail;}}});});
const page=await context.newPage();const requests=[];const errors=[];page.on('request',r=>requests.push(r.url()));page.on('pageerror',e=>errors.push(e.message));await page.route('**/*',r=>r.request().url().startsWith(base+'/')?r.continue():r.abort());await page.goto(base);await page.locator('#latitude').fill('41.0082');await page.locator('#longitude').fill('28.9784');await page.locator('#calculate').click();assert.match(await page.locator('#result').innerText(),/gerçek kuzeyden/);assert.equal(await page.evaluate(()=>window.__gpsCalls||0),0);
await page.locator('#gps').click();await page.evaluate(()=>window.__gpsSuccess({coords:{latitude:41,longitude:29,accuracy:20}}));assert.match(await page.locator('#result').innerText(),/20 m/);
await page.locator('#gps').click();await page.locator('#clear').click();await page.evaluate(()=>window.__gpsSuccess({coords:{latitude:10,longitude:10,accuracy:10}}));assert.equal(await page.locator('#result').innerText(),'Sonuç temizlendi.');
await page.locator('#gps').click();await page.evaluate(()=>window.__gpsFailure({code:1}));assert.match(await page.locator('#result').innerText(),/Manuel giriş/);
assert.equal(await page.evaluate(()=>localStorage.length+sessionStorage.length),0);assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);assert.ok(requests.every(x=>x.startsWith(base+'/')));assert.deepEqual(errors,[]);
console.log(engine.name(),width,'manual, permission action, mocked GPS, stale response, denial, storage and overflow passed');
}finally{await context.close();}}}finally{await browser.close();}}}finally{server.close();}
