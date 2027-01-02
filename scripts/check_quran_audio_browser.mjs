import assert from 'node:assert/strict';
import {chromium,webkit} from 'playwright';
import fs from 'node:fs';
const d=JSON.parse(fs.readFileSync('portfolio/islamglobal-quran-audio-directory.json'));
for(const engine of [chromium,webkit]){
 const browser=await engine.launch();try{
 const c=await browser.newContext({viewport:{width:390,height:844},serviceWorkers:'block'});const external=[],errors=[];
 await c.route(/^https?:\/\//,r=>{if(new URL(r.request().url()).hostname!=='127.0.0.1'){external.push(r.request().url());return r.abort();}return r.continue();});
 const page=await c.newPage();page.on('pageerror',e=>errors.push(e.message));await page.goto('http://127.0.0.1:8000/quran-audio-languages.html');
 assert.equal(await page.locator('.language').count(),181);await page.locator('#qdc-status').selectOption('true');assert.equal(await page.locator('.language:visible').count(),d.target_with_any_source_or_lead);
 await page.locator('#qdc-search').fill('Assamese');assert.equal(await page.locator('.language:visible').count(),1);await page.locator('.language:visible summary').click();assert.equal(await page.locator('.language:visible a[href*="assamese_rafeeq"]').count(),1);
 await page.locator('#qdc-reset').click();await page.locator('#qdc-status').selectOption('false');assert.equal(await page.locator('.language:visible').count(),d.no_source_or_lead);assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));assert.deepEqual(external,[]);assert.deepEqual(errors,[]);await c.close();
 console.log(engine.name(),'audio source directory filter, no autoplay/external requests, mobile width passed');
 }finally{await browser.close();}
}
