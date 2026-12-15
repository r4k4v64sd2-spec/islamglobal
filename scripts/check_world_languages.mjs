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
