import assert from 'node:assert/strict';
import fs from 'node:fs';
const get=x=>JSON.parse(fs.readFileSync(new URL(x,import.meta.url),'utf8'));
const d=get('./translation-coverage-20261231.json'), registry=get('./data.json'), chrome=get('./chrome-map.json');
function validate(doc){
 assert.equal(doc.rows.length,181);
 assert.deepEqual(doc.rows.map(r=>r.iso6393).sort(),registry.languages.map(r=>r.id).sort());
 assert(doc.rows.every(r=>r.runtime_verified===false&&r.native_review===false));
 for(const r of doc.rows){
  assert.equal(r.chrome_documented_code,chrome.map[r.iso6393]??null);
  assert.equal(r.madlad_target_token_status,r.madlad_target_token?'token_only_not_model_quality':'not_matched');
  if(r.madlad_target_token)assert(/^<2[a-z]{2,3}>$/.test(r.madlad_target_token));
  if(r.argos_direct_to_english||r.argos_direct_from_english)assert(r.argos_package_code);
 }
 const count=f=>doc.rows.filter(f).length;
 assert.deepEqual(doc.counts,{
  target_iso:181,madlad_target_token_candidates:count(r=>r.madlad_target_token),chrome_documented_candidates:count(r=>r.chrome_documented_code),
  argos_any_catalog_direction:count(r=>r.argos_package_code),argos_both_directions_english:count(r=>r.argos_direct_to_english&&r.argos_direct_from_english),
  either_model_or_browser_candidate:count(r=>r.madlad_target_token||r.chrome_documented_code||r.argos_package_code),runtime_verified:0,independent_review:0
 });
}
validate(d);
const negatives=[
 x=>{x.rows[0].runtime_verified=true;},
 x=>{x.rows[0].native_review=true;},
 x=>{x.rows[0].iso6393=x.rows[1].iso6393;},
 x=>{x.counts.madlad_target_token_candidates++;},
 x=>{x.rows.find(r=>r.iso6393==='yue').chrome_documented_code='zh';},
 x=>{x.rows[0].madlad_target_token='<2Latn>';},
 x=>{x.rows[0].madlad_target_token_status='approved';}
];
for(const f of negatives){const x=structuredClone(d);f(x);assert.throws(()=>validate(x));}
console.log('PASS 181 exact identities, derived counts, 7/7 negative checks, 0 runtime/independent approval');
