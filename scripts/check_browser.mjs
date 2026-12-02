import assert from 'node:assert/strict';
import {chromium,webkit} from 'playwright';
import axe from 'axe-core';
import fs from 'node:fs';
const base=process.env.TEST_BASE_URL||'http://127.0.0.1:8000';
const locales=JSON.parse(fs.readFileSync('site/locales/navigation.json','utf8')).locales;
const report=[];
async function check(name,fn){try{const detail=await fn();report.push({name,status:'PASS',detail:detail??null})}catch(e){report.push({name,status:'FAIL',detail:String(e).slice(0,1800)})}}
const routes=['/','/akademi','/kuran','/dinle','/marifetullah','/365-okuma'];
async function go(page,path){const r=await page.goto(base+path,{waitUntil:'domcontentloaded'});assert(r?.ok(),path+' HTTP '+r?.status())}
for(const [engine,browserType,width,height,mobile] of [['chromium-desktop',chromium,1280,800,false],['chromium-small',chromium,320,740,true],['webkit-mobile',webkit,390,844,true]]){
 const browser=await browserType.launch({headless:true});
 const context=await browser.newContext({viewport:{width,height},isMobile:mobile,hasTouch:mobile,deviceScaleFactor:1,reducedMotion:'reduce'});
 const page=await context.newPage();
 for(const path of routes){
  await check(engine+' layout '+path,async()=>{await go(page,path);const result=await page.evaluate(()=>{const n=document.querySelector('.ig-mobile-nav'),r=n?.getBoundingClientRect(),s=n&&getComputedStyle(n);return {screen:innerWidth,scroll:document.documentElement.scrollWidth,nav:s?.display,position:s?.position,bottom:r?.bottom,height:innerHeight,links:n?.querySelectorAll('a').length}});assert(result.scroll<=result.screen+1,JSON.stringify(result));assert.equal(result.links,5);if(mobile){assert.notEqual(result.nav,'none');assert.equal(result.position,'fixed');assert(Math.abs(result.bottom-result.height)<=2,JSON.stringify(result))}else assert.equal(result.nav,'none');return result});
  if(engine==='chromium-desktop')await check('axe WCAG A/AA '+path,async()=>{await page.evaluate(axe.source);const result=await page.evaluate(async()=>await window.axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}}));const violations=result.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>n.target).slice(0,5)}));assert.equal(violations.length,0,JSON.stringify(violations));return {passes:result.passes.length,incomplete:result.incomplete.length}});
 }
 await check(engine+' locale RTL and 33 switches',async()=>{await go(page,'/locale?lang=ar');await page.waitForFunction(()=>document.documentElement.lang==='ar');for(const locale of locales){await page.locator('#locale-picker').selectOption(locale.code);assert.equal(await page.locator('html').getAttribute('dir'),locale.direction);assert.equal(await page.locator('#locale-quran').textContent(),locale.labels.quran);assert.equal(await page.locator('#locale-scope').textContent(),locale.labels.scope);assert.equal(await page.locator('#locale-status').textContent(),locale.labels.review);assert.equal(await page.locator('#locale-scope').getAttribute('lang'),locale.code);const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1);assert(!overflow,locale.code+' horizontal overflow')}return {languages:33,rtl:['ar','fa','ur']}});
 await check(engine+' next unread actual scroll and focus',async()=>{await go(page,'/365-okuma');await page.evaluate(()=>localStorage.setItem('islamglobal-quran365-v1',JSON.stringify(Array.from({length:30},(_,i)=>i+1))));await page.reload();await page.locator('#reading-next').click();const target=page.locator('.day').filter({has:page.locator('input[data-day="31"]')});await target.waitFor({state:'visible'});assert.equal(await target.evaluate(n=>document.activeElement===n),true);const bounds=await target.boundingBox();assert(bounds&&bounds.y>=0&&bounds.y<height,JSON.stringify(bounds));assert.match(await page.locator('#reading-target-status').textContent(),/31/);assert.equal(await page.locator('input[data-day="31"]').isChecked(),false);return {target:31,bounds}});
 if(engine==='chromium-desktop'){
 await check('real QuranEnc audio playback and next ayah',async()=>{await go(page,'/dinle');await page.locator('#play').click();await page.waitForFunction(()=>{const a=document.getElementById('audio');return a.currentTime>0.25&&a.readyState>=2},{},{timeout:35000});const a=await page.locator('#audio').evaluate(e=>({seconds:e.currentTime,src:e.currentSrc}));assert(a.src.endsWith('/english_rwwad/001001.mp3'));await page.locator('#next').click();await page.waitForFunction(()=>{const a=document.getElementById('audio');return a.currentSrc.endsWith('/001002.mp3')&&a.currentTime>0.25&&a.readyState>=2},{},{timeout:35000});return {first:a,next:await page.locator('#audio').evaluate(e=>({seconds:e.currentTime,src:e.currentSrc}))}});
 }
 await context.close();await browser.close();
}
console.log(JSON.stringify(report,null,2));fs.writeFileSync('browser-evidence.json',JSON.stringify(report,null,2)+'\n');if(report.some(x=>x.status==='FAIL'))process.exitCode=1;
