import assert from 'node:assert/strict';
import {chromium,webkit} from 'playwright';
import {readFileSync} from 'node:fs';
const read=name=>JSON.parse(readFileSync(new URL('../portfolio/'+name,import.meta.url),'utf8'));
const historicalCount=read('islamglobal-historical-manuscripts.json').records.length;
const archiveCount=read('islamglobal-offline-library-audit.json').catalogue.length+historicalCount, externalCount=5+historicalCount;
const gapCount=read('islamglobal-quran-download-catalog.json').target_identities;
for(const engine of [chromium,webkit]){
 const browser=await engine.launch();
 try{
  for(const width of [390,1280]){
   const c=await browser.newContext({viewport:{width,height:844},serviceWorkers:'block'});
   const external=[],errors=[];
   await c.route(/^https?:\/\//,r=>{if(new URL(r.request().url()).hostname!=='127.0.0.1'){external.push(r.request().url());return r.abort();}return r.continue();});
   const page=await c.newPage();page.on('pageerror',e=>errors.push(e.message));
   await page.goto('http://127.0.0.1:8000/destek.html');
   assert.equal(await page.locator('#destek .work-grid article').count(),8);
   assert.equal(await page.locator('#bagis .developer-grid>article').count(),4);
   assert.ok(await page.getByRole('heading',{name:'4 · Dünya çapında bedelsiz kitap basımı ve dağıtımı'}).isVisible());
   assert.ok(await page.getByText('Henüz kitap talebi, gerçek bağış, basım ve sevkiyat kabul edilmiyor.',{exact:true}).isVisible());
   assert.ok(await page.getByText(/belgelenmiş acil ihtiyaçları, bağışçının seçtiği her fonun kendi amacı içinde önceliklendirilir/).isVisible());
   assert.equal(await page.locator('#bagis form,#bagis input,#bagis textarea,#bagis button,[data-payment]').count(),0);
   assert.equal(await page.locator('#bagis a[href]').count(),1);
   assert.ok((await page.locator('#bagis a').getAttribute('href')).includes('/review/charity-ledger'));
   assert.ok(await page.locator('#bagis [lang=en]').isVisible());
   assert.equal(await page.locator('#bagis [lang=ar]').getAttribute('dir'),'rtl');
   assert.ok(await page.getByRole('heading',{name:'Büyük desteğe ihtiyacımız var. ✍'}).isVisible());
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   // The published inventory is explicitly a first wave, not a limit on world languages.
   const gapLink=page.getByRole('link',{name:`İlk ${gapCount} dilin araştırma tablosu`,exact:true});
   assert.equal(await gapLink.count(),1);
   assert.equal(await gapLink.getAttribute('href'),'/language-gaps.html');
   assert.ok(await page.getByText(/Bu ilk araştırma dalgasıdır; tüm dünya dilleri hedef kapsamındadır\./).isVisible());
   await gapLink.click();
   assert.equal(await page.locator('tbody tr').count(),gapCount);
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   assert.equal(await page.locator('a[download]').count(),2);
   const csv=await page.request.get(new URL('/language-gaps.csv',page.url()).href);
   assert.equal(csv.status(),200);
   assert.equal((await csv.text()).split(/\r?\n/).filter(Boolean).length,gapCount+1);
   const json=await page.request.get(new URL('/language-gaps.json',page.url()).href);
   assert.equal(json.status(),200);assert.equal((await json.json()).rows.length,gapCount);
   await page.goto('http://127.0.0.1:8000/tarihi-eserler.html');
   assert.equal(await page.locator('.language').count(),archiveCount);
   assert.equal(await page.locator('.language[data-ready="true"]').count(),0);
   await page.locator('#qdc-status').selectOption('external_archive');
   assert.equal(await page.locator('.language:visible').count(),externalCount);
   await page.locator('#qdc-status').selectOption('bibliographic');
   assert.equal(await page.locator('.language:visible').count(),archiveCount-externalCount);
   for(const filter of ['local_approved','review_approved']) {
    await page.locator('#qdc-status').selectOption(filter);
    assert.equal(await page.locator('.language:visible').count(),0);
    assert.ok(await page.locator('#qdc-empty').isVisible());
   }
   await page.locator('#qdc-reset').click();
   await page.locator('#qdc-search').fill('2018371612');
   // Search by visible work title rather than archive IDs.
   await page.locator('#qdc-search').fill('Beyzâvî');
   assert.equal(await page.locator('.language:visible').count(),1);
   await page.locator('.language:visible summary').click();
   assert.equal(await page.locator('.language:visible a[href*="loc.gov/item/2018371612"]').count(),1);
   assert.equal(await page.locator('#qdc-count').textContent(),`1 / ${archiveCount} kayıt`);
   await page.locator('#qdc-reset').click();
   assert.equal(await page.locator('.language:visible').count(),archiveCount);
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   assert.deepEqual(errors,[]);assert.deepEqual(external,[]);await c.close();
  }
  console.log(engine.name(),'public support and historic archive, desktop/mobile, search and no external automatic requests passed');
 }finally{await browser.close()}
}
