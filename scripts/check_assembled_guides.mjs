import assert from 'node:assert/strict';
import fs from 'node:fs';
import { chromium, webkit } from 'playwright';
import axe from 'axe-core';

const base = 'http://127.0.0.1:8000';
const locales = JSON.parse(fs.readFileSync('review-candidate/locales/navigation.json','utf8')).locales
  .filter(x => !['tr','en'].includes(x.code));
assert.equal(locales.length,31);
const report = [];
try {
  for (const [engine, browserType, width, height, mobile] of [
    ['chromium-desktop',chromium,1280,800,false],
    ['chromium-small',chromium,320,740,true],
    ['webkit-mobile',webkit,390,844,true],
  ]) {
    const browser = await browserType.launch({headless:true});
    try {
      const context = await browser.newContext({viewport:{width,height},isMobile:mobile,hasTouch:mobile,deviceScaleFactor:1});
      // The review gate checks local assets only, not third-party availability or playback.
      await context.route('**/*', route => new URL(route.request().url()).origin === base ? route.continue() : route.abort());
      const page = await context.newPage();
      const directory = await page.goto(base+'/languages',{waitUntil:'domcontentloaded'});
      assert(directory?.ok());
      const links=await page.locator('a[href^="/lang/"]').evaluateAll(nodes=>nodes.map(n=>n.getAttribute('href')));
      assert.deepEqual(links.sort(),locales.map(x=>'/lang/'+x.code).sort());
      for (const locale of locales) {
        const path='/lang/'+locale.code;
        try {
          const response=await page.goto(base+path,{waitUntil:'domcontentloaded'});
          assert(response?.ok(),path+' HTTP '+response?.status());
          assert.equal(new URL(page.url()).pathname,path);
          assert.equal(await page.locator('html').getAttribute('lang'),locale.code);
          // HTML defaults to LTR when dir is absent; RTL must remain explicit.
          const declaredDir=await page.locator('html').getAttribute('dir');
          assert.equal(declaredDir??'ltr',locale.direction);
          assert.equal(await page.locator('html').evaluate(n=>getComputedStyle(n).direction),locale.direction);
          assert.match(await page.locator('meta[name="robots"]').getAttribute('content'),/noindex/i);
          assert.equal(await page.locator('h1').count(),1);
          await page.waitForFunction(()=>{const i=document.querySelector('img.brand-art');return i?.complete&&i.naturalWidth>0;});
          const size=await page.evaluate(()=>({width:innerWidth,scroll:document.documentElement.scrollWidth}));
          assert(size.scroll<=size.width+1,JSON.stringify(size));
          await page.locator('.skip-link').focus();
          await page.keyboard.press('Enter');
          assert.equal(await page.locator('main').evaluate(n=>document.activeElement===n),true);
          let accessibility=null;
          if (!mobile) {
            await page.evaluate(axe.source);
            const result=await page.evaluate(async()=>window.axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}}));
            accessibility={violations:result.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)})),incomplete:result.incomplete.length};
            assert.equal(accessibility.violations.length,0,JSON.stringify(accessibility.violations));
          }
          report.push({engine,locale:locale.code,status:'PASS',size,accessibility});
        } catch(e) {
          report.push({engine,locale:locale.code,status:'FAIL',error:String(e).slice(0,1500)});
        }
      }
      await context.close();
    } finally { await browser.close(); }
  }
} finally {
  fs.writeFileSync('assembled-guide-browser-evidence.json',JSON.stringify(report,null,2)+'\n');
}
assert.equal(report.length,93);
assert.equal(report.filter(x=>x.status==='FAIL').length,0,JSON.stringify(report.filter(x=>x.status==='FAIL')));
console.log('93 assembled guide browser checks passed; editorial approval and live routing remain separate.');
