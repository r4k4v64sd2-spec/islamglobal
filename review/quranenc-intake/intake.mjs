import {SURAH_COUNTS} from '../tanzil/tanzil-structure.mjs';
import {createHash} from 'node:crypto';
const sha=b=>createHash('sha256').update(b).digest('hex');
const need=(v,msg)=>{if(!v)throw Error(msg)};
const exactNum=x=>typeof x==='string'&&/^[1-9][0-9]*$/.test(x);
export function inspectCapturedSurahs(edition,capture,expectedVersion){
 need(edition&&/^[a-z0-9_]+$/.test(edition.key)&&edition.version===expectedVersion,'edition/version mismatch');
 need(Array.isArray(capture)&&capture.length===114,'114 capture files required');
 const hashes=[];let total=0;
 for(let i=0;i<114;i++){
  const c=capture[i];need(c&&c.sura===i+1&&c.editionKey===edition.key&&c.version===expectedVersion,'capture metadata mismatch');
  need(Buffer.isBuffer(c.bytes)&&c.bytes.length>0&&c.bytes.length<8*1024*1024,'raw bytes required');
  need(sha(c.bytes)===c.sha256,'raw byte hash mismatch');
  const data=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(c.bytes));
  need(Array.isArray(data.result)&&data.result.length===SURAH_COUNTS[i],'verse count');
  for(let j=0;j<data.result.length;j++){
   const row=data.result[j];need(exactNum(row.sura)&&exactNum(row.aya)&&+row.sura===i+1&&+row.aya===j+1,'coordinate mismatch');
   need(typeof row.translation==='string'&&row.translation.trim().length>0,'empty translation');
   need(typeof row.footnotes==='string'||row.footnotes===null,'footnotes field missing or invalid');
   total++;
  }
  hashes.push(c.sha256);
 }
 need(total===6236,'verse total');
 return Object.freeze({edition:edition.key,version:expectedVersion,surahs:114,verses:total,raw_file_hashes:Object.freeze(hashes),structural_status:'pass',authenticity:'not_established',independent_review:'pending',publication_authorized:false});
}
