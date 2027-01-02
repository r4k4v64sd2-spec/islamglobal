const allowed=async(db,statement,params)=>{
 const r=await db.query(statement,params);
 return r.rows.length===1&&r.rows[0].allowed===true;
};
// Trusted backend, not a browser client. Attempts are autocommit.
export function sessionProtectedRoomAdapters(db){
 if(!db||typeof db.query!=='function')throw Error('missing database adapter');
 return Object.freeze({
  verifyActiveSession:({actorId,sessionId})=>allowed(db,'SELECT ig_ummet_review.lock_active_session($1::uuid,$2::uuid) AS allowed',[actorId,sessionId]),
  consumeRateLimit:({actorId,sessionId,action})=>allowed(db,'SELECT ig_ummet_review.session_attempt($1::uuid,$2::uuid,$3::text) AS allowed',[actorId,sessionId,action]),
  authorizeCase:({caseId,actorId,sessionId,action})=>allowed(db,'SELECT ig_ummet_review.session_case_authorized($1::uuid,$2::uuid,$3::uuid,$4::text) AS allowed',[caseId,actorId,sessionId,action]),
  transition:async({caseId,actorId,sessionId,expectedRevision,action,reason,outcome})=>{
   const r=await db.query('SELECT revision,visibility FROM ig_ummet_review.session_room_transition($1::uuid,$2::uuid,$3::uuid,$4::bigint,$5::text,$6::text,$7::text)',[caseId,actorId,sessionId,expectedRevision,action,reason,outcome]);
   if(r.rows.length!==1)throw Error('unexpected result');
   const v=r.rows[0],revision=Number(v.revision);
   if(!Number.isSafeInteger(revision)||revision<0||!['visible','hidden'].includes(v.visibility))throw Error('invalid result');
   return {revision,visibility:v.visibility};
  }
 });
}
