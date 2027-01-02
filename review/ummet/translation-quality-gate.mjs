// Review-only quality-gate model. Credentials and review records MUST originate in a trusted server.
const fields=['meaning','negation_consent','numbers_time','terminology','tone','script'];
const need=(v,msg)=>{if(!v)throw Error(msg);};
const txt=x=>typeof x==='string'&&x.trim().length>0&&[...x].length<=1000;
const hex=x=>typeof x==='string'&&/^[0-9a-f]{64}$/.test(x);
export function matrix(languages,cases){
 const ids=new Set(languages);
 need(ids.size===181&&languages.length===181&&ids.has('eng')&&[...ids].every(x=>/^[a-z]{3}$/.test(x)),'exact language inventory');
 need(cases.length===12&&new Set(cases.map(x=>x.id)).size===12&&cases.every(x=>x.source_lang==='eng'&&txt(x.source_text)&&hex(x.source_sha256)),'exact synthetic case inventory');
 const rows=[];
 for(const lang of [...ids].filter(x=>x!=='eng').sort())for(const c of cases){
   rows.push(Object.freeze({source:'eng',target:lang,caseId:c.id,sourceText:c.source_text,sourceHash:c.source_sha256,kind:'synthetic_chat',status:'awaiting_review'}));
   rows.push(Object.freeze({source:lang,target:'eng',caseId:c.id,sourceText:null,sourceHash:null,kind:'synthetic_chat',status:'awaiting_source_and_review'}));
 }
 return Object.freeze(rows);
}
// Evidence cannot release a message. This evaluates fixed synthetic benchmark fixtures only.
// trustedReviewer(id, source, target) must use the real independent credential registry.
export function evaluatePair(source,target,modelHash,rows,observations,reviews,trustedReviewer,verifyDigest){
 need(source!==target&&hex(modelHash)&&typeof trustedReviewer==='function'&&typeof verifyDigest==='function','pair or model invalid');
 const expected=rows.filter(r=>r.source===source&&r.target===target);
 need(expected.length===12,'unknown pair');
 const details=[];
 for(const slot of expected){
  const observed=observations.filter(o=>o.source===source&&o.target===target&&o.caseId===slot.caseId&&o.modelHash===modelHash);
  let reason='pending_evidence';
  if(observed.length===1){
   const o=observed[0];
   if(o.kind==='synthetic_chat'&&txt(o.sourceText)&&txt(o.output)&&hex(o.sourceHash)&&hex(o.outputHash)&&verifyDigest(o.sourceText,o.sourceHash)===true&&verifyDigest(o.output,o.outputHash)===true&&
      (slot.sourceText===null||(slot.sourceText===o.sourceText&&slot.sourceHash===o.sourceHash))){
    const relevant=reviews.filter(r=>r.source===source&&r.target===target&&r.caseId===slot.caseId&&r.modelHash===modelHash&&
      r.sourceText===o.sourceText&&r.sourceHash===o.sourceHash&&r.output===o.output&&r.outputHash===o.outputHash&&typeof r.reviewerId==='string'&&trustedReviewer(r.reviewerId,source,target)===true);
    const unique=new Set(relevant.map(r=>r.reviewerId));
    const valid=r=>r.verdict==='pass'&&fields.every(k=>r.rubric?.[k]===true)&&r.conflictOfInterest===false;
    // Any credible failure or duplicate conflicting review prevents pass.
    if(relevant.some(r=>!valid(r)))reason='review_failed';
    else if(unique.size>=2&&relevant.length===unique.size)reason='review_pass';
    else reason='pending_independent_review';
   }else reason='invalid_evidence';
  }else if(observed.length>1)reason='ambiguous_evidence';
  details.push(Object.freeze({caseId:slot.caseId,status:reason}));
 }
 const approved=details.every(d=>d.status==='review_pass');
 return Object.freeze({source,target,modelHash,fixtureCount:12,reviewedPass:details.filter(d=>d.status==='review_pass').length,benchmarkPass:approved,productionReady:false,details:Object.freeze(details)});
}
