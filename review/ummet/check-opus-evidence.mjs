import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createHash} from 'node:crypto';
const read=n=>JSON.parse(fs.readFileSync(new URL(n,import.meta.url)));
const report=read('./opus-runtime-20261231.json'),fixture=read('./eight-language-review-packet.json');
const hash=s=>createHash('sha256').update(s,'utf8').digest('hex');
assert.equal(report.production_ready,false);assert.equal(report.independent_reviews,0);assert.equal(report.approval_count,0);
assert.deepEqual(report.results.map(x=>x.pair),['eng→tur','tur→eng']);
for(const r of report.results){assert.match(r.archive_sha256,/^[0-9a-f]{64}$/);assert.equal(r.cases.length,12);assert.equal(new Set(r.cases.map(c=>c.id)).size,12);assert(r.archive_bytes>0);for(const c of r.cases){assert.equal(c.status,'machine_draft');assert.equal(c.reviewed,false);assert.equal(c.source_sha256,hash(c.source));assert.equal(c.output_sha256,hash(c.output));assert(c.output.trim());if(r.pair==='eng→tur')assert.equal(c.source,fixture.cases.find(f=>f.id===c.id).source_text);}}
assert.deepEqual(report.preliminary_findings.filter(x=>x.severity==='blocking').map(x=>x.id),['CHAT-04','CHAT-11','CHAT-12']);
console.log('PASS 24 evidence rows, exact source/output SHA-256 and no approval; 3 documented blocking issues');
