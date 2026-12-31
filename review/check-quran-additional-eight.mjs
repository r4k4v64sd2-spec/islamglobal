import fs from 'node:fs';
import assert from 'node:assert/strict';
import {verify} from './quran-additional-eight-verify.mjs';
const read=n=>JSON.parse(fs.readFileSync(new URL(n,import.meta.url)));
const data=read('./quran-additional-eight-research-20261231.json'),baseline=read('../deploy/holding-20261230/language-gaps.json'),p1=read('./quran-missing-language-research-20261231.json'),p2=read('./quran-seven-source-research-20261231.json');
const prior=[...p1.targets,...p2.rows].map(x=>x.iso6393);
assert.deepEqual(verify(data,baseline,prior),{reviewed:8,partial_publisher_pdf:5,full_approved:0,count_change:0});
for(const change of [d=>d.count_change=1,d=>d.rows[0].public_download_allowed=true,d=>d.rows[0].full_translation_verified=true,d=>d.rows[0].rights_verified=true,d=>d.rows[0].iso6393='tat',d=>d.rows[1].iso6393=d.rows[0].iso6393,d=>d.rows.find(r=>r.iso6393==='ful').observed_script='Adlam',d=>d.rows.find(r=>r.iso6393==='syr').classification='full']){const x=structuredClone(data);change(x);assert.throws(()=>verify(x,baseline,prior));}
console.log('PASS 8 additional exact target records, 5 partial publisher PDFs, 8 negative controls, 0 full approved');
