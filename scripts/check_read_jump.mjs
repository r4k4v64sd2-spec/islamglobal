import assert from 'node:assert/strict';
import {chromium} from 'playwright';
const base=process.env.TEST_BASE_URL||'http://127.0.0.1:8000';
const b=await chromium.launch(process.env.CHROMIUM_BIN?{executablePath:process.env.CHROMIUM_BIN,args:['--no-sandbox']}:{headless:true});
let counts=0;
try {
 for(const [lang,route] of [['tr','kuran'],['en','kuran-en'],['es','kuran-es'],['ar','kuran-ar'],['fr','kuran-fr'],['de','kuran-de'],['pt','kuran-pt'],['ru','kuran-ru'],['zh-Hans','kuran-zh-Hans'],['zh-Hant','kuran-zh-Hant'],['hi','kuran-hi'],['bn','kuran-bn'],['ur','kuran-ur'],['id','kuran-id'],['ms','kuran-ms'],['fil','kuran-fil'],['ja','kuran-ja'],['ko','kuran-ko'],['it','kuran-it'],['nl','kuran-nl'],['pl','kuran-pl'],['fa','kuran-fa'],['sw','kuran-sw'],['vi','kuran-vi'],['th','kuran-th'],['ta','kuran-ta'],['te','kuran-te'],['pa','kuran-pa'],['ha','kuran-ha'],['am','kuran-am'],['so','kuran-so'],['uz','kuran-uz'],['uk','kuran-uk']]){
   const context=await b.newContext({viewport:{width:320,height:800}});
   try {
   const p=await context.newPage();
   const r=await p.goto(base+'/'+route);
   assert(r.ok());assert.equal(await p.locator('html').getAttribute('lang'),lang);
   assert.equal(await p.locator('[data-filter]').count(),114);
   const localizedReference = {ar:'٢:٢٥٥',fa:'۲:۲۵۵',ur:'۲:۲۵۵',hi:'२:२५५',bn:'২:২৫৫',pa:'੨:੨੫੫',ta:'௨:௨௫௫',te:'౨:౨౫౫',th:'๒:๒๕๕',ja:'２：２５５','zh-Hans':'２：２５５','zh-Hant':'２：２５５'};
   await p.locator('#read-reference').fill(localizedReference[lang] || '2:255');
   await p.locator('#read-reference').press('Enter');
   assert.equal(await p.locator('#read-source-link').getAttribute('href'),'https://quran.com/2/255');
   assert.equal(await p.locator('#read-reference-status bdi').innerText(),'2:255');
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await p.reload();assert.equal(await p.locator('#read-reference').inputValue(),'2:255');
   assert.equal(await p.locator('#read-source-link').getAttribute('href'),'https://quran.com/2/255');
   const l=await p.locator('.ig-language a[lang="'+(lang==='es'?'ar':'es')+'"]').getAttribute('href');
   assert.match(l,/\#verse=2%3A255$/);
   const oldLang=lang;await p.goto(l);
   assert.notEqual(await p.locator('html').getAttribute('lang'),oldLang);
   assert.equal(await p.locator('#read-reference').inputValue(),'2:255');
   await p.locator('#read-reference').fill('114:7');await p.locator('#read-reference').press('Enter');
   assert.equal(await p.locator('#read-reference').getAttribute('aria-invalid'),'true');
   assert.equal(await p.locator('#read-source-link').isHidden(),true);
   await p.locator('#read-reference').fill('114:6');await p.locator('#read-reference').press('Enter');
   assert.equal(await p.locator('#read-source-link').getAttribute('href'),'https://quran.com/114/6');
   const range=({ar:'٢:٢٥٥–٢٥٧',fa:'۲:۲۵۵–۲۵۷',ur:'۲:۲۵۵–۲۵۷',hi:'२:२५५–२५७',bn:'২:২৫৫–২৫৭',ja:'２：２５５－２５７','zh-Hans':'２：２５５－２５７','zh-Hant':'２：２５５－２５７'})[lang]||'2:255–257';
   await p.locator('#read-reference').fill(range);
   await p.locator('#read-reference').press('Enter');
   assert.equal(await p.locator('#read-source-link').getAttribute('href'),'https://quran.com/2/255-257');
   assert.equal(await p.locator('#read-reference-status bdi').innerText(),'2:255-257');
   await p.reload();assert.equal(await p.locator('#read-reference').inputValue(),'2:255-257');
   if(lang==='tr'){
     await p.locator('#read-reference').fill('1:1');await p.locator('#read-reference').press('Enter');
     assert.equal(await p.locator('#read-source-link').getAttribute('href'),'https://quran.com/1/1');
     await p.goBack();await p.waitForFunction(()=>document.getElementById('read-reference').value==='2:255-257');
     assert.equal(await p.locator('#read-source-link').getAttribute('href'),'https://quran.com/2/255-257');
   }
   const rangeLink=await p.locator('.ig-language a[lang="tr"]').getAttribute('href');
   assert.match(rangeLink,/#verse=2%3A255-257$/);
   for(const invalid of ['2:257-255','2:285-287','114:1-7','2:255-3:1','2:0-1']){
     await p.locator('#read-reference').fill(invalid);await p.locator('#read-reference').press('Enter');
     assert.equal(await p.locator('#read-source-link').isHidden(),true);
     assert.equal(await p.locator('#read-reference').getAttribute('aria-invalid'),'true');
   }
   await p.locator('#read-reference').fill('javascript:1');await p.locator('#read-reference').press('Enter');
   assert.equal(await p.locator('#read-source-link').isHidden(),true);
   console.log(lang+': passage, locale transfer, reload, invalid reference, boundary, overflow OK');counts++;
   } finally { await context.close(); }
 }
 console.log(counts+'/33 locale journeys passed.');
}finally{await b.close();}
