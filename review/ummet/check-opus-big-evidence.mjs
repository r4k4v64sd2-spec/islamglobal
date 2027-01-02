import fs from 'node:fs';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
const read=n=>JSON.parse(fs.readFileSync(new URL(n,import.meta.url)));
const a=read('./opus-runtime-20261231.json'),b=read('./opus-big-runtime-20261231.json');
const hash=s=>createHash('sha256').update(s,'utf8').digest('hex');
assert.equal(b.pair,'eng→tur');assert.equal(b.production_ready,false);assert.equal(b.approval_count,0);assert.equal(b.independent_review_count,0);
assert.equal(b.archive_sha256,'eb6a9208329033463b5391d0363f9bb7b5b30a13f90da08ffec208b20b0daa35');assert.equal(b.archive_bytes,872268914);
assert.equal(b.cases.length,12);assert.equal(new Set(b.cases.map(x=>x.id)).size,12);
for(const c of b.cases){const p=a.results[0].cases.find(x=>x.id===c.id);assert(p);assert.equal(c.source,p.source);assert.equal(c.source_sha256,hash(c.source));assert.equal(c.prior_output,p.output);assert.equal(c.prior_sha256,hash(c.prior_output));assert.equal(c.output_sha256,hash(c.output));assert.equal(c.status,'machine_draft');assert.equal(c.reviewed,false);assert(c.output.trim());}
assert.deepEqual(b.preliminary_comparison.map(x=>x.id),a.preliminary_findings.filter(x=>x.severity==='blocking').map(x=>x.id));
assert(b.preliminary_comparison.every(x=>x.status==='corrected_in_this_sample'));
console.log('PASS 12 exact paired comparisons, 3 preliminary corrections, zero independent approvals');
