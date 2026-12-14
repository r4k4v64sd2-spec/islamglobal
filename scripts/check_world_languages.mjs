import assert from 'node:assert/strict';
import fs from 'node:fs';
const d=JSON.parse(fs.readFileSync('site/locales/world-catalog.json','utf8'));
const nav=JSON.parse(fs.readFileSync('site/locales/navigation.json','utf8')).locales;
assert.equal(d.rows.length,7867);assert.equal(new Set(d.rows.map(r=>r[0])).size,d.rows.length);
assert.deepEqual(Object.values(d.publishedNavigation).flat().sort(),nav.map(v=>v.code).sort());
assert.equal(nav.length,33);assert.equal(d.rows.filter(r=>r[2]==='living').length,7027);
for(const r of d.rows){assert.match(r[0],/^[a-z]{3}$/);assert.ok(r[1]);assert.ok(['living','historical','ancient','extinct','constructed','special'].includes(r[2]));assert.ok(['individual','macrolanguage','special'].includes(r[3]));}
assert.ok(fs.readFileSync('site/languages.html','utf8').includes('href="/world-languages"'));assert.ok(fs.readFileSync('site/world-languages.html','utf8').includes('noindex,follow'));
console.log('World language inventory: 7867 unique codes; all 33 existing navigation entries preserved.');
