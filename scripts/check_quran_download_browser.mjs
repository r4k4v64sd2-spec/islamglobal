import assert from 'node:assert/strict';
import {chromium,webkit} from 'playwright';
import fs from 'node:fs';
const data=JSON.parse(fs.readFileSync('portfolio/islamglobal-quran-download-catalog.json'));
for(const engine of [chromium,webkit]){
  const browser=await engine.launch();try{
    const context=await browser.newContext({viewport:{width:390,height:844},serviceWorkers:'block'});
    const external=[],errors=[];await context.route(/^https?:\/\//,r=>{if(new URL(r.request().url()).hostname!=='127.0.0.1'){external.push(r.request().url());return r.abort();}return r.continue();});
    const page=await context.newPage();page.on('pageerror',e=>errors.push(e.message));
    await page.goto('http://127.0.0.1:8000/quran-download.html');
    assert.equal(await page.locator('.language').count(),181);
    await page.locator('#qdc-status').selectOption('true');
    assert.equal(await page.locator('.language:visible').count(),data.target_with_publisher_option);
    await page.locator('#qdc-search').fill('Türkçe');
    assert.equal(await page.locator('.language:visible').count(),1);
    await page.locator('.language:visible summary').click();
    const links=await page.locator('.language:visible .file').evaluateAll(a=>a.map(x=>x.href));
    assert.ok(links.length);assert.ok(links.every(x=>x.startsWith('https://quranenc.com/downloads/')));
    await page.locator('#qdc-reset').click();
    for (const row of data.targets.filter(x=>x.supplemental_editions.length)){
      const card=page.locator(`.language[data-iso="${row.iso6393}"]`);
      assert.equal(await card.getAttribute('data-ready'),'true');
      await card.locator('summary').click();
      const hrefs=await card.locator('a').evaluateAll(anchors=>anchors.map(a=>a.href));
      for(const edition of row.supplemental_editions){
        assert.ok(hrefs.includes(edition.pdf),`Missing PDF link: ${row.iso6393}`);
        assert.ok(hrefs.includes(edition.catalog),`Missing catalogue link: ${row.iso6393}`);
      }
      await card.locator('summary').click();
    }
    await page.locator('#qdc-search').fill('impossible-no-match-123');
    assert.ok(await page.locator('#qdc-empty').isVisible());
    await page.locator('#qdc-reset').click();
    assert.equal(await page.locator('.language:visible').count(),181);
    await page.locator('#qdc-status').selectOption('false');
    assert.equal(await page.locator('.language:visible').count(),data.target_missing);
    assert.equal(await page.locator('.language:visible .file').count(),0);
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
    await context.close();
    console.log(engine.name(),'181 records, search, status filter, source-linked files, no external automatic requests, mobile width passed');
  }finally{await browser.close();}
}
