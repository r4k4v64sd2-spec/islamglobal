import assert from 'node:assert/strict';
import fs from 'node:fs';
import {chromium} from 'playwright';
const base=process.env.TEST_BASE_URL||'http://127.0.0.1:8000';
const origin=new URL(base).origin;
const output='visual-evidence';
fs.mkdirSync(output,{recursive:true});
const checks=[];
const browser=await chromium.launch({headless:true});
try{
 for(const [name,width,height,touch] of [['desktop',1440,900,false],['tablet',768,1024,true],['mobile',390,844,true]]){
  const ctx=await browser.newContext({viewport:{width,height},hasTouch:touch,deviceScaleFactor:1,reducedMotion:'reduce'});
  await ctx.route('**/*',route=>new URL(route.request().url()).origin===origin?route.continue():route.abort());
  try{
   const page=await ctx.newPage();
   for(const [key,path] of [['home','/'],['contact','/iletisim'],['catalog','/world-languages'],['rtl','/locale?lang=ar']]){
    try{
     const response=await page.goto(base+path,{waitUntil:'domcontentloaded'});assert(response?.ok());
     if(key==='catalog')await page.waitForFunction(()=>document.querySelector('#world-total')?.textContent==='181');
     if(key==='rtl')await page.waitForFunction(()=>document.documentElement.lang==='ar');
     await page.evaluate(()=>document.fonts.ready);
     const filename=name+'-'+key+'.png';
     await page.screenshot({path:output+'/'+filename,animations:'disabled'});
     const layout=await page.evaluate(()=>({width:innerWidth,scroll:document.documentElement.scrollWidth,dir:getComputedStyle(document.documentElement).direction,heading:document.querySelector('h1')?.textContent?.trim(),title:document.title}));
     assert(layout.scroll<=layout.width+1,JSON.stringify(layout));assert(layout.heading&&layout.title);
     if(key==='rtl')assert.equal(layout.dir,'rtl');
     if(key==='contact'){assert.equal(layout.heading,'İletişim');assert.equal(await page.locator('#contact-dua').count(),1);}
     if(key==='home')assert.equal(layout.heading.replace(/\s+/g,' '),'İlimle öğren. Hikmetle yaşa.');
     if(key==='catalog'){
      assert.equal(await page.locator('.world-method').evaluate(n=>n.open),false);
      assert.equal(await page.locator('.world-goal-details').evaluate(n=>n.open),false);
      const jump=page.locator('.world-search-jump');const bounds=await jump.boundingBox();assert(bounds&&bounds.y+bounds.height<=height,JSON.stringify(bounds));
      await jump.click();assert.equal(await page.locator('#world-query').evaluate(n=>document.activeElement===n),true);
      const filterGroups=page.locator('.world-filters');
      assert.equal(await filterGroups.count(),2,'initial wave and all-language filters');
      for(const [index,queryId] of ['world-query','all-language-query'].entries()){
       const group=filterGroups.nth(index);assert.equal(await group.locator('#'+queryId).count(),1);
       const controls=await group.locator('input,select,button').evaluateAll(nodes=>nodes.map(n=>({height:n.getBoundingClientRect().height,width:n.getBoundingClientRect().width})));
       assert(controls.length===4&&controls.every(x=>x.height>=44&&x.width>=44),JSON.stringify({queryId,controls}));
      }
      await page.locator('#world-next').focus();await page.keyboard.press('Enter');
      assert.equal(await page.locator('#world-results').evaluate(n=>document.activeElement===n),true);
      assert.match(await page.locator('#world-status').textContent(),/2 \/ 4/);
      await page.screenshot({path:output+'/'+name+'-catalog-page2-focus.png',animations:'disabled'});
      await page.locator('#world-clear').click();assert.equal(await page.locator('#world-query').evaluate(n=>document.activeElement===n),true);
     }
     checks.push({name,key,width,height,screenshot:filename,layout,status:'PASS'});
    }catch(error){checks.push({name,key,width,height,status:'FAIL',detail:String(error).slice(0,1500)});}
   }
  }finally{await ctx.close();}
 }
}finally{await browser.close();fs.writeFileSync(output+'/report.json',JSON.stringify(checks,null,2)+'\n');console.log(JSON.stringify(checks));}
if(checks.length!==12||checks.some(x=>x.status!=='PASS'))process.exitCode=1;
