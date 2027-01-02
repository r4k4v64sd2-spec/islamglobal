import assert from 'node:assert/strict';
import {SURAH_COUNTS,inspectNumberedText} from '../review/tanzil/tanzil-structure.mjs';
// Synthetic placeholder fixture ONLY, never scripture or a publishable file.
assert.equal(SURAH_COUNTS.length,114);assert.equal(SURAH_COUNTS.reduce((a,b)=>a+b,0),6236);
const notice=['# Tanzil Quran Text (Uthmani, version 1.1)','# Copyright (C) Tanzil Project','# Creative Commons Attribution 3.0','# verbatim copies; changing it is not allowed','# https://tanzil.net'];
const rows=SURAH_COUNTS.flatMap((n,i)=>Array.from({length:n},(_,j)=>(i+1)+'|'+(j+1)+'|اختبار'));
const fixture=[...rows,...notice].join('\n')+'\n';
const v=inspectNumberedText(fixture);assert.equal(v.verses,6236);assert.equal(v.authenticity,'not_established');
assert.equal(inspectNumberedText(fixture.replaceAll('\n','\r\n')).verses,6236);
for(const input of [fixture.replace('1|1|','1|2|'),fixture.replace('2|1|','3|1|'),fixture.replace('1|1|اختبار','1|1|TEST'),fixture.replace('1|1|اختبار','1|1|'),fixture.replace('1|2|اختبار\n',''),fixture.replace('1|2|اختبار','1|2|اختبار\n# interruption'),fixture.replace('version 1.1','version 1.0'),fixture.replace('Creative Commons Attribution 3.0','unknown license'),fixture+'<html>error</html>',fixture.replace('114|6|اختبار','114|7|اختبار')])assert.throws(()=>inspectNumberedText(input));
console.log('Tanzil numbered-text structure: 12 fixture cases passed; authenticity NOT established.');

const additionalFailures = [
  ['Uthmani,', 'Uthmani Minimal,'],
  ['1.1)', '1.1.3)'],
  ['https://tanzil.net','https://other.example/tanzil.net'],
  ['https://tanzil.net','https://tanzil.net.invalid/'],
  ['Attribution 3.0','Attribution 3.01'],
  ['Attribution 3.0','Attribution 3.0 Unverified'],
  ['verbatim copies; changing it is not allowed','nonverbatim'],
  ['verbatim copies; changing it is not allowed','verbatim copies'],
  ['verbatim copies; changing it is not allowed','changing it is not allowed'],
  ['Tanzil Project','Other Publisher'],
  ['اختبار','١٢٣'],
  ['اختبار','۞۩'],
  ['اختبار','اختبار٢'],
  ['اختبار','اختبار\u0301'],
  ['اختبار','اختبار\u200e'],
  ['اختبار','اختبار\ufeff'],
];
for (const [from,to] of additionalFailures) {
  const wrong = fixture.replace(from,to);
  assert.notEqual(wrong,fixture);
  assert.throws(()=>inspectNumberedText(wrong),undefined,from+' to '+to);
}
for (const line of [notice[0], '# Tanzil Quran Text (Simple, version 1.1)', '# License: Other']) {
  assert.throws(()=>inspectNumberedText(fixture+line+'\n'));
}
const alternate = fixture.replace('https://tanzil.net','Please check updates at: http://tanzil.net/updates/')
  .replace('Copyright (C) Tanzil','Copyright (C) 2007-2021 Tanzil')
  .replace('# Creative Commons', '# License: Creative Commons')
  .replace('اختبار','ا\u0670خ\u0652ت\u0640بار ۞ ۩');
assert.equal(inspectNumberedText(alternate).structure,'pass');
console.log('Tanzil: 19 additional malformed inputs rejected, one alternate notice/mark fixture accepted.');

// Publisher-style delimiters tested only around the synthetic fixture.
const bar = '#' + '='.repeat(68);
const header = '# PLEASE DO NOT REMOVE OR CHANGE THIS COPYRIGHT BLOCK';
const wrapped = alternate.trimEnd().replace('# Tanzil Quran Text',
  '\n\n' + header + '\n' + bar + '\n#\n# Tanzil Quran Text') + '\n#\n' + bar + '\n';
for (const text of [wrapped, wrapped.replaceAll('\n','\r\n')]) {
  assert.equal(inspectNumberedText(text).verses, 6236);
}
const malformed = [
  bar + '\n' + wrapped, wrapped + bar, wrapped + '# footer\n',
  wrapped.replace(header, '# other'), wrapped.replace(bar, bar.slice(0, -1)),
  wrapped.replace(bar, bar + 'x'), wrapped.replace(bar + '\n', ''),
  wrapped.slice(0, -bar.length - 1), wrapped.replaceAll(bar + '\n',''),
  wrapped.replace('1|2|', bar + '\n1|2|'), wrapped.replace('Version 1.1', 'Version 1.0').replace('version 1.1', 'version 1.0'),
  wrapped.replace('Creative Commons Attribution 3.0', 'unknown'),
];
for (const wrong of malformed) {
  assert.notEqual(wrong, wrapped);
  assert.throws(() => inspectNumberedText(wrong));
}
console.log('Tanzil: 2 framed fixtures passed and 12 malformed inputs rejected.');

import {mkdtempSync,writeFileSync,readFileSync,linkSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {createHash} from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
const dir = mkdtempSync(join(tmpdir(), 'ig-tanzil-fixture-'));
const entry = fileURLToPath(new URL('../review/tanzil/verify.mjs',import.meta.url));
const hash = bytes=>createHash('sha256').update(bytes).digest('hex');
function run(args,code,reason) {
  const r=spawnSync(process.execPath,[entry,...args],{encoding:'utf8',timeout:15000});
  assert.equal(r.status,code,r.stderr || 'unexpected exit code');
  if (code!==0) {
    assert.equal(r.stdout,'');
    assert.match(r.stderr,reason);
    return;
  }
  const v=JSON.parse(r.stdout);
  assert.equal(v.publication_authorized,false);
  assert.equal(v.authenticity,'not_established');
  assert.equal(v.scholarly_review,'pending');
  assert.equal(v.sha256,args.at(-1));
  return v;
}
try {
  const a=join(dir,'a.txt'),b=join(dir,'b.txt'),alias=join(dir,'alias.txt');
  const raw=Buffer.from('\uFEFF'+alternate.replaceAll('\n','\r\n'));
  const pin=hash(raw);
  writeFileSync(a,raw);writeFileSync(b,raw);
  assert.equal(run([a,pin],0).pair_byte_match,null);
  assert.equal(run(['--pair',a,b,pin],0).pair_byte_match,true);
  run(['--pair',a,a,pin],1,/same file/);
  linkSync(a,alias);
  run(['--pair',a,alias,pin],1,/same file/);
  run(['--pair',a,b],2,/Usage/);
  run(['--pair',a,b,'0'.repeat(64)],1,/SHA-256 mismatch/);
  for (const changed of [raw.subarray(3), Buffer.from('\uFEFF'+alternate),Buffer.from(raw).fill(0,4,5)]) {
    writeFileSync(b,changed);
    run(['--pair',a,b,pin],1,/files differ/);
  }
  const invalid=Buffer.concat([raw,Buffer.from([0xff])]);
  writeFileSync(b,invalid);
  run([b,hash(invalid)],1,/ENCODING_INVALID|encoded data/i);
  assert.deepEqual(readFileSync(a),raw);
  console.log('Tanzil: 10 CLI checks including raw-byte pair, hard link, pin, BOM, newline and UTF-8 tests passed. No publisher file used.');
} finally { rmSync(dir,{recursive:true,force:true}); }
