import assert from 'node:assert/strict';import fs from 'node:fs';
const read=p=>fs.readFileSync(p,'utf8'),d=JSON.parse(read('portfolio/islamglobal-offline-library-audit.json')),lib=read('site/library.html'),guide=read('site/ilim-irfan.html'),offline=read('site/offline-library.html');
const list=lib.match(/<ul id="library-catalog">([\s\S]*?)<\/ul>/)[1],urls=[...list.matchAll(/<li(?:\s[^>]*)?>\s*<a href="([^"]+)"/g)].map(m=>m[1].replace(/&amp;/g,'&'));
assert.equal(urls.length,71);assert.deepEqual(d.catalogue.map(x=>x.source_url),urls);assert.equal(new Set(urls).size,urls.length);
for(const x of [...d.catalogue,...d.related_books,...d.source_download_options]){assert.equal(x.local_file,null);assert.equal(x.redistribution,'not_verified');assert.ok(/^https:\/\/[^\s\/@]+(?:\/|$)/.test(x.source_url||x.url));}
assert.equal(d.related_books.length,9);assert.equal(d.source_download_options.length,5);assert.equal((guide.match(/<dt>/g)||[]).length,41);
assert.ok(!/<script|<img|<iframe|<link|url\s*\(/i.test(guide));assert.match(guide,/Bağımsız ilmî inceleme bekleniyor/);assert.match(offline,/href="\/ilim-irfan.html" download="islamglobal-ilim-irfan.html"/);
for(const p of ['site/alimler.html','site/library.html','site/originals.html'])assert.ok(read(p).includes('href="/offline-library.html"'));
for(const x of d.source_download_options)assert.ok(offline.includes(x.url.replace(/&/g,'&amp;')));
console.log('Offline library static checks passed.');
