import assert from 'node:assert/strict';
import {chromium,webkit} from 'playwright';
import axe from 'axe-core';
import fs from 'node:fs';
const base=process.env.TEST_BASE_URL||'http://127.0.0.1:8000';
const locales=JSON.parse(fs.readFileSync('site/locales/navigation.json','utf8')).locales;
const report=[];
async function check(name,fn){try{const detail=await fn();report.push({name,status:'PASS',detail:detail??null})}catch(e){report.push({name,status:'FAIL',detail:String(e).slice(0,1800)})}}
const routes=['/','/akademi','/kuran','/dinle','/marifetullah','/365-okuma'];
// A keyboard event can resolve before a same-document navigation is observable.
async function expectFragment(tab,fragment){
 await tab.waitForURL(url=>url.hash===fragment,{timeout:8000,waitUntil:'domcontentloaded'});
 assert.equal(new URL(tab.url()).hash,fragment);
 await tab.locator(fragment).waitFor({state:'attached',timeout:8000});
}
async function go(page,path){const r=await page.goto(base+path,{waitUntil:'domcontentloaded'});assert(r?.ok(),path+' HTTP '+r?.status())}
for(const [engine,browserType,width,height,mobile] of [['chromium-desktop',chromium,1280,800,false],['chromium-small',chromium,320,740,true],['webkit-mobile',webkit,390,844,true]]){
 const browser=await browserType.launch({headless:true});
 const contextOptions={viewport:{width,height},isMobile:mobile,hasTouch:mobile,deviceScaleFactor:1,reducedMotion:'reduce'};
 const context=await browser.newContext(contextOptions);
 const page=await context.newPage();
 for(const path of routes){
  await check(engine+' layout '+path,async()=>{await go(page,path);const result=await page.evaluate(()=>{const n=document.querySelector('.ig-mobile-nav'),r=n?.getBoundingClientRect(),s=n&&getComputedStyle(n);return {screen:innerWidth,scroll:document.documentElement.scrollWidth,nav:s?.display,position:s?.position,bottom:r?.bottom,height:innerHeight,links:n?.querySelectorAll('a').length}});assert(result.scroll<=result.screen+1,JSON.stringify(result));assert.equal(result.links,5);if(mobile){assert.notEqual(result.nav,'none');assert.equal(result.position,'fixed');assert(Math.abs(result.bottom-result.height)<=2,JSON.stringify(result));const targets=await page.locator('.ig-mobile-nav a').evaluateAll(nodes=>nodes.map(n=>({width:n.getBoundingClientRect().width,height:n.getBoundingClientRect().height,label:n.getAttribute('aria-label')})));assert(targets.every(t=>t.width>=44&&t.height>=44&&t.label),JSON.stringify(targets));await page.locator('.ig-mobile-nav a').first().focus();assert(await page.locator('.ig-mobile-nav a').first().evaluate(n=>document.activeElement===n));}else assert.equal(result.nav,'none');return result});
  if(engine==='chromium-desktop')await check('axe WCAG A/AA '+path,async()=>{await page.evaluate(axe.source);const result=await page.evaluate(async()=>await window.axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}}));const violations=result.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>n.target).slice(0,5)}));assert.equal(violations.length,0,JSON.stringify(violations));return {passes:result.passes.length,incomplete:result.incomplete.length}});
 }

 await check(engine+' public ISLAMGLOBAL scope status stays offline',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try {
   const tab=await ctx.newPage(),requests=[],errors=[];
   tab.on('pageerror',e=>errors.push(e.message));
   await tab.addInitScript(()=>{
    const start=window.setInterval,stop=window.clearInterval;
    window.setInterval=(fn,ms,...args)=>{
     if(ms!==3600000)return start(fn,ms,...args);
     window.hourCallback=fn;
     return -77;
    };
    window.clearInterval=id=>{
     if(id===-77)window.hourCallback=null;
     else stop(id);
    };
   });
   await ctx.route('**/*',route=>{
    const r=route.request(),url=new URL(r.url());
    if(url.origin===new URL(base).origin)return route.continue();
    requests.push([url.hostname,r.headers().referer||'',r.headers().cookie||'']);
    return route.fulfill({status:503,headers:{'access-control-allow-origin':'*'},body:'test'});
   });
   await go(tab,'/progress');
   await tab.waitForLoadState('load');
   assert.match(await tab.locator('h1').innerText(),/ISLAMGLOBAL kapsamı ve açık işler/);
   const body=await tab.locator('main').innerText();
   assert(!/Vaulta|GLOBALWEP|Kripto|raw\.githubusercontent\.com/i.test(body));
   assert.equal(await tab.locator('#hourly,#refresh,#snapshot,#overview').count(),0);
   assert.equal(await tab.evaluate(()=>Boolean(window.hourCallback)),false);
   assert.deepEqual(requests,[]);
   await tab.getByRole('link',{name:'Eksikler ve katkı yolları'}).press('Enter');
   await tab.waitForURL('**/destek.html');
   assert.deepEqual(requests,[]);
   assert.deepEqual(errors,[]);
   return {width,publicIslamGlobalScope:true,externalRequests:0,legacyPrivateTestsSeparate:true};
  } finally {await ctx.close()}
 });
 await check(engine+' English preview uses local assets and handles optional installation',async()=>{
  const ctx=await browser.newContext({...contextOptions,timezoneId:'UTC'});
  const external=[],errors=[];
  try{
   await ctx.route('**/*',route=>{
    const url=new URL(route.request().url());
    if(url.origin===new URL(base).origin)return route.continue();
    external.push(url.origin);
    return route.abort();
   });
   const tab=await ctx.newPage();
   tab.on('pageerror',err=>errors.push(err.message));
   await tab.clock.setFixedTime(new Date('2026-12-31T12:00:00Z'));
   await go(tab,'/en');
   await tab.waitForLoadState('load');
   const today=tab.locator('#friday-reminder strong:visible');
   assert.deepEqual(await today.allTextContents(),['Friday prayer is tomorrow.']);
   assert(await tab.locator('.brand-art').evaluate(img=>img.complete && img.naturalWidth>0));
   assert.equal(await tab.locator('link[rel=manifest]').getAttribute('href'),'/ig-reader.webmanifest');
   for(const [date,expected] of [['2027-01-01',['Friday prayer is today.']],['2027-01-02',[]]]){
    await tab.clock.setFixedTime(new Date(date+'T12:00:00Z'));
    await tab.evaluate(()=>window.dispatchEvent(new Event('pageshow')));
    assert.deepEqual(await today.allTextContents(),expected);
   }
   const button=tab.locator('#install-button');
   assert.equal(await button.count(),1);
   assert(await button.isHidden());
   await tab.evaluate(()=>{
    window.testOffers=0;
    const offer=new Event('beforeinstallprompt',{cancelable:true});
    offer.prompt=async()=>{window.testOffers++};
    window.dispatchEvent(offer);
   });
   assert(await button.isVisible());
   await button.press('Enter');
   assert(await button.isHidden());
   assert.equal(await tab.evaluate(()=>window.testOffers),1);
   assert.deepEqual(errors,[]);
   assert.deepEqual(external,[]);
   return {width,offsite:external.length,calendar:'Thu/Fri/Sat UTC',installation:'synthetic offer, keyboard'};
  }finally{await ctx.close()}
 });
 await check(engine+' diamond home computed contrast and reduced motion',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();
   await go(tab,'/');
   const modes=[];
   for(const mode of ['light','dark']){
    const isDark=await tab.locator('html').evaluate(n=>n.classList.contains('dark'));
    if(isDark!==(mode==='dark'))await tab.locator('#theme').click();
    assert.equal(await tab.locator('html').evaluate(n=>n.classList.contains('dark')),mode==='dark');
    const result=await tab.evaluate(()=>{
     function luminance(color){
      const m=/^rgb\((\d+),\s*(\d+),\s*(\d+)\)$/.exec(color);
      if(!m)throw new Error('Expected opaque computed RGB: '+color);
      const [r,g,b]=m.slice(1).map(Number).map(v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4});
      return .2126*r+.7152*g+.0722*b;
     }
     function pair(node,surface){const a=luminance(getComputedStyle(node).color),b=luminance(getComputedStyle(surface).backgroundColor);return (Math.max(a,b)+.05)/(Math.min(a,b)+.05)}
     const cards=[...document.querySelectorAll('.v4-card')];
     const ratios=cards.flatMap(c=>[pair(c.querySelector('h3'),c),pair(c.querySelector('p'),c)]);
     for(const selector of ['.v4-primary','.v4-search .btn']){const n=document.querySelector(selector);ratios.push(pair(n,n))}
     return {cards:cards.length,minContrast:Math.min(...ratios),motionDisabled:cards.every(c=>getComputedStyle(c).transitionDuration.split(',').every(t=>parseFloat(t)===0)),overflow:document.documentElement.scrollWidth>innerWidth+1};
    });
    assert(result.cards>=6,JSON.stringify(result));
    assert(result.minContrast>=7,JSON.stringify(result));
    assert(result.motionDisabled&&!result.overflow,JSON.stringify(result));
    const card=tab.locator('.v4-card').first();
    await card.focus();
    assert(await card.evaluate(n=>document.activeElement===n));
    modes.push({mode,...result});
   }
   return {scope:'Selected home card text and two controls only; not full WCAG AAA certification',modes};
  }finally{await ctx.close()}
 });

 await check(engine+' flagship language menu and readable home cards',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();await go(tab,'/');
   const menu=tab.locator('.v4-top .ig-language summary');
   await menu.focus();await tab.keyboard.press('Enter');
   const panel=tab.locator('.v4-top .ig-language .ig-panel');
   assert.equal(await panel.locator('a[lang]').count(),33);
   assert.match(await menu.textContent(),/Dünya dilleri/);
   assert.match(await panel.innerText(),/181 dil kimliği ilk dalgadır/);
   assert.equal(await panel.locator('a[href="/world-languages"]').count(),1);
   const bounds=await panel.boundingBox();assert(bounds&&bounds.x>=0&&bounds.x+bounds.width<=width+1,JSON.stringify(bounds));
   const cards=await tab.locator('.v4-card').evaluateAll(nodes=>nodes.map(n=>({body:parseFloat(getComputedStyle(n.querySelector('p')).fontSize),height:n.getBoundingClientRect().height,width:n.getBoundingClientRect().width})));
   assert(cards.length===6&&cards.every(n=>n.body>=14&&n.height>=44&&n.width>=44),JSON.stringify(cards));
   await menu.focus();await tab.keyboard.press('Enter');
   assert.equal(await panel.isVisible(),false);
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   return {languageChoices:33,cardCount:cards.length,viewport:width};
  }finally{await ctx.close()}
 });


 await check(engine+' accessible shahada, all-languages link and local-only voice guide',async()=>{
  const ctx=await browser.newContext(contextOptions),external=[],errors=[];
  try {
   await ctx.route('**/*',route=>{const u=new URL(route.request().url());if(u.origin===new URL(base).origin)return route.continue();external.push(u.hostname);return route.abort()});
   const tab=await ctx.newPage();tab.on('pageerror',e=>errors.push(e.message));
   await tab.addInitScript(()=>{
    const remote={lang:'tr-TR',localService:false},local={lang:'en-US',localService:true};
    window.guideCalls=[];window.guideCancels=0;
    Object.defineProperty(window,'speechSynthesis',{configurable:true,value:{
     getVoices:()=>[remote,local],addEventListener(){},
     speak(u){window.guideCalls.push({text:u.text,lang:u.lang,local:u.voice.localService});window.guideCurrent=u},
     cancel(){window.guideCancels++}
    }});
    Object.defineProperty(window,'SpeechSynthesisUtterance',{configurable:true,value:function(text){this.text=text}});
   });
   await go(tab,'/');
   const shahada=tab.locator('.ig-home-shahada'),lang=tab.locator('#home-voice-lang'),start=tab.locator('#home-voice-start'),stop=tab.locator('#home-voice-stop'),status=tab.locator('#home-voice-status'),world=tab.locator('.ig-world-direct');
   await tab.waitForFunction(()=>!document.getElementById('home-voice-lang').disabled);
   assert.equal(await shahada.locator('[lang=ar]').getAttribute('dir'),'rtl');
   assert.match(await shahada.innerText(),/Kur’ân âyeti değildir/);
   assert.equal(await world.getAttribute('href'),'/world-languages');
   assert(await world.isVisible());
   await world.focus();assert(await world.evaluate(n=>document.activeElement===n));
   assert(await start.isDisabled());
   assert.match(await status.textContent(),/No local voice/);
   assert.deepEqual(await tab.evaluate(()=>window.guideCalls),[]);
   await lang.selectOption('en');assert(!(await start.isDisabled()));
   await start.focus();await start.press('Enter');
   assert.deepEqual(await tab.evaluate(()=>window.guideCalls),[{text:'Open the world languages link to choose a language. Use the reading and learning menus to explore the website.',lang:'en-US',local:true}]);
   assert(await start.isDisabled());assert(!(await stop.isDisabled()));
   await stop.click();assert.equal(await tab.evaluate(()=>window.guideCancels),1);
   assert.match(await status.textContent(),/Guide stopped/);
   const bounds=await tab.locator('.ig-world-direct, .ig-voice-controls button, .ig-voice-controls select').evaluateAll(nodes=>nodes.map(n=>{const r=n.getBoundingClientRect();return {x:r.x,right:r.right,h:r.height,w:r.width}}));
   assert(bounds.every(r=>r.x>=0&&r.right<=width+1&&r.h>=44&&r.w>=44),JSON.stringify(bounds));
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   assert.deepEqual(external,[]);assert.deepEqual(errors,[]);
   await world.click();await tab.waitForURL('**/world-languages');
   const nojs=await browser.newContext({...contextOptions,javaScriptEnabled:false});
   try{const p=await nojs.newPage();await go(p,'/');assert(await p.locator('.ig-world-direct').isVisible());assert(await p.locator('#home-voice-text').isVisible());assert(await p.locator('#home-voice-text-en').isVisible());assert(await p.locator('#home-voice-start').isDisabled());}finally{await nojs.close()}
   return {localVoiceOnly:true,autoplay:false,remoteVoiceBlocked:true,noExternalRequests:true,keyboard:true,textFallback:true,viewport:width};
  }finally{await ctx.close()}
 });


 await check(engine+' home appearance settings respect device privacy and simplified navigation',async()=>{
   const ctx=await browser.newContext(contextOptions),external=[],errors=[];
   try{
    await ctx.route('**/*',route=>{const u=new URL(route.request().url());if(u.origin===new URL(base).origin)return route.continue();external.push(u.hostname);return route.abort()});
    const tab=await ctx.newPage();tab.on('pageerror',e=>errors.push(e.message));await go(tab,'/');
    const settings=tab.locator('#home-access-settings'),menu=tab.locator('#home-simple-nav'),large=tab.locator('#home-access-large'),contrast=tab.locator('#home-access-contrast'),motion=tab.locator('#home-access-motion'),remember=tab.locator('#home-access-remember'),reset=tab.locator('#home-access-reset');
    await tab.waitForFunction(()=>!document.getElementById('home-access-options').disabled);
    await settings.locator('summary').click();
    const prior=await tab.locator('#home-voice-text').evaluate(n=>parseFloat(getComputedStyle(n).fontSize));
    await large.check();await contrast.check();await motion.check();
    assert.equal(await tab.locator('body').getAttribute('data-ig-large'),'true');
    assert.equal(await tab.locator('body').getAttribute('data-ig-contrast'),'true');
    assert.equal(await tab.locator('body').getAttribute('data-ig-reduce-motion'),'true');
    const sample=await tab.locator('#home-voice-text').evaluate(n=>({font:parseFloat(getComputedStyle(n).fontSize),color:getComputedStyle(n).color,transition:getComputedStyle(n).transitionDuration,scroll:document.documentElement.scrollWidth,width:innerWidth}));
    assert(sample.font>prior,JSON.stringify(sample));assert.equal(sample.color,'rgb(0, 0, 0)');assert.equal(sample.transition,'0s');
    assert(sample.scroll<=sample.width+1,JSON.stringify(sample));
    assert.equal(await tab.evaluate(()=>localStorage.getItem('islamglobal.home.accessibility.v1')),null);
    await menu.locator('summary').click();
    const links=menu.locator('nav a');assert.equal(await links.count(),6);assert(await links.first().isVisible());
    const targets=await links.evaluateAll(ns=>ns.map(n=>{const r=n.getBoundingClientRect();return [r.width,r.height,r.left,r.right]}));assert(targets.every(([w,h,l,r])=>w>=44&&h>=44&&l>=0&&r<=width+1),JSON.stringify(targets));
    await links.first().focus();assert(await links.first().evaluate(n=>n===document.activeElement));
    await remember.check();const value=await tab.evaluate(()=>JSON.parse(localStorage.getItem('islamglobal.home.accessibility.v1')));assert.deepEqual(value,{large:true,contrast:true,reduceMotion:true});
    await go(tab,'/');await tab.waitForFunction(()=>document.body.dataset.igLarge==='true');await settings.locator('summary').click();assert(await large.isChecked());assert(await remember.isChecked());
    await reset.click();assert(!(await large.isChecked()));assert(!(await remember.isChecked()));assert.equal(await tab.locator('body').getAttribute('data-ig-large'),'false');assert.equal(await tab.evaluate(()=>localStorage.getItem('islamglobal.home.accessibility.v1')),null);
    assert.deepEqual(external,[]);assert.deepEqual(errors,[]);
    const blocked=await browser.newContext(contextOptions);
    try{const p=await blocked.newPage();await p.addInitScript(()=>Object.defineProperty(window,'localStorage',{configurable:true,get(){throw new Error('storage blocked')}}));await go(p,'/');await p.locator('#home-access-settings summary').click();assert(await p.locator('#home-access-remember').isDisabled());await p.locator('#home-access-large').check();assert.equal(await p.locator('body').getAttribute('data-ig-large'),'true');}finally{await blocked.close()}
    const nojs=await browser.newContext({...contextOptions,javaScriptEnabled:false});
    try{const p=await nojs.newPage();await go(p,'/');await p.locator('#home-simple-nav summary').click();assert(await p.locator('#home-simple-nav nav a').first().isVisible());assert.notEqual(await p.locator('#home-access-options').getAttribute('disabled'),null);assert(await p.locator('#home-access-large').isDisabled());}finally{await nojs.close()}
    return {largeText:true,highContrast:true,reducedMotion:true,optInStorage:true,reset:true,storageBlockedFallback:true,noJSMenu:true,viewport:width,physicalAT:'not tested'};
   }finally{await ctx.close()}
 });

 await check(engine+' home primary navigation exposes all destinations without swiping',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try {
   const tab=await ctx.newPage();
   await go(tab,'/');
   const links=tab.locator('.v4-navigation a');
   const result=await links.evaluateAll(nodes=>({width:innerWidth,scroll:document.documentElement.scrollWidth,navScroll:nodes[0].parentElement.scrollWidth,navClient:nodes[0].parentElement.clientWidth,items:nodes.map(n=>{const r=n.getBoundingClientRect();return {path:n.getAttribute('href'),left:r.left,right:r.right,top:r.top,bottom:r.bottom,width:r.width,height:r.height}})}));
   assert.deepEqual(result.items.map(x=>x.path),['/','/kuran','/akademi','/library','/kaynaklar','/videolar','/muzik.html','/istatistik','/iletisim']);
   assert(result.scroll<=result.width+1 && result.navScroll<=result.navClient+1,JSON.stringify(result));
   assert(result.items.every(x=>x.left>=0&&x.right<=result.width+1&&x.top>=0&&x.bottom<=height&&x.height>=44&&(!mobile||x.width>=44)),JSON.stringify(result));
   await links.first().focus();
   for(let i=0;i<result.items.length;i++){
    // Safari may skip links in normal Tab navigation depending on keyboard settings.
    if(engine==='webkit-mobile') await links.nth(i).focus();
    assert(await links.nth(i).evaluate(n=>document.activeElement===n),'navigation focus '+i);
    if(i<result.items.length-1&&engine!=='webkit-mobile') await tab.keyboard.press('Tab');
   }
   await go(tab,'/en');
   assert.equal(await tab.locator('.directory-nav a[href="/muzik.html"]').count(),1);
   return {navigationLinks:result.items.length,viewport:width,navScroll:result.navScroll,navClient:result.navClient};
  }finally{await ctx.close()}
 });

 await check(engine+' world catalog search, guide filter and layout',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();await go(tab,'/world-languages');
   await tab.locator('#world-query').waitFor();
   await tab.waitForFunction(()=>!document.getElementById('world-query').disabled);
   assert.equal(await tab.locator('#world-total').textContent(),'181');
   assert.equal(await tab.locator('#world-distinct').textContent(),'167');
   await tab.waitForFunction(()=>document.getElementById('world-goal-total').textContent==='181');
   assert.equal(await tab.locator('#world-goal-base').textContent(),'167');
   assert.equal(await tab.locator('#world-goal-extra').textContent(),'14');
   assert.equal(await tab.locator('#world-goal-list li').count(),14);
   assert.equal(await tab.locator('#world-goal-list a').count(),0);
   await tab.locator('section[aria-labelledby=world-goal-heading] details summary').click();
   assert.equal(await tab.locator('#world-goal-list li').first().isVisible(),true);
   assert.equal(await tab.locator('#world-guides').textContent(),'33');
   await tab.locator('#world-guide').selectOption('available');
   assert.equal(await tab.locator('#world-results li').count(),33);
   assert.equal(await tab.locator('#world-results li a').count(),33);
   await tab.locator('#world-guide').selectOption('pending');
   assert.equal(await tab.locator('#world-results li a').count(),0);
   await tab.locator('#world-clear').click();
   // Derive the expected draft count from the source inventory; structural tests independently validate all entries.
   const source=fs.readFileSync('site/world-languages.js','utf8');
   const draftData=JSON.parse(source.split('const navigationDrafts=')[1].split(';\n// NAV-DRAFTS-END')[0]);
   const expectedTags=Object.keys(draftData).sort();
   assert.equal(await tab.locator('#world-drafts').textContent(),String(expectedTags.length));
   await tab.locator('#world-guide').selectOption('draft');
   const seen=[];
   for(let pageIndex=0;pageIndex<Math.ceil(expectedTags.length/50);pageIndex++){
    const entries=tab.locator('#world-results li');
    const count=await entries.count();
    assert.equal(count,Math.min(50,expectedTags.length-pageIndex*50));
    assert.equal(await tab.locator('#world-results li details.world-nav-draft').count(),count);
    assert.equal(await tab.locator('#world-results li a').count(),0);
    seen.push(...await entries.locator('.world-nav-draft p[lang]').evaluateAll(nodes=>nodes.filter((_,i)=>i%2===0).map(n=>n.lang)));
    if(pageIndex+1<Math.ceil(expectedTags.length/50)){assert.equal(await tab.locator('#world-next').isDisabled(),false);await tab.locator('#world-next').click();}
   }
   assert.deepEqual(seen.sort(),expectedTags);
   assert.equal(await tab.locator('#world-next').isDisabled(),true);
   await tab.locator('#world-clear').click();
   const catalog=JSON.parse(fs.readFileSync('site/locales/current-languages.json','utf8'));
   const missing=catalog.rows.filter(r=>!r.existingGuide&&!Object.hasOwn(draftData,r.tag));
   assert.equal(await tab.locator('#world-missing').textContent(),String(missing.length));
   await tab.locator('#world-guide').selectOption('missing');
   let missingSeen=0;
   for(let i=0;i<Math.max(1,Math.ceil(missing.length/50));i++){
    const entries=tab.locator('#world-results li');
    const count=await entries.count();
    assert.equal(count,Math.max(0,Math.min(50,missing.length-i*50)));
    assert.equal(await entries.locator('a, details.world-nav-draft').count(),0);
    assert.equal(await entries.getByText('Arayüz taslağı bekliyor / UI draft pending',{exact:true}).count(),count);
    missingSeen+=count;
    if(i+1<Math.ceil(missing.length/50))await tab.locator('#world-next').click();
   }
   assert.equal(missingSeen,missing.length);
   await tab.locator('#world-clear').click();
   await tab.locator('#world-query').fill('Hebrew');
   const draft=tab.locator('#world-results li details.world-nav-draft');
   assert.equal(await draft.count(),1);
   await draft.locator('summary').click();
   assert.equal(await draft.evaluate(e=>e.open),true);
   assert.equal(await draft.locator('p[lang="he"][dir="rtl"]').count(),2);
   assert.equal(await draft.locator('a').count(),0);
   await tab.locator('#world-clear').click();
   await tab.locator('#world-query').fill('nonexistent-language-test-123');
   assert.equal(await tab.locator('#world-results li').count(),0);
   assert(await tab.locator('#world-next').isDisabled());
   await tab.locator('#world-clear').click();
   assert.equal(await tab.locator('#world-results li').count(),50);
   await tab.locator('#world-next').click();
   assert.match(await tab.locator('#world-status').textContent(),/2 \/ 4/);
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   return {cldrLocaleEntries:181,cldrDistinctIds:167,plannedDistinctIds:181,supplementalIds:14,guides:33,viewport:width};
  }finally{await ctx.close()}
 });

 await check(engine+' world catalog rejects duplicate and invalid language rows',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();
   const row={tag:'en',name:'English',iso6393:'eng',level:'modern',existingGuide:true,translationStatus:'not_verified'};
   for(const rows of [[row,{...row,tag:'EN'}],[{...row,level:'invalid'}],[{...row,translationStatus:'verified'}],[null]]){
    await tab.route('**/locales/current-languages.json',route=>route.fulfill({json:{rows}}));
    await go(tab,'/world-languages');
    await tab.waitForFunction(()=>document.getElementById('world-status').textContent.includes('Catalog unavailable'));
    assert(await tab.locator('#world-query').isDisabled());
    assert.equal(await tab.locator('#world-results li a').count(),0);
    await tab.unroute('**/locales/current-languages.json');
   }
   await tab.route('**/locales/language-goal-extension.json',route=>route.fulfill({json:{rows:[]}}));
   await go(tab,'/world-languages');
   await tab.waitForFunction(()=>document.getElementById('world-goal-status').textContent.includes('could not be verified'));
   assert.equal(await tab.locator('#world-goal-total').textContent(),'—');
   assert.equal(await tab.locator('#world-goal-list li').count(),0);
   await tab.waitForFunction(()=>!document.getElementById('world-query').disabled);
   assert.equal(await tab.locator('#world-total').textContent(),'181');
   return {invalidCatalogs:4,invalidGoalExpansion:1};
  }finally{await ctx.close()}
 });

 await check(engine+' read a foundation, follow an academy deep link and search lesson text privately',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();
   const fits=async()=>assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'lesson overflow at '+width);
   await go(tab,'/');
   await tab.locator('.lesson-start a').first().click();
   await tab.locator('#sehadet .explain').waitFor({state:'visible'});
   await expectFragment(tab,'#sehadet');
   assert.equal(await tab.locator('.ig-lesson .answer').count(),11);
   const q=tab.locator('#sehadet .answer');
   assert.equal(await q.locator('p').isVisible(),false);
   await q.locator('summary').focus();await tab.keyboard.press('Enter');
   assert(await q.locator('p').isVisible());await fits();
   await tab.locator('#sehadet .lesson-next').click();
   await expectFragment(tab,'#namaz');
   await go(tab,'/');
   await tab.locator('.lesson-start a').last().click();
   await tab.locator('#a5 .explain').waitFor({state:'visible'});
   await expectFragment(tab,'#a5');
   assert.equal(await tab.locator('.area .ig-lesson').count(),44);
   assert.equal(await tab.locator('.area ol li').count(),418);
   await fits();
   const requests=[];tab.on('request',r=>requests.push(r.url()));
   await tab.locator('#search').fill('dara alınmamış');
   await tab.locator('#a32 .ig-lesson').waitFor({state:'visible'});
   assert.equal(await tab.locator('.area:visible').count(),1);
   assert.equal(await tab.locator('#a32 li:visible').count(),0);
   await tab.locator('#a32 .answer summary').click();
   assert.match(await tab.locator('#a32 .answer p').innerText(),/1\.040 gram/);
   assert(!tab.url().includes('dara')&&!requests.some(url=>url.includes('dara')));
   await fits();
   await tab.locator('#ig-clear-search').click();
   assert.equal(await tab.locator('.area:visible').count(),44);
   await tab.locator('#expand').click();
   await tab.evaluate(()=>document.querySelectorAll('.answer').forEach(d=>d.open=true));
   await fits();
   return {width,foundation:11,areas:44,topicIndex:418,search:'body without URL',deepLinks:true};
  }finally{await ctx.close()}
 });
 await check(engine+' academy topic 14 opens individual practice lessons',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage();
   await go(tab,'/akademi#a14');
   const links=tab.locator('#a14 .sublesson');
   assert.equal(await links.count(),14);
   await links.first().focus();await tab.keyboard.press('Enter');
   const lesson=tab.locator('#abdest');
   await lesson.locator('ol').waitFor({state:'visible'});
   await expectFragment(tab,'#abdest');
   assert.equal(await lesson.locator('ol li').count(),5);
   await lesson.locator('summary').focus();await tab.keyboard.press('Enter');
   assert(await lesson.locator('details p').isVisible());
   await lesson.locator('nav a').last().click();
   await expectFragment(tab,'#gusul');
   assert.equal(await tab.locator('article').count(),14);
   await tab.evaluate(()=>document.querySelectorAll('details').forEach(el=>el.open=true));
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await tab.locator('footer a').click();
   await tab.locator('#a14 .sublesson').first().waitFor({state:'visible'});
   await expectFragment(tab,'#a14');
   return {width,lessons:14,keyboard:true,theme:'dark',backToTopic:true};
  }finally{await ctx.close()}
 });
 await check(engine+' filter available topics and read all linked practice chapters',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage();
   const fits=async()=>assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),tab.url());
   await go(tab,'/akademi');
   await tab.locator('#only-lessons').check();
   const links=tab.locator('.area .sublesson:visible');
   const catalog=JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8'));
   const detailed=catalog.lessons.filter(l=>l.id.includes('-T'));
   assert.deepEqual(await links.evaluateAll(a=>a.map(x=>x.getAttribute('href'))),detailed.map(l=>l.url));
   await fits();
   await tab.locator('#search').fill('rukye');
   const rukye=tab.locator('#a18 a[href$="#rukye"]');
   await rukye.focus();await tab.keyboard.press('Enter');
   const answer=tab.locator('#rukye details');
   await answer.locator('summary').focus();await tab.keyboard.press('Enter');
   assert(await answer.locator('p').isVisible());
   await expectFragment(tab,'#rukye');
   assert(await tab.locator('#kuran-dualari [dir=rtl][lang=ar]').isVisible());
   const pages=[...new Set(detailed.map(l=>l.url.split('#')[0]))].filter(u=>u.endsWith('-dersleri.html'));
   let count=0;
   for(const path of pages){
    if(!new URL(tab.url()).pathname.endsWith(path.replace('.html',''))&&new URL(tab.url()).pathname!==path)await go(tab,path);
    const ids=await tab.locator('article:not(.scope-withheld)').evaluateAll(nodes=>nodes.map(a=>{
      a.querySelector('details').open=true;
      if(!a.querySelector('.try p')||!a.querySelector('.src a[href^="https://"]')||!a.querySelector('details p'))throw Error(a.id);
      return a.id;
    }));
    assert.deepEqual(ids,detailed.filter(l=>l.url.startsWith(path+'#')).map(l=>l.url.split('#')[1]));
    count+=ids.length;await fits();
   }
   assert(count>=84);
   return {width,chapters:pages.length,articles:count,available:detailed.length,keyboard:true,arabic:true};
  }finally{await ctx.close()}
 });
 await check(engine+' local two-way source lookup, paging, privacy and fallback',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();await go(tab,'/');
   await tab.locator('.v4-suggestions a[href="/bilgi-bankasi.html"]').click();
   const input=tab.locator('#lookup');
   await input.waitFor({state:'visible',timeout:6000});
   const calls=[];tab.on('request',r=>calls.push(r.url()));
   await tab.locator('#more').click();
   assert.equal(await tab.locator('#matches article').count(),24);
   await input.fill('2:201');
   const target='a[href="/dua-zikir-dersleri.html#kuran-dualari"]';
   assert(await tab.locator('#matches h2 '+target).isVisible());
   await tab.locator('#view').selectOption('sources');
   assert.equal(await tab.locator('#matches article').count(),1);
   assert.match(await tab.locator('#matches h2').innerText(),/Bakara 2\/201/);
   assert(await tab.locator('#matches .src '+target).isVisible());
   await tab.locator('#kind').selectOption({label:'Hadis'});
   assert.equal(await tab.locator('#matches article').count(),0);
   await input.fill('Müslim 8a');
   assert(await tab.locator('#matches a[href="https://sunnah.com/muslim:8a"]').isVisible());
   await tab.locator('#reset').click();assert(await input.evaluate(n=>document.activeElement===n));
   await input.fill('IG-03-T009');
   assert(await tab.locator('#matches a[href$="#gayb-bilgisi"]').isVisible());
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   assert(!new URL(tab.url()).search&&!new URL(tab.url()).hash);
   await input.fill('رَبَّنَا آتِنَا');
   await tab.locator('#wide').check();
   await tab.locator('#matches h2 '+target).waitFor({state:'visible',timeout:5000});
   await tab.locator('#view').selectOption('sources');
   for(const ref of ['2:201','Bakara 201','q:2:201']){
    await input.fill(ref);
    assert.deepEqual(await tab.locator('#matches h2 a').evaluateAll(a=>a.map(n=>n.href)),['https://quran.com/2:201?translations=77']);
   }
   await input.fill('Müslim 8a');
   assert.deepEqual(await tab.locator('#matches h2 a').evaluateAll(a=>a.map(n=>n.href)),['https://sunnah.com/muslim:8a']);
   await tab.locator('#view').selectOption('lessons');
   await input.fill('Yemâme sonrasında');
   assert(await tab.locator('#matches a[href$="#mushaf-tarihi"]').isVisible());
   assert(!calls.some(u=>/2:201|IG-03|muslim|8a|2%3A201|yemame|%D8%/i.test(u)));
   assert.equal(calls.filter(u=>u.endsWith('/ders-metinleri.json')).length,1);
   await tab.route('**/ders-katalogu.json',r=>r.fulfill({json:{schema:2,sources:[{url:'data:,invalid'}],lessons:[{}]}}));
   await tab.reload();
   await tab.getByText(/Dizin açılamadı/).waitFor({timeout:5000});
   assert.equal(await tab.locator('#matches a').count(),0);
   assert(await tab.locator('.choices a[href="/akademi"]').isVisible());
   return {width,reverse:true,typedTermsInRequests:false,invalidDataFallback:true};
  }finally{await ctx.close()}
 });
 await check(engine+' compact navigation and nine prayer steps without JavaScript',async()=>{
  const ctx=await browser.newContext({...contextOptions,javaScriptEnabled:false});
  try{
   const tab=await ctx.newPage();await go(tab,'/');
   assert(!await tab.locator('.all-paths').evaluate(n=>n.open));
   await tab.locator('.all-paths summary').focus();await tab.keyboard.press('Enter');
   assert.equal(await tab.locator('.all-paths .ig-entry:visible').count(),23);
   await tab.locator('.v4-suggestions a[href$="#iki-rekat"]').click();
   await tab.locator('#iki-rekat').waitFor({state:'visible'});
   assert.equal(await tab.locator('#iki-rekat li').count(),9);
   await tab.locator('#iki-rekat a[href="#ikinci-rekat"]').click();
   await expectFragment(tab,'#ikinci-rekat');
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   return {width,js:false,steps:9};
  }finally{await ctx.close()}
 });
 await check(engine+' read workshops offline after load and reveal explanations without scripts',async()=>{
  const ctx=await browser.newContext({...contextOptions,javaScriptEnabled:false,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage();
   const offsite=[];
   tab.on('request',r=>{if(new URL(r.url()).origin!==new URL(base).origin)offsite.push(r.url())});
   const fit=async()=>assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),tab.url());
   await go(tab,'/');
   assert.equal(await tab.locator('.ig-series nav a').count(),4);
   const link=tab.locator('.ig-series [href="/tecvid-dersleri.html"]');
   await link.focus();await tab.keyboard.press('Enter');
   await tab.locator('#mahrec h2').waitFor({state:'visible',timeout:6000});
   assert.equal(await tab.locator('#mahrec p[lang="ar"][dir="rtl"]').count(),2);
   const answer=tab.locator('#izhar .ig-option').nth(1);
   await tab.locator('.ig-chapter-nav a[href="#izhar"]').click();
   await ctx.setOffline(true);
   await answer.locator('summary').focus();await tab.keyboard.press('Enter');
   assert.match(await answer.locator('p').innerText(),/Doğru/);
   await tab.locator('#izhar .practice-question summary').click();
   assert(await tab.locator('#izhar .practice-question details p').isVisible());
   const sheet=tab.locator('#hocayla-uygulama .ig-field');
   await sheet.locator('summary').click();
   const box=sheet.getByRole('checkbox').first();
   await box.focus();await tab.keyboard.press('Space');assert(await box.isChecked());
   await tab.keyboard.press('Space');assert(!await box.isChecked());
   await fit();await ctx.setOffline(false);
   await tab.locator('#hocayla-uygulama .next').click();
   await tab.locator('.ig-map summary').click();
   assert.equal(await tab.locator('.ig-map li a:visible').count(),8);
   assert.equal(await tab.locator('#tirmizi .ig-option').count(),3);
   await fit();
   await tab.locator('#hadis-serhleri .next').click();
   await tab.locator('#merfu-mevkuf-maktu .ig-option summary').last().click();
   assert.match(await tab.locator('#merfu-mevkuf-maktu .ig-option[open] p').innerText(),/Doğru/);
   await tab.locator('#rivayet-farklari .next').click();
   assert.equal(await tab.locator('#salavat [lang=ar]').count(),1);
   await fit();assert.deepEqual(offsite,[]);
   return {width,scriptless:true,offlineAnswer:true,offlineCheckbox:true,comparisons:8,automaticExternalRequests:offsite.length};
  }finally{await ctx.close()}
 });
 await check(engine+' distinguish hadith collections, grading and Arabic digits in full-text mode',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();await go(tab,'/bilgi-bankasi.html');
   const samples=tab.locator('[data-find]');
   await samples.first().click();
   const links=tab.locator('#matches h2 a');
   assert.equal(await links.count(),8);
   const ids=await links.evaluateAll(rows=>rows.map(r=>r.getAttribute('href')));
   assert.equal(new Set(ids.map(u=>new URL(u).pathname.split(':')[0])).size,7);
   assert.equal(await tab.locator('#matches .ig-grade').count(),5);
   await samples.last().click();
   const notes=tab.locator('#matches .ig-grade p');
   assert.deepEqual(await notes.allTextContents(),['Tirmizî · Hasen sahih','Dârüsselâm · Sahih']);
   await tab.locator('#wide').check();
   await tab.waitForFunction(()=>!document.querySelector('#wide').disabled);
   assert(await tab.locator('#wide').isChecked());
   const calls=[];tab.on('request',r=>calls.push(r.url()));
   const cases=[
    ['Ebû Dâvûd 61','abudawud:61'],['Tirmizî ١٦٤٧','tirmidhi:1647'],['النسائي ٧٥','nasai:75'],
    ['İbn Mâce 224','ibnmajah:224'],['Muvatta 1/1','malik/1/1'],['Ahmed b. Hanbel 168','ahmad:168'],
    ['Müslim 1907b','muslim:1907b'],['البخاري ٥٤','bukhari:54']
   ];
   for(const [term,key] of cases){
    await tab.locator('#lookup').fill(term);
    assert.deepEqual(await links.evaluateAll(a=>a.map(n=>n.href)),['https://sunnah.com/'+key],term);
   }
   await tab.locator('#lookup').fill('Tirmizî 164');
   assert.equal(await links.count(),0);
   await tab.locator('#reset').click();
   assert.equal(await tab.locator('#view').inputValue(),'lessons');
   assert(!new URL(tab.url()).search&&!new URL(tab.url()).hash);
   assert.deepEqual(calls,[]);
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   return {width,references:cases.length,gradeRows:2,networkDuringTyping:calls.length};
  }finally{await ctx.close()}
 });
 await check(engine+' find each workshop from the academy and check all practice options',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();
   await go(tab,'/akademi');
   const urls=await tab.locator('.ig-series nav a').evaluateAll(a=>a.map(n=>n.getAttribute('href')));
   assert.equal(urls.length,4);
   await tab.locator('#only-lessons').check();
   await tab.locator('#search').fill('tahric');
   assert(await tab.locator('#a9 .sublesson[href$="#tahric"]').isVisible());
   await tab.locator('#ig-clear-search').click();
   let total=0,choices=0,steps=0;
   for(const url of urls){
    await go(tab,url);
    const ids=await tab.locator('article').evaluateAll(items=>items.map(x=>x.id));
    assert.deepEqual(await tab.locator('.ig-chapter-nav a').evaluateAll(a=>a.map(x=>x.hash.slice(1))),ids);
    await tab.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));
    const boxes=tab.locator('.ig-field label input[type=checkbox]:visible');
    assert.equal(await tab.locator('.ig-field legend').count(),1);
    steps+=await boxes.count();
    total+=ids.length;choices+=await tab.locator('.ig-option p:visible').count();
    assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),url);
   }
   assert.equal(total,35);assert.equal(choices,11);assert.equal(steps,14);
   return {width,total,choices,steps};
  }finally{await ctx.close()}
 });
 if(engine==='chromium-desktop'){
  for(const section of ['tecvid-dersleri','hadis-kulliyati-dersleri','hadis-usulu-dersleri','sunnet-dersleri','bilgi-bankasi']){
   await check('axe WCAG A/AA '+section,async()=>{
    const ctx=await browser.newContext(contextOptions);
    try{
     const tab=await ctx.newPage();await go(tab,'/'+section+'.html');
     if(section==='bilgi-bankasi')await tab.locator('[data-find]').last().click();
     await tab.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));
     await tab.evaluate(axe.source);
     const failures=await tab.evaluate(async()=>{
      const r=await window.axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});
      return r.violations.map(v=>[v.id,v.nodes.slice(0,2).map(n=>[n.target,n.failureSummary])]);
     });
     assert.deepEqual(failures,[]);return {section,violations:0};
    }finally{await ctx.close()}
   });
  }
 }
 await check(engine+' move from home through Arabic grammar to academy by keyboard',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage();
   await go(tab,'/');
   const path=tab.locator('.ig-path:not(.ig-worship):not(.ig-history)');
   assert.equal(await path.locator('nav a').count(),3);
   await path.locator('nav a').first().focus();await tab.keyboard.press('Enter');
   const jump=tab.locator('.ig-chapter-nav a[href="#cumle-gorevi"]');
   await jump.waitFor({state:'visible',timeout:8000});
   await jump.focus();
   await tab.keyboard.press('Enter');
   const item=tab.locator('#cumle-gorevi');
   await expectFragment(tab,'#cumle-gorevi');
   const choice=item.locator('.ig-option').first();
   await choice.locator('summary').focus();await tab.keyboard.press('Enter');
   assert.match(await choice.locator('p').innerText(),/Doğru/);
   await tab.locator('header a[href="/akademi#a11"]').click();
   await tab.locator('#a11 .sublesson').first().waitFor({state:'visible',timeout:8000});
   assert.equal(await tab.locator('#a11 .sublesson').count(),8);
   const requests=[];tab.on('request',req=>requests.push(req.url()));
   await tab.locator('#only-lessons').check();
   await tab.locator('#search').fill('قِيَاس');
   const lesson=tab.locator('#a12 .sublesson[href$="#kiyas"]');
   assert(await lesson.isVisible());
   assert.deepEqual(requests,[]);
   assert.equal(new URL(tab.url()).search,'');
   await lesson.click();
   await tab.locator('#kiyas .ig-case').waitFor({state:'visible',timeout:8000});
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   return {width,grammar:true,backToAcademy:true,diacritics:true};
  }finally{await ctx.close()}
 });
 await check(engine+' look up study terms locally and keep verse and commentary separate',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();
   await go(tab,'/bilgi-bankasi.html');
   await tab.locator('#lookup').waitFor({state:'visible',timeout:8000});
   const calls=[];tab.on('request',r=>calls.push(r.url()));
   const input=tab.locator('#lookup');
   const cases=[['حَصْر','vurgu'],['نحو','cumle-gorevi'],['زَاهِرُ',''],['مقاصد','makasid'],['istidlal','delilleri-karsilastir'],['فَتْوَى','fetva'],['جعفرية','caferi']];
   for(const [term,slug] of cases){
    await input.fill(term);
    if(slug)assert(await tab.locator('#matches h2 a[href$="#'+slug+'"]').isVisible(),term);
    else assert.equal(await tab.locator('#matches h2 a[href$="#hanefi"]').count(),0);
   }
   await tab.locator('#view').selectOption('sources');
   await input.fill('١٧:٢٣');
   const matches=tab.locator('#matches h2 a');
   assert.deepEqual(await matches.evaluateAll(a=>a.map(n=>n.getAttribute('href'))),['https://quran.com/17:23?translations=77']);
   await input.fill('');await tab.locator('#kind').selectOption({label:'Tefsir'});
   const published=JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8')).sources.filter(x=>x.kind==='Tefsir');
   while(await tab.locator('#more').isVisible())await tab.locator('#more').click();
   const urls=await matches.evaluateAll(a=>a.map(n=>n.href));
   assert.deepEqual(urls,published.map(t=>t.url));
   for(const key of ['1:5','2:183','17:23'])assert(urls.includes('https://quran.com/'+key+'/tafsirs/16'));
   assert(urls.length>=43&&urls.every(u=>/\/tafsirs\/(16|91)$/.test(u)));
   assert.deepEqual(calls,[]);
   assert(!new URL(tab.url()).search&&!new URL(tab.url()).hash);
   await tab.locator('#reset').click();
   assert.equal(await tab.locator('#terimler details a').count(),26);
   const group=tab.locator('#terimler details').last();
   await group.locator('summary').click();
   await group.locator('a[href$="#caferi"]').click();
   await tab.locator('#caferi .ig-case').waitFor({state:'visible',timeout:8000});
   await expectFragment(tab,'#caferi');
   return {width,glossary:26,requestCountWhileTyping:0,commentary:3};
  }finally{await ctx.close()}
 });
 await check(engine+' practise 28 worship lessons without scripts or offsite requests',async()=>{
  const ctx=await browser.newContext({...contextOptions,javaScriptEnabled:false,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage(),offsite=[];
   tab.on('request',r=>{if(new URL(r.url()).origin!==new URL(base).origin)offsite.push(r.url())});
   let total=0,choices=0;
   for(const [name,count] of [['oruc',9],['zekat',9],['hac',10]]){
    await go(tab,'/'+name+'-dersleri.html');
    const articles=tab.locator('article');
    const ids=await articles.evaluateAll(nodes=>nodes.map(n=>n.id));
    assert.equal(ids.length,count);
    assert.deepEqual(await tab.locator('.ig-chapter-nav a').evaluateAll(nodes=>nodes.map(n=>n.hash.slice(1))),ids);
    for(const part of ['.ig-case p','.try p','.practice-question summary'])assert.equal(await articles.locator(part).count(),count);
    assert(await articles.evaluateAll(nodes=>nodes.every(n=>n.querySelectorAll('.src a[rel~="noreferrer"]').length>=2)));
    await ctx.setOffline(true);
    await tab.locator('.practice-question summary').first().focus();
    await tab.keyboard.press('Enter');
    assert(await tab.locator('.practice-question details p').first().isVisible());
    await tab.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));
    assert.equal(await articles.locator('.practice-question p:visible').count(),count);
    assert.equal(await articles.locator('.ig-option p:visible').count(),4);
    assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),name);
    total+=count;choices+=4;await ctx.setOffline(false);
   }
   assert.equal(total,28);assert.deepEqual(offsite,[]);
   return {width,total,choices,withoutScripts:true,offlineAfterLoad:true,offsite:offsite.length};
  }finally{await ctx.close()}
 });
 await check(engine+' follow worship links and verify the Diyanet passage',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();
   await go(tab,'/');
   const nav=tab.locator('.ig-worship nav a');
   assert.equal(await nav.count(),3);
   await nav.last().focus();await tab.keyboard.press('Enter');
   const jump=tab.locator('.ig-chapter-nav a[href="#say"]');
   await jump.focus();await tab.keyboard.press('Enter');
   await expectFragment(tab,'#say');
   const answer=tab.locator('#say .ig-option').last();
   await answer.locator('summary').focus();await tab.keyboard.press('Enter');
   assert.match(await answer.locator('p').innerText(),/Doğru/);
   await go(tab,'/iman-islam.html');
   const url=new URL(await tab.locator('#peygamberlere-iman a[href^="https://kuran.diyanet.gov.tr/"]').getAttribute('href'));
   assert.deepEqual(Object.fromEntries(url.searchParams),{ayet:'78',mode:'tefsir',sure:'40'});
   return {width,keyboard:true,passage:'40:78'};
  }finally{await ctx.close()}
 });
 await check(engine+' history chapters with scripts disabled, sources and offline answers',async()=>{
  const ctx=await browser.newContext({...contextOptions,javaScriptEnabled:false,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage(),outside=[];
   tab.on('request',r=>{if(new URL(r.url()).origin!==new URL(base).origin)outside.push(r.url())});
   let total=0,options=0;
   for(const [stem,size] of [['peygamberler',9],['siyer',11]]){
    await go(tab,'/'+stem+'-dersleri.html');
    const ids=await tab.locator('article').evaluateAll(a=>a.map(t=>t.id));
    assert.equal(ids.length,size);
    assert.deepEqual(await tab.locator('.ig-chapter-nav a').evaluateAll(a=>a.map(t=>t.hash.slice(1))),ids);
    for(const sel of ['.ig-case p','.try p','.ig-trace>p','.practice-question summary',
                       '.ig-trace a[href$="/tafsirs/16"]','.ig-trace a[href$="/tafsirs/91"]'])
      assert.equal(await tab.locator('article '+sel).count(),size,sel);
    assert(await tab.locator('article .ig-cited a').evaluateAll(nodes=>nodes.every(t=>t.rel.includes('noreferrer'))));
    await ctx.setOffline(true);
    const first=tab.locator('article .practice-question summary').first();
    await first.focus();await tab.keyboard.press('Enter');
    assert(await tab.locator('.practice-question p').first().isVisible());
    await tab.evaluate(()=>document.querySelectorAll('details').forEach(x=>x.open=true));
    assert.equal(await tab.locator('.practice-question p:visible').count(),size);
    options+=await tab.locator('.ig-option p:visible').count();total+=size;
    assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),stem);
    await ctx.setOffline(false);
   }
   assert.equal(options,16);assert.deepEqual(outside,[]);
   return {width,total,options,outside:outside.length,scriptless:true,offlineAnswers:true};
  }finally{await ctx.close()}
 });
 await check(engine+' filter history topics and follow direct chapter links by keyboard',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();await go(tab,'/');
   const jump=tab.locator('.ig-history a[href="/peygamberler-dersleri.html"]');
   await jump.focus();await tab.keyboard.press('Enter');
   await tab.locator('.ig-chapter-nav a[href="#kissa-kaynagi"]').focus();await tab.keyboard.press('Enter');
   await expectFragment(tab,'#kissa-kaynagi');
   await tab.locator('#kissa-kaynagi .next').click();
   await tab.locator('#ilk-vahiy h2').waitFor({state:'visible'});
   await tab.locator('header a[href="/akademi#a22"]').click();
   await tab.locator('#a22 .sublesson').first().waitFor({state:'visible'});
   await tab.locator('#only-lessons').check();
   const requests=[];tab.on('request',r=>requests.push(r.url()));
   await tab.locator('#search').fill('Hudeybiye');
   const match=tab.locator('#a22 a[href$="#hudeybiye"]');
   assert(await match.isVisible());assert.deepEqual(requests,[]);
   await match.focus();await tab.keyboard.press('Enter');
   await tab.locator('#hudeybiye .ig-trace').waitFor({state:'visible'});
   await expectFragment(tab,'#hudeybiye');
   return {width,keyboard:true,filterRequests:0};
  }finally{await ctx.close()}
 });
 await check(engine+' exact ayah and tafsir filters and combined Bukhari reports',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();await go(tab,'/bilgi-bankasi.html');
   const input=tab.locator('#lookup'),kind=tab.locator('#kind');
   await input.waitFor({state:'visible'});
   await tab.locator('#view').selectOption('sources');
   const urls=()=>tab.locator('#matches h2 a').evaluateAll(a=>a.map(n=>n.href));
   const req=[];tab.on('request',r=>req.push(r.url()));
   await ctx.setOffline(true);
   await input.fill('١٨:٢٢');assert.deepEqual(await urls(),['https://quran.com/18:22?translations=77']);
   await kind.selectOption({label:'Tefsir'});
   const expected=['https://quran.com/18:22/tafsirs/16','https://quran.com/18:22/tafsirs/91'];
   assert.deepEqual(await urls(),expected);
   await input.fill('Kehf 22');assert.deepEqual(await urls(),expected);
   await input.fill('18:2');assert.deepEqual(await urls(),[]);
   for(const [term,muyassar,saadi] of [['23:100','23:100','23:99'],['84:8','84:7','84:8'],['72:27','72:26','72:27']]){
    await input.fill(term);
    assert.deepEqual((await urls()).sort(),['https://quran.com/'+muyassar+'/tafsirs/16','https://quran.com/'+saadi+'/tafsirs/91'].sort());
   }
   await kind.selectOption({label:'Hadis'});
   for(const [term,number] of [['Buhârî 2732',2731],['البخاري ٤٤٥٣',4452],['Bukhari 4454',4452],['Buhârî 3568',3567],['البخاري ٥٦٤٢',5641]]){
    await input.fill(term);assert.deepEqual(await urls(),['https://sunnah.com/bukhari:'+number],term);
   }
   for(const term of ['Müslim 686','Müslim 686a','مسلم ٦٨٦','hadith:muslim:686a']){
    await input.fill(term);assert.deepEqual(await urls(),['https://sunnah.com/muslim:686a'],term);
   }
   for(const term of ['Müslim 963a','Müslim 963b','مسلم ٩٦٣b','hadith:muslim:963b']){
    await input.fill(term);assert.deepEqual(await urls(),['https://sunnah.com/muslim:963a'],term);
   }
   for(const term of ['Müslim 4454','Müslim 686b','Buhârî 686','Müslim 963c','Buhârî 963b','Müslim 3568']){
    await input.fill(term);assert.deepEqual(await urls(),[],term);
   }
   assert.deepEqual(req,[]);assert(!new URL(tab.url()).search);
   return {width,aliases:7,editions:2,networkDuringTyping:req.length};
  }finally{await ctx.close()}
 });
 await check(engine+' use all three private practice activities offline with keyboard',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage(),req=[];
   tab.on('request',r=>{if(new URL(r.url()).origin!==new URL(base).origin)req.push(r.url())});
   await go(tab,'/uygulama.html');
   const use=async id=>{await tab.locator('#'+id).focus();await tab.keyboard.press('Enter')};
   await tab.locator('#tools-nav').waitFor({state:'visible'});
   await ctx.setOffline(true);
   for(const n of [0,12,18]){
    await use('city'+n);assert.equal((await tab.locator('#clockAnswer').innerText()).startsWith('Doğru'),n===18);
   }
   for(const [i,n] of [1,2,1,0].entries()){
    await tab.locator('#exampleSet').selectOption({index:i});
    assert((await tab.locator('#assetAnswer').innerText()).endsWith('Fark '+n+' birim.'));
   }
   for(let i=1;i<=7;i++){
    await use('walkNext');
    assert((await tab.locator('#walkAnswer').innerText()).startsWith(i+' / 7 · '+(i%2?'Merve':'Safâ')));
    assert.equal(await tab.locator('.tally .reached').count(),i);
   }
   assert(await tab.locator('#walkNext').isDisabled());
   assert.equal(await tab.evaluate(()=>document.activeElement.id),'walkUndo');
   await use('walkUndo');assert.equal(await tab.locator('.tally .reached').count(),6);
   await use('walkReset');assert.equal(await tab.evaluate(()=>document.activeElement.id),'walkNext');
   assert.equal(await tab.locator('.tally .reached').count(),0);
   assert(await tab.evaluate(()=>!localStorage.length&&!sessionStorage.length&&document.documentElement.scrollWidth<=innerWidth+1));
   assert.deepEqual(req,[]);
   return {width,activities:3,crossings:7,persistence:false,externalRequests:req.length};
  }finally{await ctx.close()}
 });
 if(engine==='chromium-desktop'){
  await check('axe WCAG A/AA worship activities',async()=>{
   const ctx=await browser.newContext(contextOptions);
   try{
    const tab=await ctx.newPage();await go(tab,'/uygulama.html');
    await tab.locator('#walkNext').waitFor({state:'visible'});await tab.evaluate(axe.source);
    const v=await tab.evaluate(async()=>(await window.axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})).violations.map(x=>[x.id,x.nodes[0].target]));
    assert.deepEqual(v,[]);return {violations:v.length};
   }finally{await ctx.close()}
  });
 }
 await check(engine+' read companions and scholars without scripts, with private offline answers',async()=>{
  const ctx=await browser.newContext({...contextOptions,javaScriptEnabled:false,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage(),outside=[];
   tab.on('request',r=>{if(new URL(r.url()).origin!==new URL(base).origin)outside.push(r.url())});
   let articles=0,choices=0;
   for(const [stem,count] of [['sahabe',8],['alimler',9]]){
    await go(tab,'/'+stem+'-dersleri.html');
    const rows=tab.locator('article');
    assert.equal(await rows.count(),count);
    assert.deepEqual(await tab.locator('.ig-chapter-nav a').evaluateAll(ns=>ns.map(n=>n.hash.slice(1))),await rows.evaluateAll(ns=>ns.map(n=>n.id)));
    assert(await rows.evaluateAll(ns=>ns.every(n=>n.querySelector('.ig-case p')&&n.querySelector('.try p')&&n.querySelectorAll('.ig-trace a[rel~=noreferrer]').length>=2)));
    await ctx.setOffline(true);
    await tab.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));
    assert.equal(await tab.locator('.practice-question p:visible').count(),count);
    choices+=await tab.locator('.ig-option p:visible').count();
    assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    await ctx.setOffline(false);articles+=count;
   }
   assert.equal(choices,16);
   await go(tab,'/kaynak-sinavi.html');
   await ctx.setOffline(true);
   const answers=tab.locator('.quiz-print summary');assert.equal(await answers.count(),16);
   await answers.last().focus();await tab.keyboard.press('Enter');
   assert(await tab.locator('.quiz-print details p').last().isVisible());
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   assert.deepEqual(outside,[]);
   return {width,articles,choices,scriptlessQuiz:16,offsite:0};
  }finally{await ctx.close()}
 });
 await check(engine+' source quiz keyboard, first answer, privacy, restart and cross-links',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage(),traffic=[];
   const links=new Set(JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8')).lessons.map(l=>l.url));
   await go(tab,'/');const a=tab.locator('.ig-history a[href="/kaynak-sinavi.html"]');
   await a.focus();await tab.keyboard.press('Enter');
   await tab.locator('#source-test').waitFor({state:'visible',timeout:8000});
   await ctx.setOffline(true);
   tab.on('request',r=>traffic.push(r.url()));
   const seen=new Set(),press=async n=>{await n.focus();await tab.keyboard.press('Enter')};
   const options=tab.locator('#source-options button');
   const score=tab.locator('#source-score');
   let hits=0;
   for(let i=1;i<=16;i++){
    const href=await tab.locator('#source-read').getAttribute('href');
    assert(links.has(href)&&!seen.has(href),href);seen.add(href);
    assert.equal(await tab.locator('#source-index').textContent(),i+' / 16');
    assert.equal(await options.count(),2);
    const result=tab.locator('#source-result');
    await press(options.first());
    const first=(await result.textContent()).startsWith('Doğru.');
    if(first)hits++;
    await press(options.last());
    assert.notEqual((await result.textContent()).startsWith('Doğru.'),first);
    assert.equal(await score.textContent(),i+' soru yanıtlandı · İlk seçimde '+hits+' doğru');
    assert.equal(await tab.locator('#source-meter').evaluate(m=>m.value),i);
    assert.equal(await tab.locator('[aria-pressed=true]').count(),1);
    assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    await press(tab.locator('#source-next'));
    assert.equal(await result.textContent(),'');
    assert.equal(await tab.evaluate(()=>document.activeElement.id),'source-question');
   }
   assert.equal(await score.textContent(),'0 soru yanıtlandı · İlk seçimde 0 doğru');
   assert.deepEqual(traffic,[]);
   assert(await tab.evaluate(()=>!localStorage.length&&!sessionStorage.length&&!location.search));
   return {width,questions:seen.size,choices:32,traffic:0,restart:true};
  }finally{await ctx.close()}
 });
 await check(engine+' match authors, works and the journal record without transmitting searches',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();await go(tab,'/akademi');
   await tab.locator('#only-lessons').check();
   const calls=[],watch=r=>calls.push(r.url());tab.on('request',watch);
   for(const [term,slug] of [['Siffin','cemel-siffin'],['Alhazen','ibnul-heysem'],['Kuşeyrî','kuseyri'],['Maturidi','maturidi']]){
    await tab.locator('#search').fill(term);
    assert(await tab.locator('.sublesson[href$="#'+slug+'"]').isVisible(),term);
   }
   tab.off('request',watch);await go(tab,'/bilgi-bankasi.html');
   await tab.locator('#lookup').waitFor({state:'visible',timeout:8000});
   tab.on('request',watch);
   await tab.locator('#view').selectOption('sources');
   await tab.locator('#kind').selectOption({label:'Makale'});
   await tab.locator('#lookup').fill('Güler');
   assert.deepEqual(await tab.locator('#matches h2 a').evaluateAll(ns=>ns.map(n=>n.href)),['https://dergipark.org.tr/tr/pub/karataysad/article/807069']);
   assert.deepEqual(calls,[]);
   return {width,searches:5,networkDuringTyping:0};
  }finally{await ctx.close()}
 });
 await check(engine+' read history and family without scripts, with private offline answers',async()=>{
  const ctx=await browser.newContext({...contextOptions,javaScriptEnabled:false,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage(),outside=[];
   tab.on('request',r=>{if(new URL(r.url()).origin!==new URL(base).origin)outside.push(r.url())});
   let articles=0,choices=0;
   for(const [stem,count] of [['tarih',10],['aile',10]]){
    await go(tab,'/'+stem+'-dersleri.html');
    const rows=tab.locator('article');
    assert.equal(await rows.count(),count);
    assert.deepEqual(await tab.locator('.ig-chapter-nav a').evaluateAll(ns=>ns.map(n=>n.hash.slice(1))),await rows.evaluateAll(ns=>ns.map(n=>n.id)));
    assert(await rows.evaluateAll(ns=>ns.every(n=>n.querySelector('.ig-case p')&&n.querySelector('.try p')&&n.querySelectorAll('.ig-trace a[rel~=noreferrer]').length>=2)));
    await ctx.setOffline(true);
    await tab.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));
    assert.equal(await tab.locator('.practice-question p:visible').count(),count);
    choices+=await tab.locator('.ig-option p:visible').count();
    assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    await ctx.setOffline(false);articles+=count;
   }
   assert.equal(choices,20);
   await go(tab,'/tarih-seridi.html');
   await ctx.setOffline(true);
   const answers=tab.locator('.ig-moment summary');
   assert.equal(await answers.count(),15);
   assert.equal(await tab.locator('#ig-controls:visible').count(),0);
   assert.equal(await tab.locator('.ig-moment a[rel~=noreferrer]').count(),15);
   await answers.last().focus();await tab.keyboard.press('Enter');
   assert(await tab.locator('.ig-moment details p').last().isVisible());
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   assert.deepEqual(outside,[]);
   return {width,articles,choices,moments:15,offsite:0};
  }finally{await ctx.close()}
 });
 await check(engine+' timeline comparison and filters',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage(),traffic=[];
   const press=async n=>{await n.focus();await tab.keyboard.press('Enter')};
   await go(tab,'/');await press(tab.locator('.ig-history a[href="/tarih-seridi.html"]'));
   await tab.locator('#ig-controls').waitFor({state:'visible',timeout:8000});
   await ctx.setOffline(true);tab.on('request',r=>traffic.push(r.url()));
   const links=new Set(JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8')).lessons.map(l=>l.url));
   const refs=await tab.locator('.ig-moment .ig-lesson-ref').evaluateAll(ns=>ns.map(a=>a.getAttribute('href')));
   assert.equal(refs.length,15);assert.equal(new Set(refs).size,10);assert(refs.every(r=>links.has(r)));
   const gap=tab.locator('#ig-gap');
   assert.match(await gap.textContent(),/^140 yıl/);
   for(const [a,b,expected] of [['750','762','12 yıl'],['762','750','12 yıl'],['762','762','Aynı olay'],['1067','1071','4 yıl'],['1323','1377','54 yıl']]){
    await tab.locator('#ig-first').selectOption(a);await tab.locator('#ig-second').selectOption(b);
    assert((await gap.textContent()).startsWith(expected));
   }
   for(const [filter,n] of [['İlim',2],['Şehir',3],['Toplum',2],['Yönetim',8],['Tümü',15]]){
    const b=tab.locator('#ig-filters button[data-filter="'+filter+'"]');await press(b);
    assert.equal(await b.getAttribute('aria-pressed'),'true');
    assert.equal(await tab.locator('.ig-moment:visible').count(),n);
    assert.equal(await tab.locator('#ig-hits').textContent(),n+' olay gösteriliyor.');
    const geometry=await tab.evaluate(()=>({
     viewport:innerWidth,scroll:document.documentElement.scrollWidth,
     outside:[...document.querySelectorAll('#zaman *:not(option)')].filter(n=>n.getBoundingClientRect().right>innerWidth+1).slice(0,5).map(n=>[n.id||n.className||n.tagName,n.getBoundingClientRect().right])
    }));
    assert(geometry.scroll<=geometry.viewport+1,JSON.stringify({filter,...geometry}));
    assert.deepEqual(geometry.outside,[]);
   }
   assert.deepEqual(traffic,[]);
   assert(await tab.evaluate(()=>!localStorage.length&&!sessionStorage.length&&!location.search));
   return {width,events:15,lessons:10,filters:5,comparisons:5,traffic:0};
  }finally{await ctx.close()}
 });
 await check(engine+' family support links and private lookup',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage(),outside=[],requests=[];
   tab.on('request',r=>{if(new URL(r.url()).origin!==new URL(base).origin)outside.push(r.url())});
   const watch=r=>requests.push(r.url());
   await go(tab,'/akademi');await tab.locator('#only-lessons').check();
   tab.on('request',watch);await tab.locator('#search').fill('şiddet yardım');
   const a=tab.locator('#a26 .sublesson[href$="#guvenlik"]');
   assert(await a.isVisible());tab.off('request',watch);
   await a.focus();await tab.keyboard.press('Enter');
   await tab.locator('#guvenlik').waitFor({state:'visible',timeout:8000});
   const lesson=tab.locator('#guvenlik');
   assert.match(await lesson.textContent(),/resmî acil yardım hizmetini/);
   assert.doesNotMatch(await lesson.textContent(),/\b(?:112|911|183)\b|ŞÖNİM|IACVAWC/);
   assert(await lesson.locator('a[href*="who.int"]').count());
   await lesson.locator('.practice-question summary').focus();await tab.keyboard.press('Enter');
   assert(await lesson.locator('.practice-question p').isVisible());
   await go(tab,'/bilgi-bankasi.html');await tab.locator('#lookup').waitFor({state:'visible',timeout:8000});
   tab.on('request',watch);
   await tab.locator('#view').selectOption('sources');
   await tab.locator('#kind').selectOption({label:'Resmî rehber'});
   const guides=await tab.locator('#matches h2 a').evaluateAll(ns=>ns.map(n=>n.href));
   assert.equal(new Set(guides).size,3);assert(guides.every(u=>u.startsWith('https://')));
   assert.deepEqual(requests,[]);assert.deepEqual(outside,[]);
   return {width,guides:3,offsite:0,networkDuringTyping:0};
  }finally{await ctx.close()}
 });
 await check(engine+' youth and psychology lessons without scripts and offline',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:'dark',javaScriptEnabled:false});
  try{
   const tab=await ctx.newPage(),outside=[];
   tab.on('request',r=>{if(new URL(r.url()).origin!==new URL(base).origin)outside.push(r.url())});
   let total=0,choices=0;
   for(const [file,n,choiceCount] of [['genclik',9,10],['psikoloji',9,8]]){
    await go(tab,'/'+file+'-dersleri.html');
    assert.equal(await tab.locator('article:not(.scope-withheld)').count(),n);
    assert.deepEqual(await tab.locator('.ig-chapter-nav a').evaluateAll(ns=>ns.map(a=>a.hash.slice(1))),await tab.locator('article:not(.scope-withheld)').evaluateAll(ns=>ns.map(x=>x.id)));
    await ctx.setOffline(true);
    await tab.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));
    for(const part of ['.ig-case p','.try p','.practice-question p:visible'])assert.equal(await tab.locator('article:not(.scope-withheld) '+part).count(),n);
    assert(await tab.locator('article:not(.scope-withheld)').evaluateAll(ns=>ns.every(x=>x.querySelectorAll('.ig-trace a[rel~=noreferrer]').length>=2)));
    assert.equal(await tab.locator('form,input,textarea,iframe').count(),0);
    assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),file);
    const actualChoices=await tab.locator('.ig-option p:visible').count();
    assert.equal(actualChoices,choiceCount,file);
    choices+=actualChoices;
    total+=n;await ctx.setOffline(false);
   }
   assert.equal(total,18);assert.equal(choices,18);await go(tab,'/kisa.html');assert.equal(await tab.locator('.mini-card:visible').count(),168);
   await go(tab,'/kuran-delil.html');assert.equal(await tab.locator('[data-seq]:visible').count(),29);
   assert.deepEqual(outside,[]);
   return {width,total,choices,offsite:0,scriptless:true};
  }finally{await ctx.close()}
 });
 await check(engine+' opening letters evidence index all filters with keyboard',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage(),traffic=[];
   const press=async n=>{await n.focus();await tab.keyboard.press('Enter')};
   await go(tab,'/');await press(tab.locator('.ig-study a[href="/kuran-delil.html"]'));
   await tab.locator('#letter-tools').waitFor({state:'visible',timeout:8000});
   await ctx.setOffline(true);tab.on('request',r=>traffic.push(r.url()));
   const groups=tab.locator('[data-seq]'),letters=tab.locator('[data-ltr]');
   assert.equal(await groups.count(),29);
   assert.equal(await letters.count(),14);
   const ranges=await groups.evaluateAll(ns=>ns.map(n=>[n.dataset.seq,n.querySelector('span').textContent]));
   assert.equal(new Set(ranges.map(r=>r[0])).size,14);
   assert.deepEqual(ranges.filter(r=>r[1].startsWith('42/')),[['حم عسق','42/1–2']]);
   const counts={'ا':13,'ح':7,'م':17,'ق':2,'ن':1};
   for(let i=0;i<14;i++){
    const b=letters.nth(i),letter=await b.getAttribute('data-ltr');await press(b);
    const wanted=ranges.filter(([seq])=>seq.includes(letter)).map(r=>r[1]);
    if(letter in counts)assert.equal(wanted.length,counts[letter],letter);
    assert.deepEqual(await tab.locator('[data-seq]:visible span').allTextContents(),wanted);
    assert.equal(await tab.locator('#letter-grid [aria-pressed=true]').count(),1);
   }
   await press(tab.locator('#letter-all'));
   assert.equal(await tab.locator('[data-seq]:visible').count(),29);
   await press(tab.locator('#delil summary').first());
   assert(await tab.locator('#delil details p').first().isVisible());
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   assert.deepEqual(traffic,[]);
   return {width,surahs:29,letters:14,requests:0};
  }finally{await ctx.close()}
 });
 await check(engine+' education references, privacy and safe help lookup',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage(),traffic=[],watch=r=>traffic.push(r.url());
   await go(tab,'/akademi');await tab.locator('#only-lessons').check();
   tab.on('request',watch);
   for(const [term,slug] of [['istismar','korunma'],['OKB','vesvese-okb'],['mahremiyet','ergenlik']]){
    await tab.locator('#search').fill(term);assert(await tab.locator('.sublesson[href$="#'+slug+'"]').isVisible(),term);
   }
   tab.off('request',watch);await go(tab,'/bilgi-bankasi.html');
   await tab.locator('#lookup').waitFor({state:'visible',timeout:8000});
   tab.on('request',watch);
   await tab.locator('#view').selectOption('sources');
   await tab.locator('#kind').selectOption({label:'Eğitim ve sağlık'});
   while(await tab.locator('#more').isVisible())await tab.locator('#more').click();
   const sourceList=JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8')).sources.filter(x=>x.kind==='Eğitim ve sağlık');
   assert.equal(sourceList.length,43);
   const oldSources=JSON.parse('["education:play", "education:focus", "education:puberty", "education:teen", "education:rights", "education:online", "education:pants", "education:listen", "education:memory", "education:care", "education:reframe", "education:adolescent", "education:ocd", "education:ocdguide", "education:anxiety", "education:stress", "education:depression", "education:teendep", "education:urgent", "education:resilience", "education:therapy"]');
   assert.deepEqual(sourceList.slice(0,21).map(x=>x.id),oldSources);
   assert.deepEqual(await tab.locator('#matches h2 a').evaluateAll(ns=>ns.map(n=>n.getAttribute('href'))),sourceList.map(x=>x.url));
   assert.deepEqual(traffic,[]);assert(!new URL(tab.url()).search);
   return {width,refs:sourceList.length,privateQueries:3,requests:0};
  }finally{await ctx.close()}
 });
 for(const [file,number,size] of [['saglik',29,6],['beslenme',30,8],['egitim',31,10],['ekonomi',32,12],['muamelat',33,11],['toplum',34,10],['davet',35,10],['doga',36,10],['evren',37,8],['bilim',38,10],['teknoloji',39,8],['felsefe',40,9],['omur',41,10],['cenaze',42,8],['ahiret',43,10],['guncel-fikih',44,10]]){
  await check(engine+' '+file+' casework, references and offline answers',async()=>{
   const ctx=await browser.newContext({...contextOptions,javaScriptEnabled:false,colorScheme:mobile?'dark':'light'});
   try{
    const tab=await ctx.newPage(),outside=[];
    tab.on('request',r=>{if(new URL(r.url()).origin!==new URL(base).origin)outside.push(r.url())});
    await go(tab,'/'+file+'-dersleri.html');
    await ctx.setOffline(true);
    const expected=JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8'));
    const ls=expected.lessons.filter(r=>r.id.startsWith('IG-'+number+'-T'));
    assert.equal(ls.length,size);
    const parts=tab.locator('article:not(.scope-withheld)');
    assert.equal(await parts.count(),size);
    assert.deepEqual(await tab.locator('.ig-chapter-nav a').evaluateAll(ns=>ns.map(n=>n.hash)),ls.map(l=>'#'+l.url.split('#')[1]));
    const details=await parts.evaluateAll(ns=>ns.map(a=>{
     for(const d of a.querySelectorAll('details'))d.open=true;
     return {title:a.querySelector('h2').textContent,examples:['.ig-case p','.try p','.practice-question p'].every(s=>a.querySelector(s)?.textContent.length>20),refs:[...a.querySelectorAll('.ig-trace a[rel~=noreferrer]')].map(r=>r.getAttribute('href'))};
    }));
    for(let i=0;i<size;i++){
     const x=details[i];assert.equal(x.title,ls[i].question);assert(x.examples);
     assert.deepEqual(new Set(x.refs),new Set(ls[i].refs.map(k=>expected.sources[k].url)));
    }
    assert.equal(await tab.locator('.ig-option p:visible').count(),size*2);
    assert.equal(await tab.locator('form,input,iframe,textarea,video').count(),0);
    assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    assert.deepEqual(outside,[]);
    return {width,lessons:size,choices:size*2,external:0,scriptless:true};
   }finally{await ctx.close()}
  });
 }
 await check(engine+' dietary passages, retained reading and 34 commentary links',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/kuran-delil.html#sofra');
   await tab.locator('#sf-tools').waitFor({state:'visible',timeout:8000});
   await ctx.setOffline(true);tab.on('request',r=>traffic.push(r.url()));
   const rows=tab.locator('#sofra [data-scope]');
   const wanted=['2:168','2:172','2:173','5:3','5:4','5:5','5:88','5:90','5:91','6:141','7:31','16:114','16:115','16:116','17:36','49:6','80:24'];
   const links=await rows.evaluateAll(ns=>ns.map(n=>[...n.querySelectorAll('a')].map(a=>a.getAttribute('href'))));
   assert.equal(links.length,17);
   for(const [i,list] of links.entries()){
    const [verse,first,second,lesson]=list;
    assert.equal(new URL(verse).host,'quran.com');
    assert.equal(new URL(verse).pathname.slice(1).replace('/',':'),wanted[i]);
    assert.equal(first,'https://quran.com/'+wanted[i]+'/tafsirs/16');
    assert.equal(second,'https://quran.com/'+wanted[i]+'/tafsirs/91');
    assert(lesson.startsWith('/beslenme-dersleri.html#'));
   }
   const first=rows.first();await first.locator('summary').press('Enter');
   for(const [k,n] of [['sinir',7],['olcu',2],['bilgi',3],['rizik',5],['all',17]]){
    await tab.locator('[data-sf="'+k+'"]').press('Enter');
    assert.equal(await tab.locator('#sofra [data-scope]:visible').count(),n);
    assert.equal(await tab.locator('[data-sf][aria-pressed=true]').count(),1);
    assert.equal(await tab.locator('[data-seq]:visible').count(),29);
   }
   assert(await first.evaluate(n=>n.open));
   await tab.evaluate(()=>document.querySelectorAll('#sofra details').forEach(d=>d.open=true));
   assert.equal(await tab.locator('#sofra .src a:visible').count(),51);
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   assert.deepEqual(traffic,[]);return {width,passages:17,tafsir:34,filters:5,requests:0};
  }finally{await ctx.close()}
 });
 await check(engine+' compact keyboard, section jump, large text and rotation',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/kisa.html');const sel=tab.locator('#mini-jump');
   await sel.waitFor({state:'visible',timeout:8000});
   await ctx.setOffline(true);tab.on('request',r=>traffic.push(r.url()));
   const expectCard=async n=>{assert.equal(await tab.locator('.mini-card:visible').count(),1);assert.equal(await tab.locator('.mini-card').nth(n).isVisible(),true);assert.equal(await tab.evaluate(()=>document.activeElement.tagName),'SUMMARY')};
   const starts=await sel.locator('option').evaluateAll(ns=>ns.map(n=>Number(n.value)));
   const targets=await tab.locator('#mini-stack .mini-card a').evaluateAll(ns=>ns.map(n=>n.getAttribute('href').split('#')[0]));
   const boundaries=targets.flatMap((path,i)=>path!==targets[i-1]?[i]:[]);
   assert.deepEqual(starts,boundaries);
   assert.equal(starts.length,18);
   for(const n of [...starts.slice(2),starts[1],starts[0]]){
    await sel.selectOption(String(n));await expectCard(n);
   }
   for(const [key,index] of [['End',167],['ArrowRight',0],['ArrowLeft',167],['Home',0]]){
    await tab.keyboard.press(key);await expectCard(index);
   }
   await sel.selectOption('18');
   await tab.keyboard.press('Enter');
   await tab.evaluate(()=>document.documentElement.style.fontSize='150%');
   for(const [w,h] of [[162,197],[197,162],[240,240],[320,240]]){
    await tab.setViewportSize({width:w,height:h});
    await tab.locator('#mini-circle').setChecked(w===h);
    assert(await tab.locator('.mini-card:visible p').isVisible());
    const fit=await tab.evaluate(()=>({viewport:innerWidth,scroll:document.documentElement.scrollWidth,control:document.querySelector('#mini-jump').getBoundingClientRect().height}));
    assert(fit.control>=44&&fit.scroll<=fit.viewport+1,JSON.stringify(fit));
   }
   assert.deepEqual(traffic,[]);return {width,keys:4,groups:starts.length,text:'150%',requests:0};
  }finally{await ctx.close()}
 });
 await check(engine+' certification document allowlist and private search',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/bilgi-bankasi.html');
   await tab.locator('#lookup').waitFor({state:'visible',timeout:8000});
   await tab.locator('#kind option').nth(1).waitFor({state:'attached',timeout:8000});
   await ctx.setOffline(true);tab.on('request',r=>traffic.push(r.url()));
   await tab.locator('#view').selectOption('sources');
   await tab.locator('#kind').selectOption({label:'Kurul ve belge'});
   const urls=async()=>tab.locator('#matches h2 a').evaluateAll(ns=>ns.map(n=>n.getAttribute('href')).sort());
   assert.deepEqual(await urls(),['https://iifa-aifi.org/en/33421.html','https://iifa-aifi.org/en/56077.html','https://halal.muis.gov.sg/verify','https://www.muis.gov.sg/halal/for-consumers/'].sort());
   await tab.locator('#lookup').fill('263');assert.deepEqual(await urls(),['https://iifa-aifi.org/en/56077.html']);
   assert(!new URL(tab.url()).search);assert.deepEqual(traffic,[]);return {width,documents:4,requests:0};
  }finally{await ctx.close()}
 });
 await check(engine+' academy health and food links, keyboard and help',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();
   await go(tab,'/');
   await tab.locator('.ig-study a[href="/saglik-dersleri.html"]').press('Enter');
   await tab.locator('#ilk-yardim').waitFor({state:'attached',timeout:8000});
   await tab.locator('.ig-tip a[href="#ilk-yardim"]').press('Enter');
   await expectFragment(tab,'#ilk-yardim');
   await go(tab,'/akademi');
   await tab.locator('#only-lessons').check();
   const queries=[];
   tab.on('request',r=>queries.push(r.url()));
   await tab.locator('#search').fill('alveol');assert.equal(await tab.locator('.sublesson[href$="#fizyoloji"]').isVisible(),false);
   for(const [term,slug] of [['AED','ilk-yardim'],['emülgatör','katkilar'],['MUIS','belge']]){
    await tab.locator('#search').fill(term);assert(await tab.locator('.sublesson[href$="#'+slug+'"]').isVisible(),term);
   }
   assert.deepEqual(queries,[]);assert(!new URL(tab.url()).search);
   return {width,queries:4,requests:0};
  }finally{await ctx.close()}
 });
 await check(engine+' paired Quran study and local scope filters',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/kuran-delil.html#emek');
   await tab.locator('#em-tools').waitFor({state:'visible',timeout:8000});
   tab.on('request',r=>traffic.push(r.url()));await ctx.setOffline(true);
   const catalog=JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8'));
   const refs=new Map(catalog.sources.map(r=>[r.id,r.url]));
   const lessons=new Set(catalog.lessons.map(r=>r.url));
   const verses=await tab.locator('#emek [data-verse]').evaluateAll(ns=>ns.map(n=>[n.dataset.verse,...Array.from(n.querySelectorAll('a[rel~=noreferrer]'),a=>a.getAttribute('href'))]));
   assert.equal(new Set(verses.map(row=>row[0])).size,16);
   for(const [v,...urls] of verses)assert.deepEqual(urls,['q:','tafsir:16:','tafsir:91:'].map(p=>refs.get(p+v)));
   const paths=await tab.locator('#emek .sf-go').evaluateAll(ns=>ns.map(n=>n.getAttribute('href')));
   assert.equal(paths.length,8);assert(paths.every(p=>lessons.has(p)));
   await tab.locator('[data-pair]').first().locator('summary').first().press('Enter');
   await tab.locator('.em-answer summary').first().press('Enter');
   for(const [s,n] of [['is',3],['mal',3],['bilgi',2],['all',8]]){
    await tab.locator('[data-em="'+s+'"]').press('Enter');
    assert.equal(await tab.locator('#emek [data-pair]:visible').count(),n);
    assert.equal(await tab.locator('#em-tools [aria-pressed=true]').count(),1);
    assert((await tab.locator('#em-hits').textContent()).startsWith(n+' soru'));
   }
   assert(await tab.locator('.em-answer p').first().isVisible());
   await tab.evaluate(()=>document.querySelectorAll('#emek details').forEach(d=>d.open=true));
   assert.equal(await tab.locator('#emek .src a:visible').count(),48);
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   assert.deepEqual(traffic,[]);return {width,pairs:8,verses:16,tafsirs:32,requests:0};
  }finally{await ctx.close()}
 });
 await check(engine+' study references and private economic research',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/bilgi-bankasi.html');
   await tab.locator('#kind option').nth(1).waitFor({state:'attached',timeout:8000});
   await ctx.setOffline(true);tab.on('request',r=>traffic.push(r.url()));
   const list=JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8')).sources.filter(x=>x.kind==='Araştırma ve ekonomi');
   assert.equal(list.length,20);
   await tab.locator('#view').selectOption('sources');
   await tab.locator('#kind').selectOption({label:'Araştırma ve ekonomi'});
   while(await tab.locator('#more').isVisible())await tab.locator('#more').click();
   const urls=async()=>tab.locator('#matches h2 a').evaluateAll(ns=>ns.map(a=>a.getAttribute('href')));
   assert.deepEqual(await urls(),list.map(x=>x.url));
   for(const key of ['study:coins','study:coins2','study:debt','study:goals']){
    await tab.locator('#lookup').fill(key);
    assert.deepEqual(await urls(),[list.find(x=>x.id===key).url]);
   }
   assert(await tab.evaluate(()=>!localStorage.length&&!sessionStorage.length&&!location.search));
   assert.deepEqual(traffic,[]);return {width,refs:20,queries:4,requests:0};
  }finally{await ctx.close()}
 });
 await check(engine+' justice and rights in Quran study and local scope filters',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/kuran-delil.html#hak');
   await tab.locator('#hk-tools').waitFor({state:'visible',timeout:8000});
   tab.on('request',r=>traffic.push(r.url()));await ctx.setOffline(true);
   const catalog=JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8'));
   const refs=new Map(catalog.sources.map(r=>[r.id,r.url]));
   const lessons=new Set(catalog.lessons.map(r=>r.url));
   const verses=await tab.locator('#hak [data-verse]').evaluateAll(ns=>ns.map(n=>[n.dataset.verse,...Array.from(n.querySelectorAll('a[rel~=noreferrer]'),a=>a.getAttribute('href'))]));
   assert.equal(new Set(verses.map(row=>row[0])).size,16);
   for(const [v,...urls] of verses)assert.deepEqual(urls,['q:','tafsir:16:','tafsir:91:'].map(p=>refs.get(p+v)));
   const paths=await tab.locator('#hak .sf-go').evaluateAll(ns=>ns.map(n=>n.getAttribute('href')));
   assert.equal(paths.length,8);assert(paths.every(p=>lessons.has(p)));
   await tab.locator('[data-lawpair]').first().locator('summary').first().press('Enter');
   await tab.locator('.hk-answer summary').first().press('Enter');
   for(const [s,n] of [['hak',3],['toplum',3],['akit',2],['all',8]]){
    await tab.locator('[data-hk="'+s+'"]').press('Enter');
    assert.equal(await tab.locator('#hak [data-lawpair]:visible').count(),n);
    assert.equal(await tab.locator('#hk-tools [aria-pressed=true]').count(),1);
    assert((await tab.locator('#hk-hits').textContent()).startsWith(n+' soru'));
   }
   assert(await tab.locator('.hk-answer p').first().isVisible());
   await tab.evaluate(()=>document.querySelectorAll('#hak details').forEach(d=>d.open=true));
   assert.equal(await tab.locator('#hak .src a:visible').count(),48);
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   assert.deepEqual(traffic,[]);return {width,pairs:8,verses:16,tafsirs:32,requests:0};
  }finally{await ctx.close()}
 });
 await check(engine+' private legal and rights index',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/bilgi-bankasi.html');
   await tab.locator('#kind option').nth(1).waitFor({state:'attached',timeout:8000});
   await ctx.setOffline(true);tab.on('request',r=>traffic.push(r.url()));
   const list=JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8')).sources.filter(x=>x.kind==='Hukuk ve haklar');
   assert.equal(list.length,7);
   await tab.locator('#view').selectOption('sources');
   await tab.locator('#kind').selectOption({label:'Hukuk ve haklar'});
   while(await tab.locator('#more').isVisible())await tab.locator('#more').click();
   const urls=async()=>tab.locator('#matches h2 a').evaluateAll(ns=>ns.map(a=>a.getAttribute('href')));
   assert.deepEqual(await urls(),list.map(x=>x.url));
   for(const key of ['law:tmk','law:tbk','law:eris','law:arabul']){
    await tab.locator('#lookup').fill(key);
    assert.deepEqual(await urls(),[list.find(x=>x.id===key).url]);
   }
   assert(await tab.evaluate(()=>!localStorage.length&&!sessionStorage.length&&!location.search));
   assert.deepEqual(traffic,[]);return {width,refs:7,queries:4,requests:0};
  }finally{await ctx.close()}
 });
 await check(engine+' nature and invitation paired study study and local scope filters',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/kuran-delil.html#iz');
   await tab.locator('#iz-tools').waitFor({state:'visible',timeout:8000});
   tab.on('request',r=>traffic.push(r.url()));await ctx.setOffline(true);
   const catalog=JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8'));
   const refs=new Map(catalog.sources.map(r=>[r.id,r.url]));
   const lessons=new Set(catalog.lessons.map(r=>r.url));
   const verses=await tab.locator('#iz [data-verse]').evaluateAll(ns=>ns.map(n=>[n.dataset.verse,...Array.from(n.querySelectorAll('a[rel~=noreferrer]'),a=>a.getAttribute('href'))]));
   assert.equal(new Set(verses.map(row=>row[0])).size,16);
   for(const [v,...urls] of verses)assert.deepEqual(urls,['q:','tafsir:16:','tafsir:91:'].map(p=>refs.get(p+v)));
   const paths=await tab.locator('#iz .sf-go').evaluateAll(ns=>ns.map(n=>n.getAttribute('href')));
   assert.equal(paths.length,8);assert(paths.every(p=>lessons.has(p)));
   await tab.locator('[data-readpair]').first().locator('summary').first().press('Enter');
   await tab.locator('.iz-answer summary').first().press('Enter');
   for(const [s,n] of [['canli',3],['cevre',2],['davet',3],['all',8]]){
    await tab.locator('[data-iz="'+s+'"]').press('Enter');
    assert.equal(await tab.locator('#iz [data-readpair]:visible').count(),n);
    assert.equal(await tab.locator('#iz-tools [aria-pressed=true]').count(),1);
    assert((await tab.locator('#iz-hits').textContent()).startsWith(n+' soru'));
   }
   assert(await tab.locator('.iz-answer p').first().isVisible());
   await tab.evaluate(()=>document.querySelectorAll('#iz details').forEach(d=>d.open=true));
   assert.equal(await tab.locator('#iz .src a:visible').count(),48);
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   assert.deepEqual(traffic,[]);return {width,pairs:8,verses:16,tafsirs:32,requests:0};
  }finally{await ctx.close()}
 });
 await check(engine+' nature and faith source lookup',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/bilgi-bankasi.html');
   await tab.locator('#kind option').nth(1).waitFor({state:'attached',timeout:8000});
   await ctx.setOffline(true);tab.on('request',r=>traffic.push(r.url()));
   const list=JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8')).sources.filter(x=>x.kind==='Dinler ve doğa');
   assert.equal(list.length,12);
   await tab.locator('#view').selectOption('sources');
   await tab.locator('#kind').selectOption({label:'Dinler ve doğa'});
   while(await tab.locator('#more').isVisible())await tab.locator('#more').click();
   const urls=async()=>tab.locator('#matches h2 a').evaluateAll(ns=>ns.map(a=>a.getAttribute('href')));
   assert.deepEqual(await urls(),list.map(x=>x.url));
   for(const key of ['field:harv','field:torah','field:church','field:bee']){
    await tab.locator('#lookup').fill(key);
    assert.deepEqual(await urls(),[list.find(x=>x.id===key).url]);
   }
   assert(await tab.evaluate(()=>!localStorage.length&&!sessionStorage.length&&!location.search));
   assert.deepEqual(traffic,[]);return {width,refs:12,queries:4,requests:0};
  }finally{await ctx.close()}
 });
 await check(engine+' cosmos paired reading and local scope filters',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/kuran-delil.html#ufuk');
   await tab.locator('#ufuk-tools').waitFor({state:'visible',timeout:8000});
   tab.on('request',r=>traffic.push(r.url()));await ctx.setOffline(true);
   const catalog=JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8'));
   const refs=new Map(catalog.sources.map(r=>[r.id,r.url]));
   const lessons=new Set(catalog.lessons.map(r=>r.url));
   const verses=await tab.locator('#ufuk [data-verse]').evaluateAll(ns=>ns.map(n=>[n.dataset.verse,...Array.from(n.querySelectorAll('a[rel~=noreferrer]'),a=>a.getAttribute('href'))]));
   assert.equal(new Set(verses.map(row=>row[0])).size,16);
   for(const [v,...urls] of verses)assert.deepEqual(urls,['q:','tafsir:16:','tafsir:91:'].map(p=>refs.get(p+v)));
   const paths=await tab.locator('#ufuk .sf-go').evaluateAll(ns=>ns.map(n=>n.getAttribute('href')));
   assert.equal(paths.length,8);assert(paths.every(p=>lessons.has(p)));
   await tab.locator('[data-skypair]').first().locator('summary').first().press('Enter');
   await tab.locator('.ufuk-answer summary').first().press('Enter');
   for(const [s,n] of [['delil',3],['yontem',2],['evren',3],['all',8]]){
    await tab.locator('[data-ufuk="'+s+'"]').press('Enter');
    assert.equal(await tab.locator('#ufuk [data-skypair]:visible').count(),n);
    assert.equal(await tab.locator('#ufuk-tools [aria-pressed=true]').count(),1);
    assert((await tab.locator('#ufuk-hits').textContent()).startsWith(n+' soru'));
   }
   assert(await tab.locator('.ufuk-answer p').first().isVisible());
   await tab.evaluate(()=>document.querySelectorAll('#ufuk details').forEach(d=>d.open=true));
   assert.equal(await tab.locator('#ufuk .src a:visible').count(),48);
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   assert.deepEqual(traffic,[]);return {width,pairs:8,verses:16,tafsirs:32,requests:0};
  }finally{await ctx.close()}
 });
 await check(engine+' scientific source lookup',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/bilgi-bankasi.html');
   await tab.locator('#kind option').nth(1).waitFor({state:'attached',timeout:8000});
   await ctx.setOffline(true);tab.on('request',r=>traffic.push(r.url()));
   const list=JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8')).sources.filter(x=>x.kind==='Bilim ve yöntem');
   assert.equal(list.length,19);
   await tab.locator('#view').selectOption('sources');
   await tab.locator('#kind').selectOption({label:'Bilim ve yöntem'});
   while(await tab.locator('#more').isVisible())await tab.locator('#more').click();
   const urls=async()=>tab.locator('#matches h2 a').evaluateAll(ns=>ns.map(a=>a.getAttribute('href')));
   assert.deepEqual(await urls(),list.map(x=>x.url));
   for(const key of ['science:stats','science:nas1','science:phys','science:lightlaw']){
    await tab.locator('#lookup').fill(key);
    assert.deepEqual(await urls(),[list.find(x=>x.id===key).url]);
   }
   assert(await tab.evaluate(()=>!localStorage.length&&!sessionStorage.length&&!location.search));
   assert.deepEqual(traffic,[]);return {width,refs:19,queries:4,requests:0};
  }finally{await ctx.close()}
 });

 await check(engine+' digital paired reading and local scope filters',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/kuran-delil.html#pusula');
   await tab.locator('#pusula-tools').waitFor({state:'visible',timeout:8000});
   tab.on('request',r=>traffic.push(r.url()));await ctx.setOffline(true);
   const catalog=JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8'));
   const refs=new Map(catalog.sources.map(r=>[r.id,r.url]));
   const lessons=new Set(catalog.lessons.map(r=>r.url));
   const verses=await tab.locator('#pusula [data-verse]').evaluateAll(ns=>ns.map(n=>[n.dataset.verse,...Array.from(n.querySelectorAll('a[rel~=noreferrer]'),a=>a.getAttribute('href'))]));
   assert.equal(new Set(verses.map(row=>row[0])).size,16);
   for(const [v,...urls] of verses)assert.deepEqual(urls,['q:','tafsir:16:','tafsir:91:'].map(p=>refs.get(p+v)));
   const paths=await tab.locator('#pusula .sf-go').evaluateAll(ns=>ns.map(n=>n.getAttribute('href')));
   assert.equal(paths.length,8);assert(paths.every(p=>lessons.has(p)));
   await tab.locator('[data-tracepair]').first().locator('summary').first().press('Enter');
   await tab.locator('.pusula-answer summary').first().press('Enter');
   for(const [s,n] of [['hak',3],['bilgi',2],['haber',3],['all',8]]){
    await tab.locator('[data-pusula="'+s+'"]').press('Enter');
    assert.equal(await tab.locator('#pusula [data-tracepair]:visible').count(),n);
    assert.equal(await tab.locator('#pusula-tools [aria-pressed=true]').count(),1);
    assert((await tab.locator('#pusula-hits').textContent()).startsWith(n+' soru'));
   }
   assert(await tab.locator('.pusula-answer p').first().isVisible());
   await tab.evaluate(()=>document.querySelectorAll('#pusula details').forEach(d=>d.open=true));
   assert.equal(await tab.locator('#pusula .src a:visible').count(),48);
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   assert.deepEqual(traffic,[]);return {width,pairs:8,verses:16,tafsirs:32,requests:0};
  }finally{await ctx.close()}
 });
 await check(engine+' digital source lookup',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/bilgi-bankasi.html');
   await tab.locator('#kind option').nth(1).waitFor({state:'attached',timeout:8000});
   await ctx.setOffline(true);tab.on('request',r=>traffic.push(r.url()));
   const list=JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8')).sources.filter(x=>x.kind==='Dijital dünya ve felsefe');
   assert.equal(list.length,17);
   await tab.locator('#view').selectOption('sources');
   await tab.locator('#kind').selectOption({label:'Dijital dünya ve felsefe'});
   while(await tab.locator('#more').isVisible())await tab.locator('#more').click();
   const urls=async()=>tab.locator('#matches h2 a').evaluateAll(ns=>ns.map(a=>a.getAttribute('href')));
   assert.deepEqual(await urls(),list.map(x=>x.url));
   for(const key of ['digital:ai','digital:testimony','digital:lateral','digital:ethai']){
    await tab.locator('#lookup').fill(key);
    assert.deepEqual(await urls(),[list.find(x=>x.id===key).url]);
   }
   assert(await tab.evaluate(()=>!localStorage.length&&!sessionStorage.length&&!location.search));
   assert.deepEqual(traffic,[]);return {width,refs:17,queries:4,requests:0};
  }finally{await ctx.close()}
 });


 await check(engine+' life paired reading and local scope filters',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/kuran-delil.html#omur');
   await tab.locator('#omur-tools').waitFor({state:'visible',timeout:8000});
   tab.on('request',r=>traffic.push(r.url()));await ctx.setOffline(true);
   const catalog=JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8'));
   const refs=new Map(catalog.sources.map(r=>[r.id,r.url]));
   const lessons=new Set(catalog.lessons.map(r=>r.url));
   const verses=await tab.locator('#omur [data-verse]').evaluateAll(ns=>ns.map(n=>[n.dataset.verse,...Array.from(n.querySelectorAll('a[rel~=noreferrer]'),a=>a.getAttribute('href'))]));
   assert.equal(new Set(verses.map(row=>row[0])).size,20);
   for(const [v,...urls] of verses)assert.deepEqual(urls,['q:','tafsir:16:','tafsir:91:'].map(p=>refs.get(p+v)));
   const paths=await tab.locator('#omur .sf-go').evaluateAll(ns=>ns.map(n=>n.getAttribute('href')));
   assert.equal(paths.length,10);assert(paths.every(p=>lessons.has(p)));
   await tab.locator('[data-lifepair]').first().locator('summary').first().press('Enter');
   await tab.locator('.omur-answer summary').first().press('Enter');
   for(const [s,n] of [['bakim',3],['veda',3],['hayat',4],['all',10]]){
    await tab.locator('[data-omur="'+s+'"]').press('Enter');
    assert.equal(await tab.locator('#omur [data-lifepair]:visible').count(),n);
    assert.equal(await tab.locator('#omur-tools [aria-pressed=true]').count(),1);
    assert((await tab.locator('#omur-hits').textContent()).startsWith(n+' soru'));
   }
   assert(await tab.locator('.omur-answer p').first().isVisible());
   await tab.evaluate(()=>document.querySelectorAll('#omur details').forEach(d=>d.open=true));
   assert.equal(await tab.locator('#omur .src a:visible').count(),60);
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   assert.deepEqual(traffic,[]);return {width,pairs:10,verses:20,tafsirs:40,requests:0};
  }finally{await ctx.close()}
 });
 await check(engine+' life source lookup',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/bilgi-bankasi.html');
   await tab.locator('#kind option').nth(1).waitFor({state:'attached',timeout:8000});
   await ctx.setOffline(true);tab.on('request',r=>traffic.push(r.url()));
   const list=JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8')).sources.filter(x=>x.kind==='Yaşam ve bakım');
   assert.equal(list.length,8);
   await tab.locator('#view').selectOption('sources');
   await tab.locator('#kind').selectOption({label:'Yaşam ve bakım'});
   while(await tab.locator('#more').isVisible())await tab.locator('#more').click();
   const urls=async()=>tab.locator('#matches h2 a').evaluateAll(ns=>ns.map(a=>a.getAttribute('href')));
   assert.deepEqual(await urls(),list.map(x=>x.url));
   for(const key of ['life:care','life:newborn','life:ageism','life:grief']){
    await tab.locator('#lookup').fill(key);
    assert.deepEqual(await urls(),[list.find(x=>x.id===key).url]);
   }
   assert(await tab.evaluate(()=>!localStorage.length&&!sessionStorage.length&&!location.search));
   assert.deepEqual(traffic,[]);return {width,refs:8,queries:4,requests:0};
  }finally{await ctx.close()}
 });



 await check(engine+' afterlife and decisions paired reading and local scope filters',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/kuran-delil.html#deliller');
   await tab.locator('#deliller-tools').waitFor({state:'visible',timeout:8000});
   tab.on('request',r=>traffic.push(r.url()));await ctx.setOffline(true);
   const catalog=JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8'));
   const refs=new Map(catalog.sources.map(r=>[r.id,r.url]));
   const lessons=new Set(catalog.lessons.map(r=>r.url));
   const verses=await tab.locator('#deliller [data-verse]').evaluateAll(ns=>ns.map(n=>[n.dataset.verse,...Array.from(n.querySelectorAll('a[rel~=noreferrer]'),a=>a.getAttribute('href'))]));
   assert.equal(new Set(verses.map(row=>row[0])).size,40);
   for(const [v,...urls] of verses)assert.deepEqual(urls,['q:','tafsir:16:','tafsir:91:'].map(p=>refs.get(({'tafsir:91:23:100':'tafsir:91:23:99','tafsir:16:84:8':'tafsir:16:84:7'})[p+v]||p+v)));
   const paths=await tab.locator('#deliller .sf-go').evaluateAll(ns=>ns.map(n=>n.getAttribute('href')));
   assert.equal(paths.length,20);assert(paths.every(p=>lessons.has(p)));
   await tab.locator('[data-currentpair]').first().locator('summary').first().press('Enter');
   await tab.locator('.deliller-answer summary').first().press('Enter');
   for(const [s,n] of [['bakim',3],['hak',7],['gayb',10],['all',20]]){
    await tab.locator('[data-deliller="'+s+'"]').press('Enter');
    assert.equal(await tab.locator('#deliller [data-currentpair]:visible').count(),n);
    assert.equal(await tab.locator('#deliller-tools [aria-pressed=true]').count(),1);
    assert((await tab.locator('#deliller-hits').textContent()).startsWith(n+' soru'));
   }
   assert(await tab.locator('.deliller-answer p').first().isVisible());
   await tab.evaluate(()=>document.querySelectorAll('#deliller details').forEach(d=>d.open=true));
   assert.equal(await tab.locator('#deliller .src a:visible').count(),120);
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   assert.deepEqual(traffic,[]);return {width,pairs:20,verses:40,tafsirs:80,requests:0};
  }finally{await ctx.close()}
 });
 await check(engine+' contemporary issues source lookup',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/bilgi-bankasi.html');
   await tab.locator('#kind option').nth(1).waitFor({state:'attached',timeout:8000});
   await ctx.setOffline(true);tab.on('request',r=>traffic.push(r.url()));
   const list=JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8')).sources.filter(x=>x.kind==='Güncel meseleler');
   assert.equal(list.length,9);
   await tab.locator('#view').selectOption('sources');
   await tab.locator('#kind').selectOption({label:'Güncel meseleler'});
   while(await tab.locator('#more').isVisible())await tab.locator('#more').click();
   const urls=async()=>tab.locator('#matches h2 a').evaluateAll(ns=>ns.map(a=>a.getAttribute('href')));
   assert.deepEqual(await urls(),list.map(x=>x.url));
   for(const key of ['cases:organ','cases:ivf','cases:online','cases:ifta']){
    await tab.locator('#lookup').fill(key);
    assert.deepEqual(await urls(),[list.find(x=>x.id===key).url]);
   }
   assert(await tab.evaluate(()=>!localStorage.length&&!sessionStorage.length&&!location.search));
   assert.deepEqual(traffic,[]);return {width,refs:9,queries:4,requests:0};
  }finally{await ctx.close()}
 });



 await check(engine+' decision workshop keyboard feedback and private reset',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:mobile?'dark':'light'});
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/kuran-delil.html#dayanak');
   await tab.locator('#dy-controls').waitFor({state:'visible',timeout:8000});
   await ctx.setOffline(true);tab.on('request',r=>traffic.push(r.url()));
   const lessons=new Set(JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8')).lessons.map(l=>l.url));
   for(const i of [0,1,2]){
    await tab.locator('#dy-stops button').nth(i).press('Enter');
    assert.equal(await tab.locator('#dayanak .dy-answers button[aria-pressed=true]').count(),0);
    assert(lessons.has(await tab.locator('#dy-go').getAttribute('href')));
    for(const j of [0,1]){
     await tab.locator('#dayanak .dy-answers button').nth(j).press('Space');
     assert.equal(await tab.locator('#dy-reason').getAttribute('data-fit'),String(j===[1,0,1][i]));
    }
   }
   await tab.locator('#dy-notes summary').press('Enter');
   await tab.locator('#dy-restart').press('Enter');
   assert(await tab.evaluate(()=>document.activeElement===document.querySelector('#dy-stops button')&&!document.querySelector('#dy-notes').open&&document.documentElement.scrollWidth<=innerWidth+1&&!localStorage.length&&!sessionStorage.length));
   assert.deepEqual(traffic,[]);return {width,scenarios:3,choices:6,requests:0};
  }finally{await ctx.close()}
 });

 await check(engine+' all 418 topic links and final chapters from home',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try {
   const tab=await ctx.newPage();
   await go(tab,'/');
   const end=tab.locator('.ig-study a[href="/guncel-fikih-dersleri.html"]').first();
   await end.press('Enter');
   await tab.locator('#uzman-fetvasi .ig-trace').waitFor({state:'attached'});
   await go(tab,'/akademi');
   assert.equal(await tab.locator('.area ol li').count(),418);
   assert.equal(await tab.locator('.area ol li:not(:has(a.sublesson))').count(),0);
   for(const [q,id,frag] of [['berzah','a43','#berzah'],['fetva','a44','#uzman-fetvasi']]){
    await tab.locator('#search').fill(q);
    await tab.locator('#'+id+' a.sublesson[href$="'+frag+'"]').press('Enter');
    await expectFragment(tab,frag);
    await go(tab,'/akademi');
   }
   return {width,topics:418,unlinked:0};
  }finally{await ctx.close()}
 });
 await check(engine+' supportive conversations: keyboard, offline, choice reset',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:mobile?'dark':'light'});
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/kuran-delil.html#yakin');
   await tab.locator('#yk-tools').waitFor({state:'visible',timeout:8000});
   await ctx.setOffline(true);tab.on('request',r=>traffic.push(r.url()));
   const lessons=new Set(JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8')).lessons.map(l=>l.url));
   for(const i of [0,1,2]){
    await tab.locator('[data-yk]').nth(i).press('Enter');
    assert.equal(await tab.locator('#yakin [data-reply][aria-pressed=true]').count(),0);
    assert(lessons.has(await tab.locator('#yk-link').getAttribute('href')));
    for(const j of [0,1]){
     await tab.locator('#yakin [data-reply]').nth(j).press('Space');
     assert.equal(await tab.locator('#yk-note').getAttribute('data-fit'),String(j===[1,0,1][i]));
    }
   }
   await tab.locator('#yk-all summary').press('Enter');
   await tab.locator('#yk-clear').press('Enter');
   assert(await tab.evaluate(()=>document.activeElement.dataset.yk==='0'&&!document.querySelector('#yk-all').open&&document.documentElement.scrollWidth<=innerWidth+1&&!localStorage.length&&!sessionStorage.length));
   assert.deepEqual(traffic,[]);return {width,conversations:3,replies:6,requests:0};
  }finally{await ctx.close()}
 });
 await check(engine+' independent sources keyboard workshop',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:mobile?'dark':'light'});
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/kuran-delil.html#iz-sur');
   await tab.locator('#trail-interactive').waitFor({state:'visible',timeout:6000});
   await ctx.setOffline(true);tab.on('request',r=>traffic.push(r.url()));
   for(const id of ['a','b','c'])await tab.locator('#trail-'+id+' summary').press('Enter');
   assert.equal(await tab.locator('.trail-cards p:visible').count(),3);
   for(const n of [1,3,2]){
    await tab.locator('[data-roots="'+n+'"]').press('Enter');
    assert.equal(await tab.locator('#trail-feedback').getAttribute('data-solved'),String(n===2));
    assert.equal(await tab.locator('#iz-sur [aria-pressed=true]').count(),1);
    assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   }
   await tab.locator('#trail-reset').press('Enter');
   assert(await tab.evaluate(()=>document.activeElement===document.querySelector('#trail-a summary')&&!document.querySelector('#iz-sur details[open]')&&!localStorage.length&&!sessionStorage.length));
   assert.deepEqual(traffic,[]);
   return {width,choices:3,requests:0,reset:true};
  }finally{await ctx.close()}
 });
 await check(engine+' starlight distance accessible lab',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:mobile?'dark':'light'});
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/kuran-delil.html#isik-olcegi');
   const slider=tab.locator('#sky-input');
   await slider.waitFor({state:'visible',timeout:6000});await ctx.setOffline(true);
   tab.on('request',r=>traffic.push(r.url()));
   for(const [key,k] of [['Home',1],['ArrowRight',2],['ArrowRight',3],['ArrowRight',4],['End',5]]){
    await slider.press(key);
    await tab.waitForFunction(k=>document.querySelector('#sky-result').textContent.includes('1/'+(k*k)+' ışık'),k,{timeout:4000});
    assert.equal(await slider.inputValue(),String(k));
    assert.equal(await tab.locator('.sky-orbit i.chosen').count(),1);
    assert(await tab.locator('.sky-orbit i').nth(k-1).evaluate(n=>n.classList.contains('chosen')));
   }
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1&&!localStorage.length&&!sessionStorage.length));
   assert.deepEqual(traffic,[]);return {width,states:5,requests:0};
  }finally{await ctx.close()}
 });
 await check(engine+' compare publication bytes offline without transfer',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:mobile?'dark':'light'});
  try{
   const tab=await ctx.newPage(),out=[];
   tab.on('request',req=>{if(new URL(req.url()).origin!==new URL(base).origin)out.push(req.url())});
   await go(tab,'/yayin-kontrol.html');
   const input=tab.locator('#disk'),status=tab.locator('#verdict');
   await tab.waitForFunction(()=>typeof document.querySelector('#disk').onchange==='function');
   // WebKit's protocol offline toggle interferes with local blob reads.
   // Deny every outbound request at routing level, including same-origin resources.
   // Any attempted request still fails the empty traffic assertion below.
   await ctx.route(/^https?:/i,route=>route.abort('internetdisconnected'));
   if(browserType!==webkit)await ctx.setOffline(true);
   tab.on('request',req=>out.push(req.url()));
   // Use the same in-memory File transport on both engines while offline.
   // A new name for each selection prevents mobile file choosers coalescing changes.
   let turn=0;
   const expect=async t=>{
    try{await tab.waitForFunction(t=>document.querySelector('#verdict').textContent.startsWith(t),t,{timeout:8000})}
    catch(e){throw Error(JSON.stringify({turn,expected:t,actual:await status.textContent(),facts:await tab.evaluate(()=>[isSecureContext,!!crypto.subtle,document.querySelector('#disk').files[0]?.size,document.querySelector('#ref').selectedIndex])}))}
   };
   const pick=async(buffer,msg)=>{
    const name='review-'+(++turn)+'.json';
    await input.setInputFiles({name,mimeType:'application/json',buffer});
    await expect(msg);
   };
   const catalogue=fs.readFileSync('site/ders-katalogu.json'),texts=fs.readFileSync('site/ders-metinleri.json');
   await pick(catalogue,'Dosya eşleşti');
   await tab.locator('#ref').selectOption({index:1});await expect('Henüz');
   await pick(catalogue,'Dosya eşleşmedi');
   await pick(texts,'Dosya eşleşti');
   await pick(Buffer.from('changed'),'Dosya eşleşmedi');
   await pick(Buffer.alloc(0),'Boş veya');
   await tab.locator('#reset').press('Enter');await expect('Henüz');
   assert.equal(await input.inputValue(),'');
   await tab.evaluate(()=>{document.querySelectorAll('details').forEach(d=>d.open=true)});
   assert(await tab.evaluate(()=>!localStorage.length&&!sessionStorage.length&&document.documentElement.scrollWidth<=innerWidth+1));
   assert.deepEqual(out,[]);
   return {width,match:2,rejected:3,requests:0,network:browserType===webkit?'deny-all-http':'offline-and-deny-all-http'};
  }finally{await ctx.close()}
 });
 await check(engine+' public archive opt-in privacy and simulated provider responses',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage(),calls=[];
   const hash='0x7748759095c3b41819492f7797788b5d8d66fd89f936e6e3d9ee4d831d09a50f',addr='0x4d1529cdc58640405048061e42ea87bb42045121';
   const valid={transactionHash:hash,to:addr,blockNumber:'0x17e7aa5',blockHash:'0x'+'c'.repeat(64),status:'0x1'};
   function response(receipt=valid,network='0x1',height='0x17e7ab1'){
    return [network,receipt,height].map((result,i)=>({jsonrpc:'2.0',id:i+1,result})).reverse();
   }
   const cases=[response(),response({...valid,transactionHash:'0x00'}),response({...valid,to:'0x00'}),response({...valid,status:'0x0'}),response(valid,'0x1','0x17e7aa5'),null,response(valid,'0x5'),response(null),response({...valid,blockHash:null}),response().map(r=>({...r,id:1})),{error:{code:-32000,message:'private error'}},response().slice(1),response({...valid,blockNumber:'0x2a'}),response({...valid,blockHash:'0x'+'0'.repeat(64)})];
   const log={transactionHash:hash,blockHash:valid.blockHash,blockNumber:valid.blockNumber,removed:false};
   cases.push(response().map(r=>({...r,error:null})),response({...valid,logs:[{...log,removed:true}]}),
    response({...valid,logs:[{...log,blockHash:'0x'+'9'.repeat(64)}]}),response({...valid,logs:[{...log,transactionHash:'0x00'}]}),
    response({...valid,logs:[{...log,blockNumber:'0x2a'}]}),response({...valid,logs:{}}));
   const expectRequest=['eth_chainId','eth_getTransactionReceipt','eth_blockNumber'].map((method,i)=>({jsonrpc:'2.0',method,params:i===1?[hash]:[],id:i+1}));
   await tab.route(/^https:\/\/(?:ethereum-rpc\.publicnode\.com|eth\.drpc\.org)\//,async route=>{
    const req=route.request();
    const headers={'access-control-allow-origin':'*','access-control-allow-methods':'POST,OPTIONS','access-control-allow-headers':'content-type','content-type':'application/json'};
    if(req.method()==='OPTIONS')return route.fulfill({status:204,headers,body:''});
    calls.push([req.method(),req.url(),req.headers().referer||'',req.postData()]);
    const extra=[response({...valid,logs:[log]}),response({...valid,blockHash:'0x'+'d'.repeat(64)}),cases[0]];
    const data=calls.length>cases.length?extra[calls.length-cases.length-1]:cases[calls.length-1];
    if(!data)return route.abort();
    return route.fulfill({status:200,headers,body:JSON.stringify(data)});
   });
   await go(tab,'/yayin-kontrol.html');
   await tab.waitForFunction(()=>typeof document.querySelector('#chain').onclick==='function');
   assert.equal(calls.length,0);
   for(let i=0;i<cases.length;i++){
    await tab.locator('#chain').press('Enter');
    await tab.waitForFunction(()=>!document.getElementById('chain').disabled,{},{timeout:6000});
    assert.equal(await tab.locator('#result').getAttribute('data-state'),i===0?'ok':'bad');
    if([7,10,11].includes(i)){
     const msg=await tab.locator('#result').textContent();
     assert(msg.startsWith(({7:'İşlem makbuzu',10:'Sağlayıcı sorguyu',11:'Üç sorgunun'})[i]));
     assert(!msg.includes('private error'));
    }
    assert.deepEqual(calls[i],['POST','https://ethereum-rpc.publicnode.com/','',JSON.stringify(expectRequest)]);
   }
   for(const [j,input] of [cases[0],cases[6],'not JSON'].entries()){
    await tab.locator('#receipt-file').setInputFiles({name:'record-'+j+'.json',mimeType:'application/json',buffer:Buffer.from(typeof input==='string'?input:JSON.stringify(input))});
    await tab.waitForFunction(t=>document.querySelector('#result').textContent.startsWith(t),['Seçilen yanıt','Ağ, işlem','Geçerli bir JSON'][j],{timeout:6500});
    assert.equal(await tab.locator('#result').getAttribute('data-state'),j===0?'local':'bad');
   }
   assert.equal(calls.length,cases.length);
   await tab.locator('#ig-provider').selectOption('second');
   assert.equal(calls.length,cases.length);
   assert((await tab.locator('#result').textContent()).includes('henüz'));
   await tab.locator('#chain').press('Enter');
   await tab.waitForFunction(()=>document.querySelector('#result').dataset.state==='ok',{},{timeout:6000});
   assert((await tab.locator('#result').textContent()).startsWith('dRPC'));
   assert.equal(calls.length,cases.length+1);
   assert.deepEqual(calls.at(-1),['POST','https://eth.drpc.org/','',JSON.stringify(expectRequest)]);
   assert.equal(await tab.locator('#consensus').getAttribute('data-state'),'');
   await tab.locator('#ig-provider').selectOption('primary');
   for(const state of ['bad','ok']){
    await tab.locator('#chain').press('Enter');
    await tab.waitForFunction(s=>document.querySelector('#consensus').dataset.state===s,state,{timeout:6500});
    assert.equal(await tab.locator('#result').getAttribute('data-state'),state);
   }
   assert.equal(calls.length,cases.length+3);
   return {width,providers:2,detectedConflict:true,simulated:true,rejected:cases.length-1,noAutomaticRequest:true,localChecks:3};
  }finally{await ctx.close()}
 });
 await check(engine+' net estate exercise in both frameworks without external requests',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:mobile?'dark':'light'});
  try{
   const tab=await ctx.newPage(),traffic=[];
   await go(tab,'/kuran-delil.html#pay');
   const step=tab.locator('#net-step');
   await step.waitFor({state:'visible',timeout:8000});
   await ctx.setOffline(true);tab.on('request',r=>traffic.push(r.url()));
   assert.equal(await step.inputValue(),'240');
   for(const [net,fiqh,legal] of [[120,[15,70,35],[30,45,45]],[480,[60,280,140],[120,180,180]],[240,[30,140,70],[60,90,90]]]){
    await step.selectOption(String(net));
    for(const [id,want] of [['fiqh',fiqh],['legal',legal]]){
     const v=(await tab.locator('#'+id+'-out').textContent()).match(/\d+/g).map(Number);
     assert.deepEqual(v,want);assert.equal(v.reduce((a,b)=>a+b,0),net);
    }
   }
   await tab.locator('#pay summary').press('Enter');
   assert(await tab.locator('#pay details p').isVisible());
   assert.deepEqual(await tab.locator('#pay a').evaluateAll(ns=>ns.map(a=>a.getAttribute('href'))),['/muamelat-dersleri.html#miras','/muamelat-dersleri.html#ulke-hukuku']);
   assert(await tab.evaluate(()=>!localStorage.length&&!sessionStorage.length&&!location.search&&document.documentElement.scrollWidth<=innerWidth+1));
   assert.deepEqual(traffic,[]);return {width,scenarios:3,totals:6,requests:0};
  }finally{await ctx.close()}
 });
 await check(engine+' small display chapter keyboard travel and 150 percent text',async()=>{
  const ctx=await browser.newContext({...contextOptions,viewport:{width:184,height:224},colorScheme:'dark'});
  try{
   const tab=await ctx.newPage();await go(tab,'/kisa.html');
   const select=tab.locator('#mini-jump');await select.waitFor({state:'visible',timeout:8000});
   await ctx.setOffline(true);
   await tab.evaluate(()=>document.documentElement.style.fontSize='150%');
   await select.selectOption('24');
   for(const [key,n] of [['PageDown',32],['PageDown',42],['PageUp',32],['PageDown',42],['PageDown',54],['PageDown',65],['PageDown',75],['PageDown',85],['PageDown',95],['PageDown',103],['PageDown',113],['PageDown',121],['PageDown',130],['PageDown',140],['PageDown',148],['PageDown',158],['End',167]]){
    await tab.keyboard.press(key);
    const card=tab.locator('.mini-card').nth(n);
    assert(await card.isVisible());await tab.keyboard.press('Enter');assert(await card.locator('p').isVisible());
    assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   }
   assert.equal(await select.inputValue(),'158');return {chapters:18,text:'150%',width:184};
  }finally{await ctx.close()}
 });
 await check(engine+' learning calendar separates starters, cycle and reading',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();
   const results=[];
   for(const [path,selector,n,phrase] of [['/365-okuma','article.day',365,'gün gün'],['/marifetullah','article.card',30,'335'],['/daily-spiritual','[data-daily-index]',20,'20 başlıklı']]){
    await go(tab,path);
    const info=tab.locator('details.ig-program');
    await info.locator('summary').focus();
    await tab.keyboard.press('Enter');
    await info.locator('p').waitFor({state:'visible',timeout:3500});
    assert((await info.innerText()).includes(phrase));
    assert.equal(await info.locator('nav a').count(),2);
    assert.equal(await tab.locator(selector).count(),n);
    assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    results.push({path,entries:n});
   }
   return results;
  }finally{await ctx.close()}
 });
 await check(engine+' twenty source distinctions by keyboard',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();
   for(const path of ['/ahiret-dersleri.html','/guncel-fikih-dersleri.html']){
    await go(tab,path);
    const boxes=tab.locator('article .ig-review');
    assert.equal(await boxes.count(),10);
    for(let i=0;i<10;i++){
     const box=boxes.nth(i);
     await box.locator('summary').press('Enter');
     await box.locator('p').last().waitFor({state:'visible',timeout:3500});
     assert.equal(await box.locator('p:visible').count(),3);
     assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    }
   }
   return {lessons:20,humanApproval:false};
  }finally{await ctx.close()}
 });
 await check(engine+' audio accessible controls, offline transition and last verse',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();
   let outbound=0;
   await tab.route('https://d.quranenc.com/**',r=>{outbound++;return r.abort()});
   await go(tab,'/dinle');
   const play=tab.getByRole('button',{name:'Dinle',exact:true}),msg=tab.locator('#audio-msg');
   await tab.waitForFunction(()=>document.getElementById('play').onclick!==null);
   assert.equal(await play.getAttribute('aria-controls'),'audio');
   assert.equal(await tab.locator('#audio').getAttribute('src'),null);assert.equal(outbound,0,'before user action');
   assert.equal(await msg.getAttribute('role'),'status');
   assert.equal(await msg.getAttribute('aria-live'),'polite');
   assert.equal(await msg.getAttribute('aria-atomic'),'true');
   await tab.locator('#ayah').fill('7');await tab.locator('#ayah').press('Tab');
   const next=tab.getByRole('button',{name:'Sonraki sûre',exact:true});
   await next.waitFor({state:'visible',timeout:3500});
   await ctx.setOffline(true);
   await tab.waitForFunction(()=>!navigator.onLine,undefined,{timeout:3500});
   await play.press('Enter');
   assert((await msg.innerText()).includes('Çevrimdışı'));
   await next.press('Space');
   assert.equal(await tab.locator('#surah').inputValue(),'2');
   assert.equal(await tab.locator('#ayah').inputValue(),'1');
   assert.equal(await tab.locator('#audio').getAttribute('src'),null);
   assert((await tab.locator('#audio').getAttribute('data-selected-src')).endsWith('/002001.mp3'));
   assert.equal(outbound,0);
   await ctx.setOffline(false);
   await tab.waitForFunction(()=>navigator.onLine,undefined,{timeout:3500});
   assert(await tab.locator('#audio').evaluate(a=>a.paused));
   await tab.locator('#surah').fill('114');await tab.locator('#surah').press('Tab');
   await tab.locator('#ayah').fill('6');await tab.locator('#ayah').press('Tab');
   assert(await tab.locator('#next').isDisabled());
   assert.equal(outbound,0);
   return {boundary:'1:7 → 2:1',outbound,autoResume:false,screenReader:'NOT RUN'};
  }finally{await ctx.close()}
 });
 await check(engine+' QuranEnc original sound: native element, no effects, no prefetch',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   await ctx.addInitScript(()=>{
    window.igAudioGraphAttempts=0;
    for(const key of ['AudioContext','webkitAudioContext'])if(window[key]){
     const Original=window[key];
     window[key]=new Proxy(Original,{construct(target,args){window.igAudioGraphAttempts++;return Reflect.construct(target,args)}});
    }
   });
   const tab=await ctx.newPage(),requests=[];
   const rate=24000,len=rate*6*2,wav=Buffer.alloc(44+len);
   wav.write('RIFF');wav.writeUInt32LE(len+36,4);wav.write('WAVEfmt ',8);wav.writeUInt32LE(16,16);
   wav.writeUInt16LE(1,20);wav.writeUInt16LE(1,22);wav.writeUInt32LE(rate,24);wav.writeUInt32LE(rate*2,28);
   wav.writeUInt16LE(2,32);wav.writeUInt16LE(16,34);wav.write('data',36);wav.writeUInt32LE(len,40);
   for(let i=44;i<wav.length;i+=14262)wav.writeInt16LE(900,i);
   await tab.route('https://d.quranenc.com/**',route=>{
    requests.push(route.request().url());
    return route.fulfill({status:200,contentType:'audio/wav',headers:{'access-control-allow-origin':'https://different-origin.invalid'},body:wav});
   });
   await go(tab,'/dinle');
   const audio=tab.locator('#audio');
   assert.equal(await audio.getAttribute('src'),null);
   assert.equal(await tab.locator('#ig-space,#ig-bearing,#ig-center').count(),0);
   await tab.evaluate(()=>{window.igNativePlayer=document.getElementById('audio')});
   assert.equal(requests.length,0);
   await tab.locator('#play').press('Enter');
   await tab.waitForFunction(()=>{const a=document.getElementById('audio');return !a.paused&&a.currentTime>.12&&a.readyState>=2},undefined,{timeout:10000});
   const state=await tab.evaluate(()=>{const a=document.getElementById('audio');return {native:a===window.igNativePlayer,cors:a.crossOrigin,contexts:window.igAudioGraphAttempts,alternate:!!a.igAlternate,rate:a.playbackRate,volume:a.volume,src:a.currentSrc}});
   assert.equal(state.native,true);assert.equal(state.cors,null);assert.equal(state.contexts,0);assert.equal(state.alternate,false);assert.equal(state.rate,1);assert.equal(state.volume,1);
   assert(state.src.endsWith('/english_rwwad/001001.mp3'));
   assert.equal(await audio.count(),1);assert(requests.length>=1&&requests.every(u=>u.endsWith('/english_rwwad/001001.mp3')));
   await tab.locator('#play').press('Enter');assert(await audio.evaluate(a=>a.paused));
   await tab.locator('#next').press('Enter');
   await tab.waitForFunction(()=>document.getElementById('audio').currentSrc.endsWith('/001002.mp3'));
   assert(await tab.evaluate(()=>document.getElementById('audio')===window.igNativePlayer&&window.igAudioGraphAttempts===0));
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   return {fixture:'synthetic PCM',network:requests.length,originalNative:true,applicationAudioGraph:0,humanListening:'NOT RUN'};
  }finally{await ctx.close()}
 });
 await check(engine+' compact cards without JavaScript at 184 pixels',async()=>{
  const ctx=await browser.newContext({...contextOptions,javaScriptEnabled:false,viewport:{width:184,height:224}});
  try{
   const tab=await ctx.newPage();
   await go(tab,'/kisa.html');
   await ctx.setOffline(true);
   const cards=tab.locator('#mini-stack details.mini-card');
   assert.equal(await cards.count(),168);
   assert.equal(await cards.locator('summary:visible').count(),168);
   assert.equal(await tab.locator('#mini-tools:visible,#mini-nav:visible').count(),0);
   const links=await cards.locator('a').evaluateAll(nodes=>nodes.map(n=>n.getAttribute('href')));
   assert.equal(new Set(links).size,168);
   for(const i of [0,148,158,167]){
    const card=cards.nth(i);
    await card.locator('summary').click();
    assert(await card.locator('p').isVisible()&&await card.locator('a').isVisible());
    assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   }
   return {width:184,scriptless:true,questions:links.length,answersOpened:4};
  }finally{await ctx.close()}
 });
 await check(engine+' compact review cards at watch sizes and round layout',async()=>{
  const ctx=await browser.newContext({...contextOptions,colorScheme:width===1280?'light':'dark'});
  try{
   const tab=await ctx.newPage(),traffic=[];
   const press=async n=>{await n.focus();await tab.keyboard.press('Enter')};
   await go(tab,'/kisa.html');
   await tab.locator('#mini-tools').waitFor({state:'visible',timeout:8000});
   await ctx.setOffline(true);tab.on('request',r=>traffic.push(r.url()));
   const links=new Set(JSON.parse(fs.readFileSync('site/ders-katalogu.json','utf8')).lessons.filter(x=>/^IG-(?:2[789]|3[0-9]|4[01234])-T/.test(x.id)).map(x=>x.url));
   assert.equal(links.size,168);
   assert.deepEqual(new Set(await tab.locator('.mini-card a').evaluateAll(ns=>ns.map(n=>n.getAttribute('href')))),links);
   const sizes=[[156,184],[184,224],[192,192],[240,240]];
   const checkFit=async()=>{const result=await tab.evaluate(()=>({viewport:innerWidth,scroll:document.documentElement.scrollWidth,targets:[...document.querySelectorAll('#mini button,#mini summary,#mini a')].map(n=>n.getBoundingClientRect()).filter(r=>r.height).every(r=>r.height>=44&&r.width>=44)}));assert(result.targets&&result.scroll<=result.viewport+1,JSON.stringify(result))};
   for(const [w,h] of sizes){
    await tab.setViewportSize({width:w,height:h});
    await tab.locator('#mini-circle').setChecked(w===h);
    await checkFit();
   }
   for(let i=0;i<168;i++){
    assert.equal(await tab.locator('.mini-card:visible').count(),1);
    assert((await tab.locator('#mini-index').textContent()).startsWith((i+1)+' / 168'));
    const summary=tab.locator('.mini-card:visible summary');
    await press(summary);assert(await tab.locator('.mini-card:visible p').isVisible());
    await checkFit();await press(tab.locator('#mini-next'));
    assert(await tab.evaluate(()=>document.activeElement.tagName==='SUMMARY'));
   }
   assert((await tab.locator('#mini-index').textContent()).startsWith('1 / 168'));
   await press(tab.locator('#mini-back'));assert((await tab.locator('#mini-index').textContent()).startsWith('168 / 168'));
   assert.deepEqual(traffic,[]);assert(await tab.evaluate(()=>!localStorage.length&&!sessionStorage.length&&!location.search));
   return {width,cards:168,sizes,round:true,requests:0};
  }finally{await ctx.close()}
 });
 await check(engine+' use all language and legal reasoning lessons with scripts disabled',async()=>{
  const ctx=await browser.newContext({...contextOptions,javaScriptEnabled:false,colorScheme:'dark'});
  try{
   const tab=await ctx.newPage(),offsite=[];
   tab.on('request',r=>{if(new URL(r.url()).origin!==new URL(base).origin)offsite.push(r.url())});
   let total=0,choices=0;
   for(const [name,count] of [['arapca',8],['fikih-usulu',10],['mezhepler',8]]){
    await go(tab,'/'+name+'-dersleri.html');
    const articles=tab.locator('article');
    assert.equal(await articles.count(),count);
    for(const part of ['.ig-case p','.try p','.ig-term [lang=ar][dir=rtl]','.practice-question summary'])assert.equal(await articles.locator(part).count(),count);
    await ctx.setOffline(true);
    await tab.locator('.practice-question summary').first().click();
    assert(await tab.locator('.practice-question details p').first().isVisible());
    await tab.evaluate(()=>document.querySelectorAll('details').forEach(node=>node.open=true));
    assert.equal(await articles.locator('.practice-question p:visible').count(),count);
    choices+=await articles.locator('.ig-option p:visible').count();
    assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),name);
    total+=count;await ctx.setOffline(false);
   }
   assert.equal(choices,13);assert.deepEqual(offsite,[]);
   return {width,total,choices,withoutScripts:true,offlineAfterLoad:true,offsite:offsite.length};
  }finally{await ctx.close()}
 });
 if(engine==='chromium-desktop'){
  for(const chapter of ['arapca','fikih-usulu','mezhepler','oruc','zekat','hac','peygamberler','siyer','sahabe','alimler','tarih','aile','genclik','psikoloji','saglik','beslenme','egitim','ekonomi','muamelat','toplum','davet','doga','evren','bilim','teknoloji','felsefe','omur','cenaze','ahiret','guncel-fikih']){
   await check('axe WCAG A/AA '+chapter+'-dersleri',async()=>{
    const ctx=await browser.newContext(contextOptions);
    try{
     const tab=await ctx.newPage();await go(tab,'/'+chapter+'-dersleri.html');
     await tab.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));
     await tab.evaluate(axe.source);
     const violations=await tab.evaluate(async()=>{
      const r=await window.axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});
      return r.violations.map(v=>[v.id,v.nodes.slice(0,2).map(n=>[n.target,n.failureSummary])]);
     });
     assert.deepEqual(violations,[]);return {chapter,violations:0};
    }finally{await ctx.close()}
   });
  }
  for(const chapter of ['kaynak-sinavi','tarih-seridi','kuran-delil','kisa']){
   await check('axe WCAG A/AA '+chapter,async()=>{
    const ctx=await browser.newContext(contextOptions);
    try{
     const tab=await ctx.newPage();await go(tab,'/'+chapter+'.html');
     if(chapter==='kaynak-sinavi')await tab.locator('#source-options button').first().click();
     await tab.evaluate(axe.source);
     const violations=await tab.evaluate(async()=>{
      const r=await window.axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});
      return r.violations.map(v=>[v.id,v.nodes.slice(0,2).map(n=>[n.target,n.failureSummary])]);
     });
     assert.deepEqual(violations,[]);return {chapter,violations:0};
    }finally{await ctx.close()}
   });
  }
 }
 await check(engine+' home reading continuity and voluntary prayer',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();await go(tab,'/');
   const count=tab.locator('#home-reading-count'),meter=tab.locator('#home-reading-meter');
   assert.match(await count.textContent(),/0 \/ 365/);
   const key='islamglobal-quran365-v1';
   const sample=JSON.stringify([1,2,2,365,0,366,"3"]);
   await tab.evaluate(({key,sample})=>localStorage.setItem(key,sample),{key,sample});
   await tab.reload();
   assert.match(await count.textContent(),/3 \/ 365/);
   assert.equal(await meter.evaluate(e=>e.value),3);
   await tab.evaluate(key=>localStorage.setItem(key,'invalid JSON'),key);await tab.reload();
   assert.match(await count.textContent(),/okunamadı/);assert.equal(await meter.isVisible(),false);
   const complete=JSON.stringify(Array.from({length:365},(_,i)=>i+1));
   await tab.evaluate(({key,complete})=>localStorage.setItem(key,complete),{key,complete});await tab.reload();
   assert.match(await count.textContent(),/365 \/ 365/);
   assert.equal(await meter.evaluate(e=>e.value),365);
   assert.equal(await tab.locator('.v4-learning-link').getAttribute('href'),'/365-okuma');
   assert.equal(await tab.locator('#home-dua').count(),0);
   assert.equal(await tab.getByRole('navigation',{name:'Ana menü'}).getByRole('link',{name:'İletişim'}).count(),1);
   assert.match(await tab.locator('.ig-moon').innerText(),/Bugün nereden başlayayım/);
   assert.doesNotMatch(await tab.locator('.ig-moon').innerText(),/Ramazan’ın ilk günü açılış/);
   const pendingPlan=tab.waitForEvent('download');
   await tab.locator('#ig-plan').click();
   const plan=await pendingPlan;
   assert.equal(plan.suggestedFilename(),'islamglobal-okuma.txt');
   const rows=fs.readFileSync(await plan.path(),'utf8');
   assert.equal((rows.match(/\[ \]/g)||[]).length,30);
   const requestsForSearch=[];
   const recordSearch=req=>requestsForSearch.push(req.url());
   tab.on('request',recordSearch);
   const searchField=tab.locator('#home-search');
   await searchField.fill('miras');
   await searchField.press('Enter');
   await tab.waitForURL(url=>url.pathname==='/akademi'&&!url.hash&&!url.search);
   await tab.locator('#search').waitFor({state:'visible'});
   assert.equal(await tab.locator('#search').inputValue(),'miras');
   assert(await tab.locator('#a33').evaluate(n=>n.open));
   tab.off('request',recordSearch);
   assert(requestsForSearch.some(raw=>new URL(raw).pathname==='/akademi'));
   assert(!requestsForSearch.some(raw=>raw.split('#')[0].includes('miras')||new URL(raw).searchParams.has('q')));
   await tab.locator('#ig-clear-search').click();
   await tab.locator('#ig-guide summary').click();
   const question=tab.locator('#ig-question');
   await question.fill('Miras hakkında nereden başlayabilirim?');
   await question.press('Enter');
   const result=tab.locator('#ig-answer button').first();
   assert.match(await result.textContent(),/33\.6 · Miras/);
   await result.click();
   assert(await tab.locator('#a33').evaluate(n=>n.open));
   for(const [q,label] of [['kuran','Kur’an'],['Ramazan','Oruç ve Ramazan'],['Zekâtın şartları','16.1 · Zekât şartları']]){
     await question.fill(q);await question.press('Enter');
     assert((await result.textContent()).includes(label),q);
   }
   for(const bad of ['114:7','2:287','94:6-5','0:1','٢:٠','20:114xyz']){
     await question.fill(bad);await question.press('Enter');
     assert.equal(await tab.locator('#ig-answer a,#ig-answer button').count(),0);
     assert.match(await tab.locator('#ig-answer').textContent(),/kontrol edin/);
   }
   for(const [q,key] of [['٢:٢٥٥','2:255'],['۹۴:۵–۶','94:5-6'],['20:114','20:114']]){
     await question.fill(q);await question.press('Enter');
     assert.equal(await tab.locator('#ig-answer a').getAttribute('href'),'/kuran#verse='+encodeURIComponent(key));
   }
   await question.fill('zzzzzzz');
   await question.press('Enter');
   assert.equal(await tab.locator('#ig-answer button').count(),0);
   await tab.locator('#ig-forget').click();
   assert.equal(await question.inputValue(),'');
   assert.equal(new URL(tab.url()).search,'');
   await question.fill('20:114');await question.press('Enter');
   await tab.locator('#ig-answer a').click();
   await tab.locator('#read-source-link').waitFor({state:'visible'});
   assert.equal(await tab.locator('#read-source-link').getAttribute('href'),'https://quran.com/20/114');
   await go(tab,'/iletisim');
   assert.equal(await tab.locator('#ig-contact-options + details').count(),1);
   assert.equal(await tab.locator('section[aria-labelledby="ig-contact-options"] details').count(),4);
   const partners=tab.locator('#ortaklarimiz');
   assert.equal(await partners.locator('h2').textContent(),'İşbirlikçi Yoldaşlarımız');
   const partnerRegistry=JSON.parse(fs.readFileSync('portfolio/islamglobal-collaborators.json','utf8'));
   const today=new Date().toISOString().slice(0,10);
   const activePartners=partnerRegistry.records.filter(r=>r.contribution_confirmed===true&&r.public_naming_consent===true&&(!r.valid_through||r.valid_through>=today));
   assert.equal(Number(await partners.getAttribute('data-confirmed-count')),activePartners.length);
   assert.equal(await partners.locator('.ig-partner-record').count(),activePartners.length);
   if(activePartners.length===0){assert.match(await partners.innerText(),/Henüz ilan edilmiş/);assert.equal(await partners.locator('a,img,li,button,form').count(),0);}
   else for(const entry of activePartners){assert.equal(await partners.getByRole('heading',{name:entry.name,exact:true}).count(),1);}
   assert.match(await partners.innerText(),/181 dil hedefi/);
   assert.equal(await partners.locator('[lang=en] h3').last().textContent(),'Our collaborating companions');
   assert.equal(await partners.locator('form,img,button').count(),0);
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await go(tab,'/destek.html');
   const partnerLink=tab.locator('a[href="/iletisim#ortaklarimiz"]');
   assert.equal(await partnerLink.count(),1);
   await partnerLink.focus();await partnerLink.press('Enter');
   await tab.waitForURL('**/iletisim#ortaklarimiz');
   assert(await tab.locator('#ortaklarimiz').isVisible());
   const directory=tab.locator('#merkezler a[href="/dunya-kurumlari.html"]');
   assert.equal(await directory.count(),1);
   assert.equal(await tab.locator('#merkezler a[href^="https:"]').count(),0);
   await directory.focus();await directory.press('Enter');
   await tab.waitForURL('**/dunya-kurumlari.html');
   const regions=tab.locator('details.language[id^="region-"]');
   assert.equal(await regions.count(),250);
   assert.equal(await regions.evaluateAll(ns=>new Set(ns.map(n=>n.id)).size),250);
   const reviewed=regions.filter({has:tab.locator('li a[href^="https:"]')});
   assert.equal(await reviewed.count(),71);
   await reviewed.first().locator('summary').press('Enter');
   assert(await reviewed.first().locator('li a').first().isVisible());
   const entries=await regions.locator('li a').evaluateAll(items=>items.map(a=>[a.protocol,a.rel]));
   assert.equal(entries.length,83);
   assert(entries.every(([scheme,rel])=>scheme==='https:'&&rel.includes('noreferrer')));
   await go(tab,'/iletisim');
   assert(await tab.locator('.ig-doors button').isDisabled());
   assert.equal(await tab.locator('h1').textContent(),'İletişim');
   assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   const requests=[];tab.on('request',r=>requests.push(r.method()+' '+r.url()));
   const before=await tab.evaluate(()=>JSON.stringify(Object.entries(localStorage).sort()));
   const card=tab.locator('#contact-dua'),summary=card.locator('summary');
   assert.equal(await card.locator('img,svg').count(),0);
   assert.equal(await card.locator('.dua-name').textContent(),'KÂNİ MERT HÜRSEV');
   assert.equal(await card.locator('.dua-action').textContent(),'RABBİM İLMİMİ ARTIR');
   assert.equal(await card.locator('.dua-kicker').textContent(),'TAHA:20:114');
   assert.match(await summary.textContent(),/DUA ET/);
   assert.equal(await card.locator('#contact-dua-like').isVisible(),true);
   assert.match(await card.locator('.dua-appreciation').textContent(),/BEĞEN/);
   await summary.focus();await tab.keyboard.press('Enter');
   assert.equal(await tab.locator('#contact-dua-disclosure').evaluate(n=>n.open),true);
   assert.equal(await tab.locator('#contact-dua a').getAttribute('href'),'https://quran.com/20/114');
   const like=tab.locator('#contact-dua-like');
   assert.equal(await like.isChecked(),false);
   await like.focus();await tab.keyboard.press('Space');assert.equal(await like.isChecked(),true);
   await tab.keyboard.press('Space');assert.equal(await like.isChecked(),false);
   assert.equal(await tab.locator('#contact-dua form').count(),0);
   assert.match(await tab.locator('#contact-dua-privacy').textContent(),/sunucuya gönderilmez/);
   assert.equal(await like.getAttribute('autocomplete'),'off');
   assert((await tab.locator('.dua-appreciation').boundingBox()).height>=44);

   assert.equal(await tab.evaluate(()=>JSON.stringify(Object.entries(localStorage).sort())),before);
   assert.equal(requests.length,0,'prayer controls must not send requests');
   assert.equal(await tab.locator('meta[name="robots"]').getAttribute('content'),'noindex,follow');
   if(engine==='chromium-desktop'){
     await tab.evaluate(axe.source);
     const result=await tab.evaluate(async()=>await window.axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}}));
     assert.equal(result.violations.length,0,JSON.stringify(result.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)}))));
   }
   return {scope:'Local user-marked reading days, contact-only optional prayer, no prayer record'};
  }finally{await ctx.close()}
 });


 await check(engine+' reading progress preserves corrupt data and failed writes',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage(),key='islamglobal-quran365-v1';
   await go(tab,'/365-okuma');
   await tab.locator('input[data-day="1"]').check();
   await tab.evaluate(k=>{localStorage.setItem(k,'invalid JSON');window.dispatchEvent(new Event('pageshow'))},key);
   assert.equal(await tab.evaluate(k=>localStorage.getItem(k),key),'invalid JSON');
   assert(await tab.locator('input[data-day="2"]').isDisabled());
   assert(await tab.locator('#reading-storage-status').isVisible());
   await tab.evaluate(k=>{localStorage.setItem(k,'[1]');window.dispatchEvent(new Event('pageshow'))},key);
   assert(!(await tab.locator('input[data-day="2"]').isDisabled()));
   await tab.evaluate(()=>{const original=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k==='islamglobal-quran365-v1')throw new Error('fixture storage denied');return original.call(this,k,v)}});
   await tab.locator('input[data-day="2"]').click();
   assert.equal(await tab.evaluate(k=>localStorage.getItem(k),key),'[1]');
   assert(!(await tab.locator('input[data-day="2"]').isChecked()));
   assert(await tab.locator('#reading-storage-status').isVisible());
   return {corruptDataPreserved:true,failedWriteRolledBack:true};
  }finally{await ctx.close()}
 });

 await check(engine+' Marifetullah study search preserves all 30 entries',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{const tab=await ctx.newPage();await go(tab,'/marifetullah');const q=tab.locator('#marifet-search'),cards=tab.locator('.ig-marifet article.card');assert.equal(await cards.count(),30);await q.fill('tevhid');assert(await cards.filter({visible:true}).count()>0);await q.fill('nonexistent-fixture-xyz');assert.equal(await cards.filter({visible:true}).count(),0);await tab.locator('#marifet-search-clear').click();assert.equal(await cards.filter({visible:true}).count(),30);return {entries:30};}finally{await ctx.close()}
 });
 await check(engine+' local learning export is read-only and scoped',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();await go(tab,'/privacy');
   await tab.evaluate(()=>{localStorage.setItem('islamglobal-quran365-v1','[3,1,3]');localStorage.setItem('islamglobal-library-saved-v1',JSON.stringify(['https://sunnah.com/bukhari','https://example.invalid/retired']));localStorage.setItem('unrelated-secret-fixture','must-not-export');});
   await tab.evaluate(()=>{URL.createObjectURL=b=>{window.__exportText=b.text();return 'blob:fixture'};URL.revokeObjectURL=()=>{};HTMLAnchorElement.prototype.click=function(){};});
   await tab.locator('#learning-export').click();
   const data=await tab.evaluate(async()=>JSON.parse(await window.__exportText));
   assert.deepEqual(data,{format:'islamglobal-local-learning-v1',readingDays:[1,3],librarySources:['https://sunnah.com/bukhari','https://example.invalid/retired']});
   assert.equal(await tab.evaluate(()=>localStorage.getItem('islamglobal-quran365-v1')),'[3,1,3]');
   await tab.evaluate(()=>{delete window.__exportText;localStorage.setItem('islamglobal-quran365-v1','[366]');});
   await tab.locator('#learning-export').click();
   assert.match(await tab.locator('#learning-export-status').textContent(),/değiştirilmedi/);
   assert.equal(await tab.evaluate(()=>window.__exportText===undefined),true);
   assert.equal(await tab.evaluate(()=>localStorage.getItem('islamglobal-quran365-v1')),'[366]');
   return {scopedExport:true,malformedPreserved:true};
  }finally{await ctx.close()}
 });

 await check(engine+' retain the unsaved goal on initial pageshow and refresh it on history restore',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();
   await go(tab,'/privacy');
   const goal=tab.locator('#learning-goal');
   await goal.selectOption('20');
   const state=await tab.evaluate(()=>{
    const select=document.querySelector('#learning-goal');
    const read=()=>localStorage.getItem('islamglobal-learning-goal-v1');
    const fire=persisted=>window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted}));
    const chosen=select.value;
    fire(false);
    const afterLoad=select.value;
    const notYetSaved=read();
    localStorage.setItem('islamglobal-learning-goal-v1','15');
    fire(true);
    return {chosen,afterLoad,notYetSaved,history:select.value,stored:read()};
   });
   assert.deepEqual(state,{chosen:'20',afterLoad:'20',notYetSaved:null,history:'15',stored:'15'});
   assert(await tab.evaluate(()=>[...document.querySelectorAll('link[rel=icon],link[rel=manifest]')].every(l=>new URL(l.href).origin===location.origin)));
   return {width,preservedSelection:true,explicitSaveOnly:true,historySync:true};
  }finally{await ctx.close()}
 });
 await check(engine+' local daily goal persists and is explicitly exported or cleared',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();await go(tab,'/privacy');
   const key='islamglobal-learning-goal-v1';
   assert.equal(await tab.evaluate(k=>localStorage.getItem(k),key),null);
   await tab.locator('#learning-goal').selectOption('20');await tab.locator('#learning-goal-save').click();
   assert.equal(await tab.evaluate(k=>localStorage.getItem(k),key),'20');
   await tab.reload();assert.equal(await tab.locator('#learning-goal').inputValue(),'20');
   await tab.evaluate(()=>{URL.createObjectURL=b=>{window.__exportText=b.text();return 'blob:goal-fixture'};URL.revokeObjectURL=()=>{};HTMLAnchorElement.prototype.click=function(){};});
   await tab.locator('#learning-export').click();assert.equal(await tab.evaluate(async()=>JSON.parse(await window.__exportText).dailyGoalMinutes),20);
   await tab.locator('#learning-goal-clear').click();assert.equal(await tab.evaluate(k=>localStorage.getItem(k),key),null);
   await tab.locator('#learning-export').click();assert.equal(await tab.evaluate(async()=>Object.hasOwn(JSON.parse(await window.__exportText),'dailyGoalMinutes')),false);
   await tab.evaluate(k=>{delete window.__exportText;localStorage.setItem(k,'999')},key);
   await tab.locator('#learning-export').click();
   assert.match(await tab.locator('#learning-export-status').textContent(),/değiştirilmedi/);
   assert.equal(await tab.evaluate(k=>localStorage.getItem(k),key),'999');
   return {localGoal:true,explicitClear:true,malformedPreserved:true};
  }finally{await ctx.close()}
 });

 await check(engine+' local learning erasure requires confirmation and preserves other keys',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();await go(tab,'/privacy');
   const keys=['islamglobal-quran365-v1','islamglobal-library-saved-v1','islamglobal-learning-goal-v1'];
   await tab.evaluate(keys=>{for(const k of keys)localStorage.setItem(k,'20');localStorage.setItem('unrelated-fixture','keep')},keys);
   tab.once('dialog',d=>d.dismiss());await tab.locator('#learning-erase').click();
   assert.deepEqual(await tab.evaluate(keys=>keys.map(k=>localStorage.getItem(k)),keys),['20','20','20']);
   tab.once('dialog',d=>d.accept());await tab.locator('#learning-erase').click();
   assert.deepEqual(await tab.evaluate(keys=>keys.map(k=>localStorage.getItem(k)),keys),[null,null,null]);
   assert.equal(await tab.evaluate(()=>localStorage.getItem('unrelated-fixture')),'keep');
   assert.match(await tab.locator('#learning-erase-status').textContent(),/temizlendi/);
   await tab.evaluate(keys=>{for(const k of keys)localStorage.setItem(k,'20');const remove=Storage.prototype.removeItem;Storage.prototype.removeItem=function(k){if(k===keys[1])throw Error('fixture');return remove.call(this,k)}},keys);
   tab.once('dialog',d=>d.accept());await tab.locator('#learning-erase').click();
   assert.match(await tab.locator('#learning-erase-status').textContent(),/doğrulanamadı/);
   assert.deepEqual(await tab.evaluate(keys=>keys.map(k=>localStorage.getItem(k)),keys),[null,'20',null]);
   return {cancellation:true,scopedErase:true,partialFailureReported:true};
  }finally{await ctx.close()}
 });

 await check(engine+' library reset cancellation preserves saved resources',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{const tab=await ctx.newPage();await go(tab,'/library');await tab.locator('#library-catalog li button').first().click();const key='islamglobal-library-saved-v1',before=await tab.evaluate(k=>localStorage.getItem(k),key);assert(before);tab.once('dialog',d=>d.dismiss());await tab.locator('#library-reset').click();assert.equal(await tab.evaluate(k=>localStorage.getItem(k),key),before);return {preserved:true};}finally{await ctx.close()}
 });
 await check(engine+' malformed navigation data stays in static fallback',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{const tab=await ctx.newPage();for(const rows of [[...locales.slice(0,-1),locales[0]],[...locales.slice(0,-1),{...locales.at(-1),review:'approved'}],[...locales.slice(0,-1),{...locales.at(-1),name:'x\u202ey'}],[...locales.slice(0,-1),{...locales.at(-1),labels:{...locales.at(-1).labels,home:'x'.repeat(1201)}}],[...locales.slice(0,-1),{...locales.at(-1),labels:{...locales.at(-1).labels,home:'x\u0085y'}}]]){await tab.route('**/locales/navigation.json',r=>r.fulfill({json:{locales:rows}}));await go(tab,'/locale?lang=ar');await tab.waitForFunction(()=>document.getElementById('locale-status').textContent.includes('Reload to retry'));assert(await tab.locator('#locale-picker').isDisabled());assert.equal(await tab.locator('html').getAttribute('lang'),'en');await tab.unroute('**/locales/navigation.json')}return {invalidCatalogs:5};}finally{await ctx.close()}
 });

 await check(engine+' local library list and storage recovery',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();await go(tab,'/library');
   const key='islamglobal-library-saved-v1',rows=tab.locator('#library-catalog li'),buttons=rows.locator('button'),total=await rows.count();
   assert(total>=44);assert.equal(await buttons.count(),total);
   await buttons.first().click();assert.equal(await buttons.first().getAttribute('aria-pressed'),'true');
   assert.deepEqual(await tab.evaluate(k=>JSON.parse(localStorage.getItem(k)),key),['https://sunnah.com/bukhari']);
   await tab.reload();assert.equal(await buttons.first().getAttribute('aria-pressed'),'true');
   await tab.locator('#library-saved-only').check();assert.equal(await tab.locator('#library-catalog li:visible').count(),1);
   await tab.locator('#library-query').fill('nonexistent-source-test');assert.equal(await tab.locator('#library-catalog li:visible').count(),0);
   await tab.locator('#library-clear').click();assert.equal(await tab.locator('#library-catalog li:visible').count(),1);
   tab.once('dialog',d=>d.accept());await tab.locator('#library-reset').click();assert.equal(await tab.evaluate(k=>localStorage.getItem(k),key),null);
   assert.equal(await tab.locator('#library-catalog li:visible').count(),total);
   await tab.evaluate(k=>localStorage.setItem(k,'invalid JSON'),key);await tab.reload();assert(await buttons.first().isDisabled());
   assert.equal(await tab.locator('#library-catalog li:visible').count(),total);
   tab.once('dialog',d=>d.accept());await tab.locator('#library-reset').click();assert(!(await buttons.first().isDisabled()));
   await tab.locator('#library-query').fill('البخاري');assert(await tab.locator('#library-catalog li:visible').count()>=1);
   return {total,localOnly:true,recovery:true};
  }finally{await ctx.close()}
 });


 await check(engine+' library toggles preserve retired catalogue records',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();await go(tab,'/library');
   const key='islamglobal-library-saved-v1',retired='https://example.invalid/retired-source',current='https://sunnah.com/bukhari';
   await tab.evaluate(({key,retired})=>localStorage.setItem(key,JSON.stringify([retired])),{key,retired});await tab.reload();
   assert.match(await tab.locator('#library-saved-status').textContent(),/0 kaynak.*1 eski katalog kaydı/);
   const button=tab.locator('#library-catalog li button').first();await button.click();
   assert.deepEqual(await tab.evaluate(k=>JSON.parse(localStorage.getItem(k)),key),[retired,current]);
   await tab.locator('#library-saved-only').check();assert.equal(await tab.locator('#library-catalog li:visible').count(),1);
   await button.click();assert.deepEqual(await tab.evaluate(k=>JSON.parse(localStorage.getItem(k)),key),[retired]);
   tab.once('dialog',d=>d.accept());await tab.locator('#library-reset').click();assert.equal(await tab.evaluate(k=>localStorage.getItem(k),key),null);
   return {retiredRecordPreserved:true,explicitReset:true};
  }finally{await ctx.close()}
 });

 await check(engine+' library stale tab preserves sequential writes and rejects invalid storage',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const a=await ctx.newPage(),b=await ctx.newPage();
   // Model a delayed storage notification without relying on cross-tab event timing.
   await b.addInitScript(()=>window.addEventListener('storage',e=>e.stopImmediatePropagation(),true));
   await go(a,'/library');await go(b,'/library');
   const key='islamglobal-library-saved-v1',buttons=p=>p.locator('#library-catalog li button');
   const links=await a.locator('#library-catalog li a[href]').evaluateAll(nodes=>nodes.map(n=>n.getAttribute('href')).filter(x=>x.startsWith('https://')).slice(0,2));
   assert.equal(new Set(links).size,2);
   await buttons(a).nth(0).click();
   await buttons(b).nth(1).click();
   assert.deepEqual(await b.evaluate(k=>JSON.parse(localStorage.getItem(k)).sort(),key),links.slice().sort());
   await b.evaluate(()=>window.dispatchEvent(new Event('pageshow')));
   assert.equal(await buttons(b).nth(0).getAttribute('aria-pressed'),'true');
   await a.evaluate(k=>localStorage.setItem(k,'invalid JSON'),key);
   await buttons(b).nth(1).click();
   assert.equal(await b.evaluate(k=>localStorage.getItem(k),key),'invalid JSON');
   assert(await buttons(b).nth(1).isDisabled());
   for(const i of [0,1]){
    assert.equal(await buttons(b).nth(i).getAttribute('aria-pressed'),'false');
    assert.equal(await buttons(b).nth(i).textContent(),'Liste kullanılamıyor');
   }
   await b.evaluate(([k,url])=>{localStorage.setItem(k,JSON.stringify([url]));window.dispatchEvent(new Event('pageshow'))},[key,links[1]]);
   assert.equal(await buttons(b).nth(0).getAttribute('aria-pressed'),'false');
   assert.equal(await buttons(b).nth(1).getAttribute('aria-pressed'),'true');
   assert(await buttons(b).nth(1).isEnabled());
   return {sequentialWrites:true,corruptStoragePreserved:true,staleSelectionCleared:true,localOnly:true};
  }finally{await ctx.close()}
 });

 await check(engine+' self-contained English locale routes and research search',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();await go(tab,'/en');
   const choices=tab.locator('.ig-language a[lang]');assert.equal(await choices.count(),33);
   for(const a of await choices.all()){const lang=await a.getAttribute('lang');assert.equal(await a.getAttribute('href'),lang==='tr'?'/':lang==='en'?'/en':'/locale?lang='+lang);}
   await go(tab,'/research');const q=tab.locator('#research-search'),rows=tab.locator('[data-research-item]');
   assert(!(await q.isDisabled()));const n=await rows.count();assert(n>0);
   assert.equal(await tab.locator('#research-count').textContent(),n+' / '+n+' konu veya kaynak kaydı');
   await q.fill('tevhİd');assert(await tab.locator('[data-research-item]:visible').count()>0);
   await q.fill('not-an-existing-research-record-123456');assert.equal(await tab.locator('[data-research-item]:visible').count(),0);
   await q.fill('');assert.equal(await tab.locator('[data-research-item]:visible').count(),n);
   const group=tab.locator('[data-research-group]').first(),heading=await group.locator('h2').textContent(),groupCount=await group.locator('[data-research-item]').count();
   await q.fill(heading);assert.equal(await group.locator('[data-research-item]:visible').count(),groupCount);
   await tab.locator('#research-clear').click();assert.equal(await tab.locator('[data-research-item]:visible').count(),n);assert.equal(await q.inputValue(),'');
   return {localeChoices:33,researchRecords:n,localScript:true};
  }finally{await ctx.close()}
 });

 await check(engine+' Quran index thirty-three language routes',async()=>{for(const [lang,path,dir] of [['tr','/kuran','ltr'],['en','/kuran-en','ltr'],['es','/kuran-es','ltr'],['ar','/kuran-ar','rtl'],['fr','/kuran-fr','ltr'],['de','/kuran-de','ltr'],['pt','/kuran-pt','ltr'],['ru','/kuran-ru','ltr'],['zh-Hans','/kuran-zh-Hans','ltr'],['zh-Hant','/kuran-zh-Hant','ltr'],['hi','/kuran-hi','ltr'],['bn','/kuran-bn','ltr'],['ur','/kuran-ur','rtl'],['id','/kuran-id','ltr'],['ms','/kuran-ms','ltr'],['fil','/kuran-fil','ltr'],['ja','/kuran-ja','ltr'],['ko','/kuran-ko','ltr'],['it','/kuran-it','ltr'],['nl','/kuran-nl','ltr'],['pl','/kuran-pl','ltr'],['fa','/kuran-fa','rtl'],['sw','/kuran-sw','ltr'],['vi','/kuran-vi','ltr'],['th','/kuran-th','ltr'],['ta','/kuran-ta','ltr'],['te','/kuran-te','ltr'],['pa','/kuran-pa','ltr'],['ha','/kuran-ha','ltr'],['am','/kuran-am','ltr'],['so','/kuran-so','ltr'],['uz','/kuran-uz','ltr'],['uk','/kuran-uk','ltr']]){await go(page,path);assert.equal(await page.locator('html').getAttribute('lang'),lang);assert.equal(await page.locator('html').evaluate(n=>getComputedStyle(n).direction),dir);assert.equal(await page.locator('[data-filter]').count(),114);assert.equal(await page.locator('[data-filter] > h2').count(),114);assert.equal(await page.locator('.ig-language a[lang]').count(),33);await page.locator('.skip').focus();await page.keyboard.press('Enter');assert.equal(await page.locator('main').evaluate(n=>document.activeElement===n),true);await page.locator('#filter').fill(({ar:'٢',fa:'۲',ur:'۲',hi:'२',bn:'২',pa:'੨',ta:'௨',te:'౨',th:'๒',ja:'２','zh-Hans':'２','zh-Hant':'２'})[lang]||'2');assert.equal(await page.locator('[data-filter]:visible').count(),1);assert.equal(await page.locator('[data-filter]:visible a').getAttribute('href'),'https://quran.com/2');assert.match(await page.locator('#filter-status').textContent(),/1 \/ 114/);assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));await page.locator('#filter').fill('');assert.equal(await page.locator('[data-filter]:visible').count(),114);}return {interfaceLocales:33,sourceLinks:114};});
 await check(engine+' Quran reference and locale transfer',async()=>{await go(page,'/kuran-ar');await page.locator('#read-reference').fill('٢:٢٥٥');await page.locator('#read-reference').press('Enter');assert.equal(await page.locator('#read-source-link').getAttribute('href'),'https://quran.com/2/255');const es=await page.locator('.ig-language a[lang="es"]').getAttribute('href');assert.match(es,/#verse=2%3A255$/);await page.goto(es);assert.equal(await page.locator('#read-reference').inputValue(),'2:255');await page.locator('#read-reference').fill('114:7');await page.locator('#read-reference').press('Enter');assert.equal(await page.locator('#read-reference').getAttribute('aria-invalid'),'true');assert.equal(await page.locator('#read-source-link').isHidden(),true);return {preserved:'2:255',invalid:'114:7'}});
 await check(engine+' transparent language routes and localized reading-plan labels',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();await go(tab,'/locale?lang=tr');await tab.waitForFunction(()=>!document.getElementById('locale-picker').disabled);
   const plans=new Set(locales.map(v=>v.code));
   for(const locale of locales){
    await tab.locator('#locale-picker').selectOption(locale.code);
    const target=plans.has(locale.code)?locale.code:'tr';
    const link=tab.locator('#locale-plan');
    assert.equal(await link.getAttribute('href'),target==='tr'?'/365-okuma':'/365-okuma-'+target);
    assert.equal(await link.getAttribute('hreflang'),target);
    assert.equal(await link.textContent(),locale.labels.plan+(target===locale.code?'':' · '+locale.labels.fallback));
    for(const id of ['locale-home','locale-academy','locale-sources']){
     const item=tab.locator('#'+id),lang=await item.getAttribute('hreflang');
     assert.equal(lang,id==='locale-sources'||locale.code!=='en'?'tr':'en');
     assert.equal(await item.textContent(),locale.labels[id.slice(7)]+(lang===locale.code?'':' · '+locale.labels.fallback));
    }
    assert.equal(await tab.locator('a.skip').textContent(),locale.labels.skip);
   }
   return {locales:locales.length,dedicatedReadingPlanLocales:plans.size,scope:'Draft interface strings; not lesson translation or scholarly approval'};
  }finally{await ctx.close()}
 });
 await check(engine+' locale RTL and 33 switches',async()=>{await go(page,'/locale?lang=ar');await page.waitForFunction(()=>document.documentElement.lang==='ar'&&document.querySelector('#locale-picker')?.value==='ar');for(const locale of locales){await page.locator('#locale-picker').selectOption(locale.code);assert.equal(await page.locator('html').getAttribute('dir'),locale.direction);assert.equal(await page.locator('#locale-quran-title').textContent(),locale.labels.quran);assert.equal(await page.locator('#locale-scope').textContent(),locale.labels.scope);assert.equal(await page.locator('#locale-status').textContent(),locale.labels.review);assert.equal(await page.locator('#locale-scope').getAttribute('lang'),locale.code);const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1);assert(!overflow,locale.code+' horizontal overflow')}return {languages:33,rtl:['ar','fa','ur']}});
 await check(engine+' language directory opens correct Quran indexes',async()=>{
  const cases=[['es','/kuran-es','ltr','2:255'],['ar','/kuran-ar','rtl','٢:٢٥٥'],['en','/kuran-en','ltr','2:255'],['tr','/kuran','ltr','2:255'],['fr','/kuran-fr','ltr','2:255'],['de','/kuran-de','ltr','2:255'],['pt','/kuran-pt','ltr','2:255'],['ru','/kuran-ru','ltr','2:255'],['zh-Hans','/kuran-zh-Hans','ltr','2:255'],['zh-Hant','/kuran-zh-Hant','ltr','2:255'],['hi','/kuran-hi','ltr','2:255'],['bn','/kuran-bn','ltr','2:255'],['ur','/kuran-ur','rtl','۲:۲۵۵'],['id','/kuran-id','ltr','2:255'],['ms','/kuran-ms','ltr','2:255'],['fil','/kuran-fil','ltr','2:255'],['ja','/kuran-ja','ltr','2:255'],['ko','/kuran-ko','ltr','2:255'],['it','/kuran-it','ltr','2:255'],['nl','/kuran-nl','ltr','2:255'],['pl','/kuran-pl','ltr','2:255'],['fa','/kuran-fa','rtl','۲:۲۵۵'],['sw','/kuran-sw','ltr','2:255'],['vi','/kuran-vi','ltr','2:255'],['th','/kuran-th','ltr','2:255'],['ta','/kuran-ta','ltr','2:255'],['te','/kuran-te','ltr','2:255'],['pa','/kuran-pa','ltr','2:255'],['ha','/kuran-ha','ltr','2:255'],['am','/kuran-am','ltr','2:255'],['so','/kuran-so','ltr','2:255'],['uz','/kuran-uz','ltr','2:255'],['uk','/kuran-uk','ltr','2:255']];
  // Each locale journey starts as a first-time visitor. Keep go() strict:
  // a cached 304 from a previous journey is not a new 2xx route check.
  for(const [code,path,dir,input] of cases){
   const journeyContext=await browser.newContext(contextOptions);
   try {
   const page=await journeyContext.newPage();
   await go(page,'/languages');
   const link=page.locator('main a[href="/locale?lang='+code+'"]').first();
   if(await link.count()) await link.click();
   else {
    assert(['tr','en'].includes(code),'Missing directory link for '+code);
    await go(page,'/locale?lang='+code);
   }
   await page.waitForFunction(lang=>document.documentElement.lang===lang&&!document.getElementById('locale-picker').disabled,code);
   assert(await page.locator('#locale-quran-language').isHidden());
   await page.locator('#locale-quran').click();
   assert.equal(new URL(page.url()).pathname,path);
   assert.equal(await page.locator('html').getAttribute('lang'),code);
   assert.equal(await page.locator('html').getAttribute('dir')||'ltr',dir);
   await page.locator('#read-reference').fill(input);
   await page.locator('#read-reference').press('Enter');
   assert.equal(await page.locator('#read-source-link').getAttribute('href'),'https://quran.com/2/255');
   } finally { await journeyContext.close(); }
  }
  // All registered languages now have a dedicated index. Unknown locale still falls back to English.
  await go(page,'/locale?lang=zz');
  await page.waitForFunction(()=>document.documentElement.lang==='en'&&!document.getElementById('locale-picker').disabled);
  assert.equal(await page.locator('#locale-quran').getAttribute('href'),'/kuran-en');
  assert(await page.locator('#locale-quran-language').isHidden());
  return {localizedJourneys:33,unknownLocaleFallback:'en'};
 });
 await check(engine+' locale unavailable fallback',async()=>{const pattern='**/locales/navigation.json';await page.route(pattern,r=>r.abort());try{await go(page,'/locale?lang=ar');await page.waitForFunction(()=>document.getElementById('locale-status')?.textContent.includes('Reload to retry'));assert.equal(await page.locator('#locale-picker').inputValue(),'en');assert.equal(await page.locator('#locale-picker').isDisabled(),true);assert.equal(await page.locator('html').getAttribute('lang'),'en');assert.equal(await page.locator('#locale-quran-title').textContent(),'Quran');assert.equal(await page.locator('#locale-quran').getAttribute('href'),'/kuran');}finally{await page.unroute(pattern)}await page.reload();await page.waitForFunction(()=>document.documentElement.lang==='ar'&&!document.getElementById('locale-picker').disabled);return {failure:'English fallback',recovered:'Arabic navigation'}});

 await check(engine+' thirty-two localized listening routes',async()=>{
  for(const [code,dir,edition] of [['fr','ltr','french_rashid'],['pt','ltr','portuguese_nasr'],['fa','rtl','persian_ih'],['nl','ltr','dutch_center'],["vi","ltr","vietnamese_rwwad"],["so","ltr","somali_yacob"],["fil","ltr","tagalog_rwwad"],["ta","ltr","tamil_omar_brief"],["de","ltr","english_rwwad"],["ru","ltr","english_rwwad"],["id","ltr","english_rwwad"],["ms","ltr","english_rwwad"],["ur","rtl","english_rwwad"],["hi","ltr","english_rwwad"],["bn","ltr","english_rwwad"],["zh-Hans","ltr","chinese_suliman"],["zh-Hant","ltr","chinese_suliman"],["ja","ltr","english_rwwad"],["ko","ltr","english_rwwad"],["en","ltr","english_rwwad"],["es","ltr","english_rwwad"],["ar","rtl","english_rwwad"],["it","ltr","english_rwwad"],["pl","ltr","english_rwwad"],["uk","ltr","english_rwwad"],["sw","ltr","english_rwwad"],["th","ltr","english_rwwad"],["te","ltr","english_rwwad"],["pa","ltr","english_rwwad"],["ha","ltr","english_rwwad"],["am","ltr","english_rwwad"],["uz","ltr","english_rwwad"]]){
   const audioContext=await browser.newContext(contextOptions);
   try{
    const tab=await audioContext.newPage();
    await tab.route('https://d.quranenc.com/**',r=>r.abort());
    await go(tab,'/locale?lang='+code);
    await tab.waitForFunction(c=>document.documentElement.lang===c&&!document.getElementById('locale-picker').disabled,code);
    assert.equal(await tab.locator('#locale-listen').getAttribute('href'),'/dinle-'+code);
    await tab.locator('#locale-listen').click();
    assert.equal(await tab.locator('html').getAttribute('lang'),code);
    assert.equal(await tab.locator('html').evaluate(n=>getComputedStyle(n).direction),dir);
    assert.equal(await tab.locator('#edition').inputValue(),edition);
    assert.equal(await tab.locator('#audio').getAttribute('src'),null,code+' must wait for Play');
    assert.equal(await tab.locator('#ig-space,#ig-bearing,#ig-center').count(),0);
    assert.equal(await tab.locator('#audio').getAttribute('crossorigin'),null);
    assert(await tab.locator('#audio').evaluate(a=>!a.igAlternate&&a.playbackRate===1),code+' original playback');
    assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),code+' original audio layout');
    // Navigation can return before the deferred academy.js initializes the player.
    // Wait for the exact source, not for playback or a weaker non-null condition.
    await tab.waitForFunction(expected=>document.getElementById('audio')?.dataset.selectedSrc==='https://d.quranenc.com/data/audio/'+expected+'/001001.mp3',edition,{timeout:10000}).catch(e=>{throw new Error(code+' initial listening route failed: '+e.message)});
    assert.equal(await tab.locator('#audio').getAttribute('src'),null,code+' no autoplay after initialization');
    assert.equal(await tab.locator('#audio').getAttribute('data-selected-src'),'https://d.quranenc.com/data/audio/'+edition+'/001001.mp3');
    assert.equal(await tab.locator('#edition option').count(),13);
    for(const key of ['chinese_suliman','assamese_rafeeq']){
     await tab.locator('#edition').selectOption(key);
     assert.equal(await tab.locator('#audio').getAttribute('src'),null);
     await tab.waitForFunction(expected=>document.getElementById('audio')?.dataset.selectedSrc==='https://d.quranenc.com/data/audio/'+expected+'/001001.mp3',key,{timeout:10000}).catch(e=>{throw new Error(code+' listening edition '+key+' failed: '+e.message)});
     assert.equal(await tab.locator('#audio').getAttribute('src'),null,code+' no autoplay after edition switch');
     assert.equal(await tab.locator('#audio').getAttribute('data-selected-src'),'https://d.quranenc.com/data/audio/'+key+'/001001.mp3');
     assert.equal(await tab.locator('#audio-source').getAttribute('href'),'https://d.quranenc.com/data/audio/'+key+'/index.html');
    }
    await tab.locator('#edition').selectOption(edition);
    assert.equal(await tab.locator('.ig-language a[lang]').count(),33);
    assert.equal(await tab.locator('meta[name="robots"]').getAttribute('content'),'noindex,follow');
    await tab.locator('.skip').focus();
    assert.equal(await tab.locator('.skip').evaluate(n=>document.activeElement===n),true,code+' skip link focus');
    await tab.keyboard.press('Enter');
    // Fragment navigation can complete after key dispatch. Require actual main focus,
    // not a URL/hash alone; preserve the gate and identify the failing locale.
    await tab.waitForFunction(()=>document.activeElement===document.querySelector('main'),null,{timeout:3000}).catch(e=>{throw new Error(code+' skip-to-main focus did not settle: '+e.message)});
    assert.equal(await tab.locator('main').evaluate(n=>document.activeElement===n),true,code+' main focus');
    await tab.locator('#ayah').fill('8');await tab.locator('#ayah').press('Tab');
    const msg=tab.locator('#audio-msg');await tab.waitForFunction(()=>document.getElementById('audio-msg').textContent===document.getElementById('audio-msg').dataset.invalid);
    assert.equal(await tab.locator('#audio').getAttribute('src'),null);
    assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   } finally {await audioContext.close()}
  }
  return {locales:32,media:'network blocked for deterministic UI validation; no playback claim'};
 });

 await check(engine+' English academy translated topic search',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const page=await ctx.newPage();await go(page,'/locale?lang=en');
   await page.waitForFunction(()=>!document.getElementById('locale-picker').disabled);
   assert.equal(await page.locator('#locale-academy').getAttribute('href'),'/akademi-en');
   await page.locator('#locale-academy').click();
   assert.equal(await page.locator('html').getAttribute('lang'),'en');
   assert.equal(await page.locator('.area').count(),44);
   assert.equal(await page.locator('.area ol li').count(),418);
   await page.waitForFunction(()=>!document.getElementById('search').disabled&&typeof document.getElementById('search').oninput==='function');
   await page.locator('#search').fill('inheritance');
   const inheritance=page.locator('#a33 li').filter({hasText:'33.6 · Inheritance'});
   await inheritance.waitFor({state:'visible'});
   assert(await inheritance.isVisible());
   assert(await page.locator('#a33').evaluate(n=>n.open));
   assert(await page.locator('.area ol li:visible').count()<418);
   assert((await page.locator('#results').textContent()).includes('topic headings shown.'));
   await page.locator('#search').fill('zzzz-no-such-topic');await page.locator('#ig-no-results').waitFor({state:'visible'});assert.equal(await page.locator('.area:visible').count(),0);
   await page.locator('#ig-clear-search').click();await page.locator('#ig-no-results').waitFor({state:'hidden'});assert.equal(await page.locator('.area').evaluateAll(nodes=>nodes.filter(n=>!n.hidden).length),44);
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await page.setViewportSize({width:mobile?(width===390?390:768):1440,height});
   await go(page,'/akademi-en?q=inheritance&keep=1#a33');
   assert.equal(await page.locator('#search').inputValue(),'inheritance');
   await page.locator('#ig-clear-search').press('Enter');
   assert.equal(new URL(page.url()).search,'?keep=1');
   await expectFragment(page,'#a33');
   assert.equal(await page.evaluate(()=>document.activeElement.id),'search');
   await page.reload({waitUntil:'domcontentloaded'});
   assert.equal(await page.locator('#search').inputValue(),'');
   await page.locator('#search').fill('local-only');
   assert.equal(new URL(page.url()).search,'?keep=1');
   await page.locator('#ig-clear-search').click();
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
  }finally{await ctx.close()}
  return {areas:44,topics:418,scope:'draft translated catalog'};
 });

 await check(engine+' localized reading plans share local progress',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();await go(tab,'/kuran-en');
   await tab.locator('a[href="/365-okuma-en"]').first().click();
   await tab.locator('input[data-day="1"]').check();
   assert((await tab.locator('#progress').textContent()).includes('1 / 365 days marked'));
   for(const [code,dir,word] of [['es','ltr','días marcados'],['ar','rtl','تم تحديد'],['fr','ltr','jours cochés'],['de','ltr','Tage markiert'],['pt','ltr','dias assinalados'],["ru","ltr","дней отмечено"],["zh-Hans","ltr","天已标记"],["zh-Hant","ltr","天已標記"],["hi","ltr","दिन चिह्नित"],["bn","ltr","দিন চিহ্নিত"],["ur","rtl","دن نشان زد"],["id","ltr","hari ditandai"],["ms","ltr","hari ditanda"],["fil","ltr","araw na minarkahan"],["ja","ltr","日分を記録済み"],["ko","ltr","일 기록됨"],["it","ltr","giorni contrassegnati"]]){
    await go(tab,'/365-okuma-'+code);
    assert.equal(await tab.locator('html').getAttribute('lang'),code);
    assert.equal(await tab.locator('html').evaluate(n=>getComputedStyle(n).direction),dir);
    assert.equal(await tab.locator('input[data-day]').count(),365);
    assert(await tab.locator('input[data-day="1"]').isChecked());
    assert((await tab.locator('#progress').textContent()).includes(word));
    await tab.locator('#reading-next').click();
    assert(await tab.locator('.day').filter({has:tab.locator('input[data-day="2"]')}).evaluate(n=>document.activeElement===n));
    assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   }
   return {languages:18,days:365,localProgress:true};
  }finally{await ctx.close()}
 });
 await check(engine+' reading progress sync across simultaneous language tabs',async()=>{
   const ctx=await browser.newContext(contextOptions);
   try{
    const tr=await ctx.newPage(),en=await ctx.newPage();
    await go(tr,'/365-okuma');await go(en,'/365-okuma-en');
    const day=(page,n)=>page.locator('input[data-day="'+n+'"]');
    const waitDay=(page,n,checked)=>page.waitForFunction(({n,checked})=>document.querySelector('input[data-day="'+n+'"]').checked===checked,{n,checked});
    await day(tr,1).check();await waitDay(en,1,true);
    await day(en,2).check();await waitDay(tr,2,true);
    assert(await day(tr,1).isChecked());assert(await day(en,1).isChecked());
    await day(tr,1).uncheck();await waitDay(en,1,false);
    assert(await day(en,2).isChecked());
    en.once('dialog',d=>d.accept());await en.locator('#reset').click();
    await waitDay(tr,2,false);assert(!(await day(tr,1).isChecked()));
    assert.equal(await tr.evaluate(()=>localStorage.getItem('islamglobal-quran365-v1')),null);
    return {scope:'Same-origin tabs, sequential edits and reset; no cross-device sync'};
   }finally{await ctx.close()}
  });
  await check(engine+' fourteen added reading languages preserve progress and exact links',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();await go(tab,'/365-okuma');
   await tab.evaluate(()=>localStorage.setItem('islamglobal-quran365-v1','[1]'));
   const extra=JSON.parse(fs.readFileSync('site/locales/reading-extra.json','utf8'));
   const plan=JSON.parse(fs.readFileSync('site/365-okuma.json','utf8'));
   const urls=plan.flatMap(d=>d.parts.map(p=>p.url));
   for(const [code,values] of Object.entries(extra.locales)){
    await go(tab,'/365-okuma-'+code);
    assert.equal(await tab.locator('html').getAttribute('lang'),code);
    assert.equal(await tab.locator('html').getAttribute('dir'),code==='fa'?'rtl':'ltr');
    assert.equal(await tab.locator('input[data-day]').count(),365);
    assert(await tab.locator('input[data-day="1"]').isChecked());
    assert.equal(await tab.locator('#progress').textContent(),values[extra.keys.indexOf('progress')].replace('{n}','1'));
    assert.deepEqual(await tab.locator('.day a').evaluateAll(nodes=>nodes.map(n=>n.getAttribute('href'))),urls);
    await tab.locator('#reading-next').click();
    assert(await tab.locator('.day').filter({has:tab.locator('input[data-day="2"]')}).evaluate(n=>document.activeElement===n));
    assert(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   }
   return {languages:14,days:365,sourceLinks:urls.length,localProgress:true,review:'pending'};
  }finally{await ctx.close()}
 });
 await check(engine+' library search by source host',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{const tab=await ctx.newPage();await go(tab,'/library');const list=tab.locator('#library-catalog li');const expected=await list.evaluateAll(rows=>rows.filter(r=>{try{return new URL(r.querySelector('a[href]').getAttribute('href')).hostname==='sunnah.com'}catch{return false}}).length);assert(expected>0);await tab.locator('#library-query').fill('sunnah.com');assert.equal(await list.filter({visible:true}).count(),expected);await tab.locator('#library-clear').click();assert.equal(await list.filter({visible:true}).count(),await list.count());return {expected};}finally{await ctx.close()}
 });

 await check(engine+' library search Turkish Arabic and no-result recovery',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();await go(tab,'/library');
   const list=tab.locator('#library-catalog li'),query=tab.locator('#library-query'),status=tab.locator('#library-count');
   assert.equal(await list.count(),71);assert.equal(await list.filter({visible:true}).count(),71);
   await query.fill('ibn kesir');assert.equal(await list.filter({visible:true}).count(),1);
   assert.match(await list.filter({visible:true}).first().textContent(),/Tefsîrü/);
   await query.fill('إحياء علوم الدين');assert.equal(await list.filter({visible:true}).count(),1);
   await query.fill('no-record-123456789');assert.equal(await list.filter({visible:true}).count(),0);
   assert.match(await status.textContent(),/0 \/ 71/);
   await tab.locator('#library-clear').click();assert.equal(await list.filter({visible:true}).count(),71);
   const institutions=tab.locator('#library-catalog li[data-source-kind="institutional-reference"]');
   assert.equal(await institutions.count(),10);
   assert.deepEqual(await institutions.locator('a').evaluateAll(nodes=>nodes.map(n=>n.getAttribute('href'))),["https://kurul.diyanet.gov.tr/","https://awqatsalah.diyanet.gov.tr/","https://namazvakitleri.diyanet.gov.tr/","https://dijital.diyanet.gov.tr/","https://ekutuphane.diyanet.gov.tr/","https://islamansiklopedisi.org.tr/","https://www.isam.org.tr/kutuphane/veri-tabanlari-hakkinda","https://www.isamveri.org/tanitim.php","https://kuran.diyanet.gov.tr/Kutuphane","https://kuran.diyanet.gov.tr/dijital"]);
   await query.fill('awqatsalah.diyanet.gov.tr');assert.equal(await list.filter({visible:true}).count(),1);
   assert.match(await list.filter({visible:true}).textContent(),/Entegrasyon etkin değil/);
   await tab.locator('#library-clear').click();
   assert.equal(await query.evaluate(n=>document.activeElement===n),true);
   return {catalogueLinks:71,search:'Turkish and Arabic',review:'bibliography and external manuscript links only'};
  }finally{await ctx.close()}
 });
 await check(engine+' next unread actual scroll and focus',async()=>{
  // A fresh context isolates this check from prior navigations and route interception.
  // WebKit may expose a cached HTTP 304 on a repeated navigation; keep go() strict.
  const readingContext=await browser.newContext(contextOptions);
  try{const page=await readingContext.newPage();await go(page,'/365-okuma');await page.evaluate(()=>localStorage.setItem('islamglobal-quran365-v1',JSON.stringify(Array.from({length:30},(_,i)=>i+1))));await page.reload();await page.locator('#reading-next').click();const target=page.locator('.day').filter({has:page.locator('input[data-day="31"]')});await target.waitFor({state:'visible'});assert.equal(await target.evaluate(n=>document.activeElement===n),true);const bounds=await target.boundingBox();assert(bounds&&bounds.y>=0&&bounds.y<height,JSON.stringify(bounds));assert.match(await page.locator('#reading-target-status').textContent(),/31/);assert.equal(await page.locator('input[data-day="31"]').isChecked(),false);return {target:31,bounds};}finally{await readingContext.close()}
 });
 if(engine==='chromium-desktop'){
 await check('locale keyboard and accessibility',async()=>{await go(page,'/locale?lang=ar');await page.waitForFunction(()=>document.documentElement.lang==='ar'&&document.querySelector('#locale-picker')?.value==='ar');await page.locator('.skip').focus();await page.keyboard.press('Enter');assert.equal(await page.locator('main').evaluate(n=>document.activeElement===n),true);await page.evaluate(axe.source);const result=await page.evaluate(async()=>await window.axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}}));assert.equal(result.violations.length,0,JSON.stringify(result.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)}))));return {passes:result.passes.length,incomplete:result.incomplete.length}});
 // An external public example is informational only. This is separate from the pass count.
 if(process.env.GITHUB_ACTIONS==='true'){
  // Optional preview check only. Never send credentials, store bodies or follow redirects.
  if(process.env.GITHUB_HEAD_REF==='gw-040-flagship-design-v3'){
   const address='https://5c2eae3c.islamglobal.pages.dev';
   const evidence=await Promise.all(['/','/akademi','/ders-katalogu.json','/bilim-dersleri.html'].map(async path=>{
    try{
     const r=await fetch(address+path,{redirect:'manual',credentials:'omit',signal:AbortSignal.timeout(8500)});
     const ok=r.status===401&&/^Basic /i.test(r.headers.get('www-authenticate')||'')&&/no-store/.test(r.headers.get('cache-control')||'')&&/noindex/.test(r.headers.get('x-robots-tag')||'');
     await r.body?.cancel();
     return {path,http:r.status,deniedAndUncached:ok};
    }catch{return {path,unavailable:true}}
   }));
   console.log('IG_MENU_OBSERVATION '+JSON.stringify(evidence));
  }
  const publicContext=await browser.newContext(contextOptions);
  try{
   const publicTab=await publicContext.newPage();
   publicTab.on('response',r=>{if(r.url().startsWith('https://eth.drpc.org/'))console.log('IG_PUBLIC_HTTP '+r.status())});
   publicTab.on('requestfailed',r=>{if(r.url().startsWith('https://eth.drpc.org/'))console.log('IG_PUBLIC_HTTP '+r.failure()?.errorText)});
   await go(publicTab,'/yayin-kontrol.html');await publicTab.waitForFunction(()=>typeof document.querySelector('#chain').onclick==='function');
   await publicTab.locator('#ig-provider').selectOption('second');
   await publicTab.locator('#chain').click({timeout:4000});
   await publicTab.waitForFunction(()=>!document.getElementById('chain').disabled,{},{timeout:11000});
   console.log('IG_PUBLIC_ARCHIVE_OBSERVATION '+JSON.stringify({status:await publicTab.locator('#result').getAttribute('data-state'),message:await publicTab.locator('#result').textContent()}));
  }catch{console.log('IG_PUBLIC_ARCHIVE_OBSERVATION unavailable')}
  finally{await publicContext.close()}

 }
 await check('QuranEnc real stream keyboard pause resume and second surah',async()=>{
  const ctx=await browser.newContext(contextOptions);
  try{
   const tab=await ctx.newPage();
   await go(tab,'/dinle');
   await tab.locator('#edition').selectOption('english_rwwad');
   await tab.locator('#ayah').fill('7');await tab.locator('#ayah').press('Tab');
   await tab.locator('#play').press('Enter');
   await tab.waitForFunction(()=>{const a=document.getElementById('audio');return a.currentTime>.25&&!a.paused&&a.currentSrc.endsWith('/001007.mp3')},undefined,{timeout:35000});
   await tab.getByRole('button',{name:'Duraklat',exact:true}).press('Space',{timeout:4000});
   const paused=await tab.locator('#audio').evaluate(a=>a.paused&&!a.ended?a.currentTime:0);
   assert(paused>0);
   await tab.getByRole('button',{name:'Devam et',exact:true}).press('Enter',{timeout:4000});
   await tab.waitForFunction(p=>{const a=document.getElementById('audio');return !a.paused&&a.currentTime>p+.18},paused,{timeout:15000});
   const resumed=await tab.locator('#audio').evaluate(a=>a.currentTime);
   await tab.getByRole('button',{name:'Sonraki sûre',exact:true}).press('Enter',{timeout:4000});
   await tab.waitForFunction(()=>{const a=document.getElementById('audio');return a.currentTime>.2&&a.currentSrc.endsWith('/002001.mp3')},undefined,{timeout:35000});
   return {translation:'english_rwwad',paused,resumed,next:await tab.locator('#audio').evaluate(a=>({time:a.currentTime,src:a.currentSrc})),humanListening:'NOT RUN'};
  }finally{await ctx.close()}
 });
 await check('slow audio response, stalled feedback and edit cancellation',async()=>{
  const ctx=await browser.newContext(contextOptions);
  let release;
  const hold=new Promise(r=>{release=r});
  try{
   const tab=await ctx.newPage();
   await tab.route('https://d.quranenc.com/**',async r=>{await hold;await r.abort().catch(()=>{})});
   await go(tab,'/dinle');
   const request=tab.waitForRequest('https://d.quranenc.com/**',{timeout:6000});
   await tab.locator('#play').press('Enter');await request;
   await tab.waitForFunction(()=>document.getElementById('audio-msg').textContent.includes('yavaşsa'),undefined,{timeout:9500});
   await tab.locator('#ayah').fill('8');release();
   await tab.waitForFunction(()=>document.getElementById('audio').networkState===0,undefined,{timeout:4000});
   assert.equal(await tab.locator('#audio').getAttribute('src'),null);
   assert((await tab.locator('#audio-msg').innerText()).includes('Geçerli'));
   return {response:'held by test route',cancelled:true,carrierNetwork:'NOT RUN'};
  }finally{release();await ctx.close()}
 });
 await check('real QuranEnc audio playback and next ayah',async()=>{await go(page,'/dinle');await page.locator('#edition').selectOption('english_rwwad');await page.locator('#surah').fill('1');await page.locator('#ayah').fill('1');await page.locator('#play').click();await page.waitForFunction(()=>{const a=document.getElementById('audio');return a.currentTime>0.25&&a.readyState>=2},{},{timeout:35000});const a=await page.locator('#audio').evaluate(e=>({seconds:e.currentTime,src:e.currentSrc}));assert(a.src.endsWith('/english_rwwad/001001.mp3'));await page.waitForFunction(()=>Number(document.getElementById('audio-progress-evidence')?.dataset.currentTime)>0.25);await page.locator('#next').click();await page.waitForFunction(()=>{const a=document.getElementById('audio');return a.currentSrc.endsWith('/001002.mp3')&&a.currentTime>0.25&&a.readyState>=2},{},{timeout:35000});return {first:a,next:await page.locator('#audio').evaluate(e=>({seconds:e.currentTime,src:e.currentSrc}))}});
 }
 await context.close();await browser.close();
}
console.log(JSON.stringify(report,null,2));fs.writeFileSync('browser-evidence.json',JSON.stringify(report,null,2)+'\n');if(report.some(x=>x.status==='FAIL'))process.exitCode=1;
