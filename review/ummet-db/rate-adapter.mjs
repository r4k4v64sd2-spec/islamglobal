import {roomAdapters} from './room-adapter.mjs';
// db must use autocommit for consumeRateLimit; never wrap attempt and transition together.
export function rateProtectedRoomAdapters(db){
 const room=roomAdapters(db);
 return Object.freeze({
  authorizeCase:room.authorizeCase,
  consumeRateLimit:async ({actorId,action})=>{
   const r=await db.query('SELECT ig_ummet_review.consume_attempt($1::uuid,$2::text) AS allowed',[actorId,action]);
   return r.rows.length===1&&r.rows[0].allowed===true;
  },
  transition:async ({caseId,actorId,expectedRevision,action,reason,outcome})=>{
   const r=await db.query('SELECT revision,visibility FROM ig_ummet_review.limited_room_transition($1::uuid,$2::uuid,$3::bigint,$4::text,$5::text,$6::text)',[caseId,actorId,expectedRevision,action,reason,outcome]);
   if(r.rows.length!==1)throw Error('unexpected result');
   const v=r.rows[0],revision=Number(v.revision);
   if(!Number.isSafeInteger(revision)||revision<0||!['visible','hidden'].includes(v.visibility))throw Error('invalid result');
   return {revision,visibility:v.visibility};
  }
 });
}
