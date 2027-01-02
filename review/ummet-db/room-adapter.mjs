// Trusted backend DB connection, parameterized room precheck and atomic room transition.
export function roomAdapters(db){
 if(!db||typeof db.query!=='function')throw Error('missing database adapter');
 return Object.freeze({
  authorizeCase:async ({caseId,actorId,action})=>{
   const r=await db.query('SELECT ig_ummet_review.room_case_authorized($1::uuid,$2::uuid,$3::text) AS allowed',[caseId,actorId,action]);
   return r.rows.length===1&&r.rows[0].allowed===true;
  },
  transition:async ({caseId,actorId,expectedRevision,action,reason,outcome})=>{
   const r=await db.query('SELECT revision,visibility FROM ig_ummet_review.room_transition($1::uuid,$2::uuid,$3::bigint,$4::text,$5::text,$6::text)',[caseId,actorId,expectedRevision,action,reason,outcome]);
   if(r.rows.length!==1)throw Error('unexpected result');
   const v=r.rows[0],revision=Number(v.revision);
   if(!Number.isSafeInteger(revision)||revision<0||!['visible','hidden'].includes(v.visibility))throw Error('invalid result');
   return {revision,visibility:v.visibility};
  }
 });
}
