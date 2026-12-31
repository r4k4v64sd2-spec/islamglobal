import assert from 'node:assert/strict';
import { chromium, webkit } from 'playwright';
import { createServer } from 'node:http';
import { readFileSync, mkdirSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const root=resolve('review/ummet');
const registry=JSON.parse(readFileSync(resolve('deploy/holding-20261230/language-gaps.json'),'utf8'));
const data=JSON.parse(readFileSync(resolve(root,'data.json'),'utf8'));
assert.deepEqual(data.languages.map(x=>x.id).sort(),registry.rows.map(x=>x.iso6393).sort(),'Exact adopted language registry');
const assets=new Map([['/index.html','text/html'],['/style.css','text/css'],['/app.mjs','text/javascript'],['/core.mjs','text/javascript'],['/data.json','application/json']]);
const server=createServer((req,res)=>{
 const url=req.url;
 if(!assets.has(url)){res.writeHead(404);res.end();return;}
 res.writeHead(200,{'content-type':assets.get(url)+'; charset=utf-8','cache-control':'no-store','x-content-type-options':'nosniff'});
 res.end(readFileSync(resolve(root,url.slice(1))));
});
await new Promise((ok,err)=>{server.once('error',err);server.listen(0,'127.0.0.1',ok);});
const origin='http://127.0.0.1:'+server.address().port;
const resultDir=resolve('visual-evidence','ummet');mkdirSync(resultDir,{recursive:true});
let count=0;
try {
 for(const [browserName,type] of [['chromium',chromium],['webkit',webkit]]){
  const browser=await type.launch({headless:true});
  try {
   for(const [mode,url] of [['offline',pathToFileURL(resolve(root,'offline.html')).href],['modular',origin+'/index.html']]){
    for(const viewport of [{width:390,height:844},{width:1440,height:900}]){
     const context=await browser.newContext({viewport,serviceWorkers:'block'});
     try{
      const attempted=[],errors=[];
      // WebKit file:// navigation rejects offline emulation (run 52884353210).
      // HTTP(S) is explicitly blocked instead, matching the existing offline-library regression.
      await context.route(/^https?:\/\//,route=>{
       const u=route.request().url();
       if(mode==='modular'&&u.startsWith(origin+'/')&&assets.has(new URL(u).pathname))return route.continue();
       attempted.push(u);return route.abort();
      });
      const page=await context.newPage();page.on('pageerror',e=>errors.push(e.message));
      if(mode==='offline'){
       // Prove HTTP is unavailable even in WebKit without network emulation.
       await assert.rejects(page.goto(origin+'/index.html'),/./);
       assert.deepEqual(attempted,[origin+'/index.html']);attempted.length=0;
       if(browserName==='chromium')await context.setOffline(true);
      }
      await page.goto(url,{waitUntil:'load'});
      await page.waitForFunction(()=>document.querySelectorAll('#write option').length===181);
      for(const id of ['write','read']){
       const ids=await page.locator('#'+id+' option').evaluateAll(options=>options.map(o=>o.value).sort());
       assert.deepEqual(ids,data.languages.map(x=>x.id).sort());
      }
      assert.equal(await page.locator('#count').textContent(),'181');
      await page.locator('#write').selectOption('tur');
      await page.locator('#read').selectOption('eng');
      await page.locator('#message').fill('Selamünaleyküm');
      await page.locator('#send').click();
      assert.match(await page.locator('#messagebox').innerText(),/Sözlük taslağı/);
      await page.locator('#messagebox summary').click();
      assert.equal(await page.locator('#messagebox details p').textContent(),'Selamünaleyküm');
      await page.locator('#read').selectOption('ara');
      assert.match(await page.locator('#messagebox').innerText(),/السلام عليكم/);
      assert.equal(await page.locator('#messagebox p').first().getAttribute('dir'),'auto');
      await page.locator('#read').selectOption('ady');
      assert.match(await page.locator('#messagebox').innerText(),/Çeviri bekleniyor/);
      assert.match(await page.locator('#messagebox').innerText(),/Selamünaleyküm/);
      await page.locator('#kind').selectOption('source');
      await page.locator('#read').selectOption('eng');
      await page.locator('#send').click();
      assert.match(await page.locator('#messagebox').innerText(),/Onaylı kaynak çevirisi gerekiyor/);
      await page.locator('#kind').selectOption('chat');
      await page.locator('#message').fill('<img src=x onerror=alert(1)>');
      await page.locator('#send').click();
      assert.equal(await page.locator('#messagebox img').count(),0);
      assert.match(await page.locator('#messagebox').innerText(),/<img src=x onerror=alert\(1\)>/);
      await page.locator('#message').fill('review@example.invalid');
      await page.locator('#send').click();
      assert.match(await page.locator('#error').innerText(),/Kişisel veri/);
      await page.locator('#clear').click();
      assert.equal(await page.locator('#message').inputValue(),'');
      assert.match(await page.locator('#messagebox').innerText(),/Henüz deneme mesajı yok/);
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'No horizontal overflow');
      assert.deepEqual(errors,[],'No JS errors');
      assert.deepEqual(attempted,[],'No external network requests');
      // Storage reads are only checked under HTTP where both browsers permit them.
      if(mode==='modular')assert(await page.evaluate(()=>localStorage.length===0&&sessionStorage.length===0),'No persisted user data');
      await page.screenshot({path:resolve(resultDir,browserName+'-'+mode+'-'+viewport.width+'.png'),fullPage:true});
      count++;console.log('PASS',browserName,mode,viewport.width,'language selectors, translation state, RTL, privacy, markup, clear, layout, network',mode==='offline'?(browserName==='chromium'?'offline emulation + HTTP(S) block':'local file + HTTP(S) block; emulation not used'):'local assets only');
     }finally{await context.close();}
    }
   }
  }finally{await browser.close();}
 }
}finally{await new Promise(ok=>server.close(ok));}
assert.equal(count,8);
console.log('PASS 8 browser scenarios');
