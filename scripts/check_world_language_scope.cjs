'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const moduleBox={exports:{}};
vm.runInNewContext(fs.readFileSync('site/world-language-scope.js','utf8'),{module:moduleBox});
const {parse,filter}=moduleBox.exports;
const raw=fs.readFileSync('site/locales/world-catalog.json');
const cat=JSON.parse(raw),policy=JSON.parse(fs.readFileSync('site/locales/world-language-scope.json','utf8'));
assert.equal(crypto.createHash('sha256').update(raw).digest('hex'),policy.catalog.sha256);
const {rows,counts}=parse(cat,policy);
assert.equal(counts.individual_languages,7801);
assert.equal(counts.living_individual_languages,6965);
assert.equal(counts.macrolanguage_groups,62);
assert.equal(counts.special_codes_not_languages,4);
assert.equal(rows.length,7863);
assert.equal(rows.filter(x=>x.initial).length,181);
assert.equal(rows.filter(x=>x.initial&&x.scope==='individual').length,153);
assert.equal(rows.filter(x=>x.initial&&x.scope==='macrolanguage').length,28);
assert.equal(filter(rows,'','all','other').length,7682);
assert.equal(filter(rows,'','living','all').length,6965);
assert.equal(filter(rows,'','macro','all').length,62);
assert.equal(filter(rows,'zzz-not-real','all','all').length,0);
for(const id of ['che','ava','lez','bjn','bug','mak','bam','lug','run','sna','fon','bod','dzo','gug']){
 const match=filter(rows,id,'living','other').find(x=>x.id===id);assert.ok(match,id);assert.equal(match.scope,'individual');
}
let n=0;
for(const mutate of [
 (c,p)=>p.fixed_target_limit=181,
 (c,p)=>p.verified_complete_languages=7801,
 (c,p)=>p.verified_published_languages=1,
 (c,p)=>p.default_evidence_status='approved',
 (c,p)=>c.rows.push(c.rows[0]),
 (c,p)=>c.rows[0][0]='ZZ!',
 (c,p)=>c.rows[0][1]='bad\u202e',
 (c,p)=>c.rows[0][3]='fake',
 (c,p)=>c.rows.pop(),
 (c,p)=>p.initial_delivery_wave.ids.push(p.initial_delivery_wave.ids[0]),
 (c,p)=>p.initial_delivery_wave.individual_identities++,
 (c,p)=>c.upstreamBlob='different',
]){
 const c=structuredClone(cat),p=structuredClone(policy);mutate(c,p);assert.throws(()=>parse(c,p));n++;
}
const html=fs.readFileSync('site/world-languages.html','utf8');
for(const id of ['all-language-inventory','all-language-results','all-language-query','all-language-type','all-language-stage','all-language-prev','all-language-next'])assert.ok(html.includes('id="'+id+'"'));
assert.ok(html.includes('src="/world-language-scope.js"'));
assert.ok(html.includes('Dünyanın bütün dilleri'));
console.log('WORLD SCOPE: 181 initial identities, 195 tags preserved; 7,801 individual languages, 62 macro groups, 4 special codes. 14 new language leads and '+n+' negative cases passed; no translation or release approved.');
