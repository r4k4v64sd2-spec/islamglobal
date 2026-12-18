import {readFileSync,statSync} from 'node:fs';
import {createHash,timingSafeEqual} from 'node:crypto';
import {inspectNumberedText} from './tanzil-structure.mjs';
const [file,pin,...extra]=process.argv.slice(2);
if(!file||!pin||extra.length||!/^[a-f0-9]{64}$/i.test(pin)){
 console.error('Usage: node review/tanzil/verify.mjs <official-numbered-uthmani-txt> <independently-recorded-sha256>');process.exit(2);
}
try{
 const stat=statSync(file);if(!stat.isFile()||stat.size>8*1024*1024||stat.size===0)throw Error('invalid file size or type');
 const bytes=readFileSync(file),digest=createHash('sha256').update(bytes).digest('hex');
 if(!timingSafeEqual(Buffer.from(digest,'hex'),Buffer.from(pin,'hex')))throw Error('SHA-256 mismatch');
 const text=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(bytes);
 // A BOM is not part of verse text; preserve it in the original file and hash.
 const summary=inspectNumberedText(text.startsWith('\uFEFF')?text.slice(1):text);
 console.log(JSON.stringify({...summary,sha256:digest,bytes:bytes.length,hash_matches_supplied_pin:true,provenance:'requires independent acquisition evidence',publication_authorized:false},null,2));
}catch(e){console.error('Rejected: '+e.message);process.exitCode=1;}
