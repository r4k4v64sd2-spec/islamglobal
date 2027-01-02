import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const j=JSON.parse(readFileSync(new URL('./evidence.json', import.meta.url)));
function check(d){
  assert.equal(d.language,'gaa');
  assert.equal(d.cases.length,20);
  assert.equal(new Set(d.cases.map(c=>c.id)).size,20);
  assert.equal(d.native_reverse_cases,0);
  assert.equal(d.native_review_count,0);
  assert.equal(d.release,false);
  assert.equal(d.status,'BLOCKED_REVERSE_SMOKE_CRITICAL_REVERSALS');
  assert.deepEqual(d.assessment.critical_round_trip_reversals,['ga02','ga07','ga18']);
  assert(d.cases.every(c=>c.source&&c.ga_machine_output&&c.english_round_trip&&c.reverse_input_native===false&&c.independent_review==='NOT_RUN'));
  assert(Object.values(d.models).every(m=>/^[a-f0-9]{64}$/.test(m.archive_sha256)&&m.archive_bytes>0));
}
check(j);
for(const change of [d=>d.release=true,d=>d.native_review_count=2,d=>d.native_reverse_cases=20,d=>d.assessment.critical_round_trip_reversals=[],d=>d.cases[1].id=d.cases[0].id,d=>d.cases[0].ga_machine_output='']){
 const d=structuredClone(j);change(d);assert.throws(()=>check(d));
}
console.log('PASS: exact scope, 20 paired smoke cases, 6 negative mutations; no production approval.');
