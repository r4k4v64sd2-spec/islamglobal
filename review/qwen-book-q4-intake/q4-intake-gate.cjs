'use strict';
// Independent review boundary. An intake PASS is never a release or scholarly approval.
// Inputs trustedRegistry and trustedDecisions must come from separately verified, immutable project records.
const crypto=require('node:crypto');
const MODES=Object.freeze(['digital','download','print','listen']);
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const exactHex=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x);
const has=(o,k)=>Object.hasOwn(o,k);
const nonblank=x=>typeof x==='string'&&x.trim().length>0;
const dateValid=x=>typeof x==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(x)&&!Number.isNaN(Date.parse(x))&&new Date(x).toISOString().slice(0,10)===x;
function registry(base,extension){
 if(!Array.isArray(base?.rows)||!Array.isArray(extension?.rows))throw Error('REGISTRY_MISSING');
 const ids=new Map(), tags=new Map();
 function add(iso,tag){
   if(!/^[a-z]{3}$/.test(iso)||!nonblank(tag))throw Error('REGISTRY_INVALID');
   tag=tag.toLowerCase();
   if(tags.has(tag)&&tags.get(tag)!==iso)throw Error('TAG_ID_COLLISION');
   tags.set(tag,iso);
   if(!ids.has(iso))ids.set(iso,new Set());
   ids.get(iso).add(tag);
 }
 base.rows.forEach(r=>add(r.iso6393,r.tag));
 if(ids.size!==167)throw Error('BASE_IDENTITY_COUNT');
 const extra=new Set();
 extension.rows.forEach(r=>{if(ids.has(r.iso6393)||extra.has(r.iso6393))throw Error('EXTENSION_DUPLICATE_IDENTITY');extra.add(r.iso6393);add(r.iso6393,r.proposedTag)});
 if(extra.size!==14||ids.size!==181||extension.targetDistinctIsoLanguageIds!==181)throw Error('TARGET_IDENTITY_COUNT');
 return {ids,tags};
}
function review(a, bytes, reg, trustedDecisions, today){
 const blocked=[];
 if(!a||typeof a!=='object')return {status:'BLOCKED',reasons:['ASSET_MISSING'],release:false};
 if(a.synthetic!==false)blocked.push('REAL_ASSET_NOT_ATTESTED');
 if(!nonblank(a.workId)||!nonblank(a.editionId)||!nonblank(a.volumeId))blocked.push('IDENTITY_MISSING');
 if(!MODES.includes(a.mode))blocked.push('MODE_INVALID');
 const iso=a.iso6393, tag=nonblank(a.tag)?a.tag.toLowerCase():'';
 if(!reg?.ids?.has(iso)||reg?.tags?.get(tag)!==iso)blocked.push('LANGUAGE_IDENTITY_TAG_MISMATCH');
 if(!Buffer.isBuffer(bytes)||bytes.length===0)blocked.push('FILE_BYTES_MISSING');
 else if(!exactHex(a.sha256)||sha(bytes)!==a.sha256||a.bytes!==bytes.length)blocked.push('BYTES_OR_SHA_MISMATCH');
 if(!dateValid(today))blocked.push('CHECK_DATE_INVALID');
 const required=['scholarly','rights:'+a.mode,'format:'+a.mode,'source','language'];
 if(a.kind==='translation'||a.kind==='mixed_translation_commentary')required.push('translation');
 else if(!['original_text','facsimile','commentary'].includes(a.kind))blocked.push('CONTENT_KIND_INVALID');
 if(a.mode==='listen')required.push('native_audio_review','audio_alignment');
 // Decisions cannot originate inside the Qwen manifest. Authority is a caller-controlled verified registry.
 for(const kind of required){
  const ok=Array.isArray(trustedDecisions)&&trustedDecisions.some(d=>d&&d.synthetic===false&&d.status==='approved'&&d.kind===kind&&
   d.workId===a.workId&&d.editionId===a.editionId&&d.volumeId===a.volumeId&&d.iso6393===iso&&d.tag?.toLowerCase()===tag&&
   d.mode===a.mode&&d.sha256===a.sha256&&nonblank(d.issuer)&&nonblank(d.evidenceRef)&&exactHex(d.evidenceSha256)&&
   dateValid(d.decidedAt)&&d.decidedAt<=today&&(!has(d,'expiresAt')||(dateValid(d.expiresAt)&&d.expiresAt>=today)));
  if(!ok)blocked.push('VERIFIED_DECISION_MISSING:'+kind);
 }
 return {status:blocked.length?'BLOCKED':'REVIEW_READY',reasons:blocked,release:false,credentialsVerifiedByThisModule:false};
}
function coverage(inputs,reg,trustedDecisions,today){
 // Separate mode counts. No synthetic / unverified rows, no mixed editions or volumes.
 const editions=new Map();
 for(const input of inputs??[]){
   const r=input?.asset;
   if(review(r,input?.bytes,reg,trustedDecisions,today).status!=='REVIEW_READY')continue;
   const k=JSON.stringify([r.workId,r.editionId,r.volumeId,r.iso6393]);
   if(!editions.has(k))editions.set(k,new Set());
   editions.get(k).add(r.mode);
 }
 return {target:reg.ids.size,reviewReadyVolumeIdentityRows:[...editions].map(([k,m])=>({key:JSON.parse(k),modes:MODES.filter(x=>m.has(x)),allFourModes:MODES.every(x=>m.has(x))})),workComplete:false,publicRelease:false};
}
module.exports={registry,review,coverage,sha};
