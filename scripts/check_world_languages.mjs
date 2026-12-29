import assert from 'node:assert/strict';
import fs from 'node:fs';
const d=JSON.parse(fs.readFileSync('site/locales/current-languages.json','utf8'));
const iso=JSON.parse(fs.readFileSync('site/locales/world-catalog.json','utf8'));
const nav=JSON.parse(fs.readFileSync('site/locales/navigation.json','utf8')).locales;
assert.equal(d.rows.length,181);
assert.equal(new Set(d.rows.map(r=>r.tag)).size,181);
assert.deepEqual(d.rows.filter(r=>r.existingGuide).map(r=>r.tag).sort(),nav.map(v=>v.code).sort());
assert.equal(nav.length,33);
const living=new Set(iso.rows.filter(r=>r[2]==='living').map(r=>r[0]));
for(const r of d.rows){assert.ok(living.has(r.iso6393));assert.ok(r.name);assert.equal(r.translationStatus,'not_verified');}
assert.deepEqual(Object.fromEntries(['modern','moderate','basic','existing'].map(k=>[k,d.rows.filter(r=>r.level===k).length])),{modern:100,moderate:10,basic:70,existing:1});
assert.ok(fs.readFileSync('site/languages.html','utf8').includes('href="/world-languages"'));
assert.ok(fs.readFileSync('site/world-languages.html','utf8').includes('noindex,follow'));
console.log('Current-world scope: 181 localization targets; all 33 existing guides preserved; no translation approval asserted.');

const catalogPage=fs.readFileSync('site/world-languages.html','utf8');
for(const id of ['world-query','world-guide','world-clear','world-total','world-distinct','world-guides','world-results','world-prev','world-next'])assert.ok(catalogPage.includes('id="'+id+'"'),id);
assert.ok(catalogPage.includes('href="/world-languages.css"'));
assert.ok(fs.statSync('site/world-languages.css').size>0);
assert.equal(new Set(d.rows.map(r=>r.iso6393)).size,167);

// Exercise the exact validator used by the browser, not a separate implementation.
const {runInNewContext}=await import('node:vm');
const browserSource=fs.readFileSync('site/world-languages.js','utf8');
const validatorSource=browserSource.split('// CATALOG-VALIDATOR-BEGIN')[1].split('// CATALOG-VALIDATOR-END')[0];
const validate=runInNewContext(validatorSource+'\nvalidateTargetCatalog');
const targets=validate(d);
assert.equal(targets.length,181);
assert.equal(new Set(targets.map(r=>r.tag)).size,181);
for(const r of targets){assert.equal(r.tag,Intl.getCanonicalLocales(r.tag)[0]);assert.match(r.script,/^[A-Z][a-z]{3}$/);assert.ok(['rtl','ltr'].includes(r.direction));assert.equal(r.translationStatus,'not_verified');}
for(const tag of ['ar','fa','ur','he']){const r=targets.find(x=>x.tag===tag);if(r)assert.equal(r.direction,'rtl');}
for(const tag of ['en','tr','zh-Hans','zh-Hant'])assert.equal(targets.find(x=>x.tag===tag).direction,'ltr');
for(const mutate of [x=>x.rows.pop(),x=>x.rows[0].tag=x.rows[1].tag,x=>x.rows[0].tag='EN',x=>x.rows[0].tag='en-u-ca-islamic',x=>x.rows[0].tag='en_US',x=>x.rows[0].translationStatus='verified']){const copy=JSON.parse(JSON.stringify(d));mutate(copy);assert.throws(()=>validate(copy));}
console.log('181-target canonical locale, script and direction checks passed; full translations remain unverified.');

const draftSource=browserSource.split('// NAV-DRAFTS-BEGIN')[1].split('// NAV-DRAFTS-END')[0];
const drafts=runInNewContext(draftSource+'\nnavigationDrafts');
assert.equal(Object.keys(drafts).length,109);
for(const [tag,labels] of Object.entries(drafts)){const target=d.rows.find(x=>x.tag===tag);assert.ok(target&&!target.existingGuide&&target.translationStatus==='not_verified');assert.equal(labels.length,6);assert.ok(labels.every(x=>typeof x==='string'&&x.trim()));assert.equal(new Set(labels.slice(0,5)).size,5);}
assert.ok(browserSource.includes('UI text only; not a new route or religious translation.'));
console.log('109 draft navigation label sets; no translation or publishing gate promoted.');

assert.ok(catalogPage.includes('<option value="draft">'));
assert.ok(browserSource.includes('matchesGuideFilter(x.row,navigationDrafts,guide.value)'));

for(const mutate of [x=>x.rows[0].iso6393=x.rows[1].iso6393,x=>x.rows[0].existingGuide=!x.rows[0].existingGuide,x=>x.rows[0].level=x.rows[0].level==='basic'?'modern':'basic',x=>x.rows[0].tag='en-CA']){const copy=JSON.parse(JSON.stringify(d));mutate(copy);assert.throws(()=>validate(copy),/identity or guide mismatch/);}
console.log('Canonical 181 locale identity and guide allowlist rejects mismatched records.');

const validateDrafts=runInNewContext(browserSource.split('// DRAFT-VALIDATOR-BEGIN')[1].split('// DRAFT-VALIDATOR-END')[0]+'\nvalidateNavigationDrafts');
assert.equal(Object.keys(validateDrafts(drafts,targets)).length,109);
for(const mutate of [x=>x.en=['a','b','c','d','e','f'],x=>x.zz=['a','b','c','d','e','f'],x=>x.az[0]=' ',x=>x.az[0]='\u202eabc',x=>x.az[0]='a'.repeat(241),x=>x.az.pop(),x=>x.az[1]=x.az[0]]){const copy=JSON.parse(JSON.stringify(drafts));mutate(copy);assert.throws(()=>validateDrafts(copy,targets),/invalid navigation draft/);}

