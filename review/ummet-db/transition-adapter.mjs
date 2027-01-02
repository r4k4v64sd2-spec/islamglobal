// Trusted backend connection must already have ig_ummet_backend role.
export function parameterizedTransition(db){
 if(!db||typeof db.query!=='function')throw Error('missing database adapter');
 return async ({caseId,actorId,expectedRevision,action,reason,outcome})=>{
  const r=await db.query('SELECT revision,visibility FROM ig_ummet_review.transition($1::uuid,$2::uuid,$3::bigint,$4::text,$5::text,$6::text)',[caseId,actorId,expectedRevision,action,reason,outcome]);
  if(!r||r.rows.length!==1)throw Error('unexpected result');
  const v=r.rows[0],revision=Number(v.revision);
  if(!Number.isSafeInteger(revision)||revision<0||!['visible','hidden'].includes(v.visibility))throw Error('invalid result');
  return {revision,visibility:v.visibility};
 };
}
