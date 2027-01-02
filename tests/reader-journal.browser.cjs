const {chromium,webkit}=require('playwright');
const assert=require('node:assert/strict');
const origin=process.env.IG_ORIGIN||'http://127.0.0.1:8000';
const key='islamglobal-book-journal-v1';
(async()=>{
 for(const engine of [chromium,webkit]){
  const browser=await engine.launch();
  try{
   const ctx=await browser.newContext({viewport:{width:320,height:800},acceptDownloads:true,reducedMotion:'reduce'});
   await ctx.route('**/*',r=>r.request().url().startsWith(origin+'/')?r.continue():r.abort());
   const p=await ctx.newPage(),errors=[];p.on('pageerror',e=>errors.push(e.message));
   await p.goto(origin+'/library');
   const journal=p.locator('#reader-journal');await journal.waitFor({state:'visible'});
   assert.equal(await journal.evaluate(el=>el.scrollWidth<=el.clientWidth+1),true);
   const source=await p.locator('#journal-source option').nth(1).getAttribute('value');
   assert(source.startsWith('https://'));
   await p.locator('#journal-source').selectOption(source);
   await p.locator('#journal-edition').fill('Synthetic test edition');
   await p.locator('#journal-version').fill('2027-test');
   await p.locator('#journal-language').fill('ar');
   await p.locator('#journal-position').fill('قسم ١٢');
   await p.locator('#journal-percent').fill('30');
   await p.locator('#journal-note').fill('<img src=x onerror=alert(1)> نص تجريبي');
   await p.locator('#journal-bookmark-label').fill('Test mark');
   await p.locator('#journal-add-mark').click();
   assert.equal(await p.locator('#journal-bookmarks li').count(),1);
   assert.equal(await p.evaluate(k=>JSON.parse(localStorage.getItem(k))[0].percent,key),30);
   await p.reload();
   await p.locator('#journal-saved').selectOption({index:1});
   assert.equal(await p.locator('#journal-note').inputValue(),'<img src=x onerror=alert(1)> نص تجريبي');
   assert.equal(await p.locator('#journal-note').getAttribute('dir'),'auto');
   assert.equal(await p.locator('#journal-bookmarks li').count(),1);
   await p.locator('#journal-mode').selectOption('audio');
   await p.locator('#journal-position').fill('00:12:44');
   await p.locator('#journal-form button[type=submit]').click();
   assert.equal(await p.evaluate(k=>JSON.parse(localStorage.getItem(k)).length,key),2);
   assert.equal(await journal.locator('audio,video,iframe').count(),0);
   const download=p.waitForEvent('download');await p.locator('#journal-export').click();assert.equal((await download).suggestedFilename(),'islamglobal-kitap-defteri.json');
   await p.goto(origin+'/privacy');await p.locator('#learning-erase').waitFor({state:'visible'});
   p.once('dialog',d=>d.accept());await p.locator('#learning-erase').click();
   assert.equal(await p.evaluate(k=>localStorage.getItem(k),key),null);assert.deepEqual(errors,[]);
   await ctx.close();
   console.log(engine.name()+': journal storage, bookmark, multilingual notes, audio separation, download, global erase, mobile width passed');
  }finally{await browser.close()}
 }
})().catch(e=>{console.error(e);process.exitCode=1});
