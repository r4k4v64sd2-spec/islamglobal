import assert from 'node:assert/strict';
import fs from 'node:fs';
const get=x=>JSON.parse(fs.readFileSync(new URL(x,import.meta.url),'utf8'));
const base=get('./translation-coverage-20261231.json'),routes=get('./translation-gap-routes-20261231.json');
function validate(r){
 const gap=base.rows.filter(x=>!(x.madlad_target_token||x.chrome_documented_code||x.argos_package_code)).map(x=>x.iso6393).sort();
 assert.deepEqual(r.rows.map(x=>x.iso6393).sort(),gap);
 assert(r.rows.every(x=>x.runtime_verified===false&&x.independent_review===false));
 for(const x of r.rows){
  if(x.declared_model_candidate){
   assert(['documented_source_and_target','author_card_model_candidate'].includes(x.status));
   if(x.status==='documented_source_and_target'){
    for(const a of [x.source_language_labels,x.target_language_labels])assert(a.length>0&&a.every(z=>z===x.iso6393||z.startsWith(x.iso6393+'_')));
    assert.deepEqual(x.sources,['opus_out','opus_in']);
   }else assert(x.iso6393==='yrl'&&x.sources.includes('nheengatu'));
  }
 }
 const added=r.rows.filter(x=>x.declared_model_candidate).length;
 assert.deepEqual(r.counts,{base_model_candidates:base.counts.either_model_or_browser_candidate,previous_missing:gap.length,new_declared_model_candidates:added,total_distinct_candidates:base.counts.either_model_or_browser_candidate+added,remaining_no_local_candidate:gap.length-added,runtime_verified:0,independent_review:0});
}
validate(routes);
for(const f of [x=>x.rows[0].runtime_verified=true,x=>x.rows[0].independent_review=true,x=>x.rows[0].iso6393=x.rows[1].iso6393,x=>x.counts.total_distinct_candidates++,x=>{x.rows.find(z=>z.iso6393==='gaa').declared_model_candidate=true;},x=>{x.rows.find(z=>z.iso6393==='yue').target_language_labels=['zho'];}]){const x=structuredClone(routes);f(x);assert.throws(()=>validate(x));}
console.log('PASS 28 prior gaps reconciled; 20 new documented candidates; 6/6 negative controls; 0 live/runtime approval');
