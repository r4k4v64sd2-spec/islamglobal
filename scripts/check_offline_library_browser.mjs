import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFile,mkdtemp,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {pathToFileURL} from 'node:url';
import {chromium,webkit} from 'playwright';
const expected=await readFile('site/ilim-irfan.html'),hash=b=>createHash('sha256').update(b).digest('hex'),root=await mkdtemp(join(tmpdir(),'ig-offline-'));
try{for(const engine of [chromium,webkit]){const browser=await engine.launch();try{const context=await browser.newContext({acceptDownloads:true,viewport:{width:390,height:844}});try{
const page=await context.newPage();await page.goto('http://127.0.0.1:8000/offline-library.html');
const downloadPromise=page.waitForEvent('download');await page.getByRole('link',{name:'Rehberi indir (HTML)'}).click();const download=await downloadPromise;assert.equal(download.suggestedFilename(),'islamglobal-ilim-irfan.html');
const file=join(root,engine.name()+'.html');await download.saveAs(file);assert.equal(hash(await readFile(file)),hash(expected));
await context.setOffline(true);const requests=[];const errors=[];page.on('request',r=>{if(/^https?:/.test(r.url()))requests.push(r.url());});page.on('pageerror',e=>errors.push(e.message));await page.goto(pathToFileURL(file).href);assert.match(await page.locator('h1').innerText(),/İlim, irfan ve mârifetullah/);assert.equal(await page.locator('dt').count(),41);assert.equal(await page.locator('[data-biography="review"]').count(),6);assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));assert.deepEqual(requests,[]);assert.deepEqual(errors,[]);console.log(engine.name(),'download SHA-256',hash(expected),'offline file opened, 41 entries and six biographies, no HTTP requests');
}finally{await context.close();}}finally{await browser.close();}}}finally{await rm(root,{recursive:true,force:true});}
