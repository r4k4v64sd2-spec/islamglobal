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
