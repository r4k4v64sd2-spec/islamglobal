import assert from 'node:assert/strict';
import http from 'node:http';
import fs from 'node:fs/promises';
import {chromium} from 'playwright';
const root=new URL('../deploy/holding-20261230/',import.meta.url);
const allowed=new Map([['/','index.html'],['/app/','app/index.html'],['/holding.css','holding.css'],['/ig-holding.svg','ig-holding.svg'],['/app/holding.css','app/holding.css'],['/app/install.js','app/install.js'],['/app/manifest.webmanifest','app/manifest.webmanifest'],['/app/icon-192.png','app/icon-192.png'],['/app/icon-512.png','app/icon-512.png'],['/app/sw.js','app/sw.js'],['/app/compact.html','app/compact.html'],['/app/tv.html','app/tv.html'],['/app/device-view.css','app/device-view.css'],['/app/device-nav.js','app/device-nav.js']]);
const type={html:'text/html; charset=utf-8',css:'text/css',js:'text/javascript',svg:'image/svg+xml',png:'image/png',webmanifest:'application/manifest+json'};
const server=http.createServer(async(req,res)=>{const p=allowed.get(new URL(req.url,'http://127.0.0.1').pathname);if(!p)return res.writeHead(404).end();res.writeHead(200,{'Content-Type':type[p.split('.').pop()],'Cache-Control':'no-store'}).end(await fs.readFile(new URL(p,root)))});
await new Promise(r=>server.listen(0,'127.0.0.1',r));
const hold='http://127.0.0.1:'+server.address().port;
const full=process.env.TEST_BASE_URL||'http://127.0.0.1:8000';
const target=[['hold',hold,'/'],['app',hold,'/app/'],['tr',full,'/'],['en',full,'/en'],['rtl',full,'/locale?lang=ar']];
const b=await chromium.launch({headless:true,...(process.env.BROWSER_EXECUTABLE?{executablePath:process.env.BROWSER_EXECUTABLE,args:['--no-sandbox']}: {})});
const out=process.env.HOME_SCREENSHOTS||'visual-evidence';await fs.mkdir(out,{recursive:true});
const banned=/(?:ücretsiz|reklamsız|takipsiz|kaynak odaklı|ad-free|advertisement-free|free, ad-free|مجاني)/iu;
try{
 for(const [name,width,height] of [['narrow',320,640],['phone',390,844],['tablet',768,1024],['desktop',1440,900]]){
  for(const [kind,base,path] of target){
   const ctx=await b.newContext({viewport:{width,height},reducedMotion:'reduce',serviceWorkers:'block'});
   try{const page=await ctx.newPage(),errors=[],external=[];page.on('pageerror',e=>errors.push(e.message));
    await ctx.route(/^https?:\/\//,r=>r.request().url().startsWith(base+'/')?r.continue():(external.push(r.request().url()),r.abort()));
    const response=await page.goto(base+path);assert(response?.ok());
    if(kind==='rtl')await page.waitForFunction(()=>document.documentElement.lang==='ar');
    const layout=await page.evaluate(()=>({w:innerWidth,scroll:document.documentElement.scrollWidth,heading:document.querySelector('h1')?.innerText,dir:document.documentElement.dir,main:document.querySelector('main')?.innerText,body:document.body.innerText}));
    assert(layout.scroll<=layout.w+1,JSON.stringify({kind,name,w:layout.w,scroll:layout.scroll}));assert(layout.heading);
    assert(!banned.test(layout.body),kind+' landing slogan');
    assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
    if(kind==='rtl')assert.equal(layout.dir,'rtl');
    if(kind==='tr'||kind==='hold'||kind==='app')assert.match(layout.heading,/İlimle öğren\.\s*Hikmetle yaşa\./);
    const palette=await page.evaluate(()=>({rose:getComputedStyle(document.body).getPropertyValue('--rose').trim()||getComputedStyle(document.body).getPropertyValue('--home-rose').trim()}));assert(/^#[a-f0-9]{6}$/i.test(palette.rose),JSON.stringify(palette));
    if(kind==='tr'){
      const nav=page.locator('.v4-navigation a');assert.equal(await nav.count(),9);
      assert.equal(await page.locator('.v4-navigation a[aria-current=page]').count(),1);
      await page.locator('#theme').click();assert(await page.locator('html').evaluate(el=>el.classList.contains('dark')));await page.locator('#theme').click();
    }
    if(['phone','desktop'].includes(name))await page.screenshot({path:out+'/rose-'+kind+'-'+name+'.png',animations:'disabled'});
    console.log('PASS',kind,name);
   }finally{await ctx.close()}
  }
 }
}finally{await b.close();await new Promise(r=>server.close(r))}