// Reject hidden controls, deceptive bidirectional overrides and oversized names.
for(const name of [' ', ' leading', 'trailing ', 'a'.repeat(201), 'x\u0000y', 'x\u0085y', 'x\u202ey','x\u2066y']){const copy=JSON.parse(JSON.stringify(d));copy.rows[0].name=name;assert.throws(()=>validate(copy),/invalid catalog row/);}

const searchNorm=runInNewContext(browserSource.split('// SEARCH-NORMALIZER-BEGIN')[1].split('// SEARCH-NORMALIZER-END')[0]+'\nnorm');
for(const [input,expected] of [["İSLÂM","islam"],["Québec","quebec"],["العَرَبِيَّة","العَرَبِيَّة"],["हिन्दी","हिन्दी"],["বাংলা","বাংলা"],["தமிழ்","தமிழ்"],["ภาษาไทย","ภาษาไทย"],["한국어","한국어"]])assert.equal(searchNorm(input),expected.normalize('NFC'));
assert.notEqual(searchNorm('कल'),searchNorm('काल'));
console.log('9 multilingual search normalization checks passed.');

for(const id of ['world-query','world-type','world-guide','world-clear','world-prev','world-next'])assert.ok(catalogPage.includes('id="'+id+'" aria-controls="world-results"'));
assert.ok(catalogPage.includes('id="world-results" class="world-results" tabindex="-1"'));
assert.ok(browserSource.includes('list.focus();list.scrollIntoView'));

assert.ok(catalogPage.includes('class="world-search-jump" href="#world-query"'));
assert.ok(catalogPage.includes('<details class="world-method">'));
assert.ok(catalogPage.includes('Katalog kaydı, yayımlanmış çeviri veya ilmî onay değildir.'));

for(const label of [' leading','trailing ','x\u0085y','x\u009fy']){const copy=JSON.parse(JSON.stringify(drafts));copy.az[0]=label;assert.throws(()=>validateDrafts(copy,targets),/invalid navigation draft/);}
console.log('Navigation drafts reject padded labels and C1 control characters.');

const matchesGuide=runInNewContext(browserSource.split('// GUIDE-FILTER-BEGIN')[1].split('// GUIDE-FILTER-END')[0]+'\n'+'matchesGuideFilter');
const buckets=['available','draft','missing'].map(f=>targets.filter(r=>matchesGuide(r,drafts,f)));
assert.equal(buckets.flat().length,181);
assert.equal(new Set(buckets.flat().map(r=>r.tag)).size,181);
assert.equal(buckets[2].length,181-buckets[0].length-Object.keys(drafts).length);
assert.deepEqual(Array.from(targets.filter(r=>matchesGuide(r,drafts,'pending')),r=>r.tag).sort(),buckets.slice(1).flat().map(r=>r.tag).sort());
assert.ok(targets.every(r=>!matchesGuide(r,drafts,'unknown')));
assert.ok(catalogPage.includes('id="world-missing"'));
assert.ok(catalogPage.includes('<option value="missing">'));
console.log('Guide/draft/missing filters form an exact partition of 181 targets.');

const goalData=JSON.parse(fs.readFileSync('site/locales/language-goal-extension.json','utf8'));
const goalValidator=runInNewContext(browserSource.split('// GOAL-VALIDATOR-BEGIN')[1].split('// GOAL-VALIDATOR-END')[0]+'\nvalidateLanguageGoalExtension');
const goal=goalValidator(targets,goalData);
assert.equal(goal.total,181);assert.equal(goal.base,167);assert.equal(goal.extra,14);
const catalogIds=new Set(d.rows.map(r=>r.iso6393));
for(const r of goal.rows){
 const source=iso.rows.find(s=>s[0]===r.iso6393);
 assert.ok(source&&!catalogIds.has(r.iso6393));
 assert.equal(source[1],r.name);assert.equal(source[2],'living');assert.equal(source[3],'individual');
 assert.equal(r.proposedTag,source[4]||source[0]);
}
assert.equal(goalData.isoUpstreamBlob,iso.upstreamBlob);
for(const mutate of [
 x=>x.rows.pop(),x=>x.rows[0].iso6393=x.rows[1].iso6393,x=>x.rows[0].iso6393='eng',
 x=>x.rows[0].name='Changed',x=>x.rows[0].proposedTag='en',x=>x.rows[0].routeStatus='published',
 x=>x.rows[0].contentStatus='verified',x=>x.rows[0].rightsStatus='approved',x=>x.rows[0].reviewStatus='approved',
 x=>x.rows[0].uiStatus='verified',x=>x.targetDistinctIsoLanguageIds=195,x=>x.baseIsoIds=181
]){const copy=JSON.parse(JSON.stringify(goalData));mutate(copy);assert.throws(()=>goalValidator(targets,copy));}
for(const id of ['world-goal-status','world-goal-total','world-goal-base','world-goal-extra','world-goal-list'])assert.ok(catalogPage.includes('id="'+id+'"'));
assert.ok(catalogPage.includes('href="/locales/language-goal-extension.json"'));
console.log('181 distinct ISO planning IDs; 14 additional pinned living individual records, all unstarted/unpublished; 12 negative cases rejected.');
