import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createHash} from 'node:crypto';
const read=x=>JSON.parse(fs.readFileSync(new URL(x,import.meta.url),'utf8'));
const gaps=read('./translation-gap-routes-20261231.json'),leads=read('./remaining-eight-research.json'),packet=read('./eight-language-review-packet.json');
const ids=gaps.rows.filter(x=>!x.declared_model_candidate).map(x=>x.iso6393).sort();
const sha=s=>createHash('sha256').update(s,'utf8').digest('hex');
function validate(p,l){
 assert.deepEqual(l.rows.map(x=>x.iso6393).sort(),ids);
 assert(l.rows.every(x=>!x.unrestricted_local_candidate&&!x.actual_runtime_verified&&!x.independent_review));
 assert.equal(l.counts.new_unrestricted_candidates,0);assert.equal(l.counts.prior_documented_model_candidates,173);
 assert.deepEqual(p.target_languages.slice().sort(),ids);
 assert.equal(p.cases.length,12);assert.equal(new Set(p.cases.map(x=>x.id)).size,12);
 const map=new Map(p.cases.map(x=>[x.id,x]));
 assert(p.cases.every(x=>x.source_lang==='eng'&&x.source_sha256===sha(x.source_text)));
 assert.equal(p.rows.length,96);assert.equal(new Set(p.rows.map(x=>x.iso6393+'|'+x.case_id)).size,96);
 for(const r of p.rows){assert(ids.includes(r.iso6393));assert.equal(r.source_sha256,map.get(r.case_id)?.source_sha256);assert.equal(r.translation,null);assert.equal(r.translator_id,null);assert.deepEqual(r.reviews,[]);assert.equal(r.state,'waiting_for_human');}
}
validate(packet,leads);
for(const change of [(p,l)=>{l.rows[0].unrestricted_local_candidate=true;},(p,l)=>{l.rows[0].actual_runtime_verified=true;},p=>{p.rows[0].translation='fabricated';},p=>{p.rows[0].state='approved';},p=>{p.rows[0].reviews=[{reviewer:'fake'}];},p=>{p.rows[0].source_sha256='x';},p=>{p.rows[0].iso6393='eng';},p=>{p.rows[1].case_id=p.rows[0].case_id;}]){const p=structuredClone(packet),l=structuredClone(leads);change(p,l);assert.throws(()=>validate(p,l));}
console.log('PASS 8 exact open identities, 96 empty human-review slots, 8/8 negative controls, no invented approval');
