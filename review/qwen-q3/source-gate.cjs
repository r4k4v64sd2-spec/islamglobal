// Review-only import boundary. No runtime source claims, no service/API or data transfer.
const {target_iso6393,allowedTags}=require('./target-ids.json');
const target=new Set(target_iso6393);
function validateRegistry(rows){
 if(!Array.isArray(rows)||rows.length!==target.size)return {status:'BLOCKED',reason:'IDENTITY_COUNT_MISMATCH'};
 const found=new Set(),tags=new Set();
 for(const row of rows){
   if(!row||typeof row.iso6393!=='string'||!target.has(row.iso6393)||found.has(row.iso6393))return {status:'BLOCKED',reason:'IDENTITY_NOT_EXACT'};
   if(typeof row.tag!=='string'||!row.tag.trim())return {status:'BLOCKED',reason:'TAG_MISSING'};
   const tag=row.tag.toLowerCase();
   if(tags.has(tag))return {status:'BLOCKED',reason:'TAG_DUPLICATE'};
   if(!allowedTags[row.iso6393].some(t=>t.toLowerCase()===tag))return {status:'BLOCKED',reason:'TAG_IDENTITY_MISMATCH'};
   found.add(row.iso6393);tags.add(tag);
 }
 return {status:'OK_IDENTITY_ONLY',count:found.size,translation_approved:false};
}
function assessExternalFixture(record){
 // Qwen records contain simulated permissions, dates, manifests and reviewers.
 // Until independent evidence is imported through the existing ISLAMGLOBAL source-status boundary,
 // none can qualify even for metadata publication. A local manifest digest is not a source digest.
 return {status:'ABSTAIN',reason:'INDEPENDENT_SOURCE_EVIDENCE_REQUIRED',source_id:typeof record?.source_id==='string'?record.source_id:null,content_available:false,publication_approved:false};
}
module.exports={validateRegistry,assessExternalFixture};
