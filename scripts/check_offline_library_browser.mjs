import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFile,mkdtemp,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {pathToFileURL} from 'node:url';
import {chromium,webkit} from 'playwright';
const hash=b=>createHash('sha256').update(b).digest('hex'),root=await mkdtemp(join(tmpdir(),'ig-offline-'));
const base='http://127.0.0.1:8000';
const docs=[
{route:'/offline-library.html',name:'Rehberi indir (HTML)',filename:'islamglobal-ilim-irfan.html',source:'site/ilim-irfan.html',title:/İlim, irfan ve mârifetullah/,selector:'dt',count:41},
{route:'/daily-spiritual.html',name:'On altı temayı çevrimdışı oku (HTML indir)',filename:'islamglobal-gunluk-egitim.html',source:'site/daily-spiritual-offline.html',title:/Günlük mânevî eğitim/,selector:'[data-daily-index]',count:16}];
try{for(const engine of [chromium,webkit]){const browser=await engine.launch();try{for(const spec of docs){
const context=await browser.newContext({acceptDownloads:true,serviceWorkers:'block',viewport:{width:390,height:844}});
const file=join(root,engine.name()+'-'+spec.filename);const expected=await readFile(spec.source);
try{const page=await context.newPage();await page.goto(base+spec.route);const waiting=page.waitForEvent('download');await page.getByRole('link',{name:spec.name,exact:true}).click();const download=await waiting;assert.equal(download.suggestedFilename(),spec.filename);await download.saveAs(file);assert.equal(hash(await readFile(file)),hash(expected));}finally{await context.close();}
const local=await browser.newContext({serviceWorkers:'block',viewport:{width:390,height:844}});
try{const blocked=[];await local.route(/^https?:\/\//,async route=>{blocked.push(route.request().url());await route.abort('internetdisconnected');});
const page=await local.newPage();await assert.rejects(page.goto(base+'/'),/./);assert.equal(blocked.length,1);blocked.length=0;
if(engine.name()==='chromium')await local.setOffline(true);
const requests=[],errors=[];page.on('request',r=>{if(/^https?:/.test(r.url()))requests.push(r.url());});page.on('pageerror',e=>errors.push(e.message));await page.goto(pathToFileURL(file).href);assert.match(await page.locator('h1').innerText(),spec.title);assert.equal(await page.locator(spec.selector).count(),spec.count);if(spec.count===41)assert.equal(await page.locator('[data-biography="review"]').count(),6);assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));assert.deepEqual(requests,[]);assert.deepEqual(blocked,[]);assert.deepEqual(errors,[]);console.log(engine.name(),spec.filename,'SHA-256',hash(expected),'local file opened; HTTP(S) blocked; offline emulation:',engine.name()==='chromium'?'enabled':'not used due to prior WebKit file navigation failure');
}finally{await local.close();}
}}finally{await browser.close();}}}finally{await rm(root,{recursive:true,force:true});}
