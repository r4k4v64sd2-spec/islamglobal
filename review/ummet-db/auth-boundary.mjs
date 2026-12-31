// Review-only server adapter, no live endpoint, identity provider or database connection.
import {jwtVerify,createRemoteJWKSet} from 'jose';
const uuid=s=>typeof s==='string'&&/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(s);
const allowedReasons=new Set(['abuse','spam','privacy','religious_misrepresentation','other']);
const headers=Object.freeze({'cache-control':'no-store','content-type':'application/json','x-content-type-options':'nosniff'});
const response=(status,body)=>Object.freeze({status,headers,body:Object.freeze(body)});
const denied=(status,error)=>response(status,{error});
const issuerOk=s=>typeof s==='string'&&/^https:\/\/[a-z0-9]+\.supabase\.co\/auth\/v1$/.test(s);
export function trustedSupabaseJWKS(issuer){
 if(!issuerOk(issuer))throw Error('untrusted issuer configuration');
 return createRemoteJWKSet(new URL(issuer+'/.well-known/jwks.json'),{timeoutDuration:5000,cooldownDuration:30000,cacheMaxAge:300000});
}
function parse(body){
 if(typeof body!=='string'||Buffer.byteLength(body,'utf8')>1024)throw Error('body');
 const v=JSON.parse(body);
 if(!v||typeof v!=='object'||Array.isArray(v))throw Error('body');
 if(Object.keys(v).some(k=>!['caseId','expectedRevision','action','reason','outcome'].includes(k)))throw Error('unknown field');
 if(!uuid(v.caseId)||!Number.isSafeInteger(v.expectedRevision)||v.expectedRevision<0||!['report','decide','appeal','resolve'].includes(v.action))throw Error('fields');
 const reason=v.reason??null,outcome=v.outcome??null;
 if(v.action==='report'&&(!allowedReasons.has(reason)||outcome!==null))throw Error('report');
 if(v.action==='appeal'&&(reason!==null||outcome!==null))throw Error('appeal');
 if(['decide','resolve'].includes(v.action)&&(!allowedReasons.has(reason)||!['hide','retain'].includes(outcome)))throw Error('decision');
 return {caseId:v.caseId,expectedRevision:v.expectedRevision,action:v.action,reason,outcome};
}
export function createModerationBoundary(config){
 const {issuer,keyResolver,allowedOrigin,verifyActiveSession,authorizeCase,consumeRateLimit,transition}=config;
 if(!issuerOk(issuer)||!(typeof keyResolver==='function'||(keyResolver&&typeof keyResolver==='object'))||typeof allowedOrigin!=='string'||!/^https:\/\/[^/]+$/.test(allowedOrigin)||
    ![verifyActiveSession,authorizeCase,consumeRateLimit,transition].every(x=>typeof x==='function'))throw Error('missing trusted server configuration');
 return async function handle(req){
  if(req.method!=='POST')return denied(405,'method_not_allowed');
  if(req.origin!==undefined&&req.origin!==null&&req.origin!==allowedOrigin)return denied(403,'origin_denied');
  if(typeof req.contentType!=='string'||!/^application\/json(?:\s*;\s*charset=utf-8)?$/i.test(req.contentType))return denied(415,'unsupported_media_type');
  let cmd;try{cmd=parse(req.body)}catch{return denied(400,'invalid_request')}
  if(typeof req.authorization!=='string'||req.authorization.length>8192||!/^Bearer [A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$/.test(req.authorization))return denied(401,'unauthenticated');
  let p;
  try{
   const {payload,protectedHeader}=await jwtVerify(req.authorization.slice(7),keyResolver,{issuer,audience:'authenticated',algorithms:['ES256','RS256'],requiredClaims:['sub','iss','aud','exp','iat','session_id','role','is_anonymous','aal'],clockTolerance:5,maxTokenAge:'1h'});
   if(!uuid(payload.sub)||!uuid(payload.session_id)||payload.role!=='authenticated'||payload.is_anonymous!==false||!['aal1','aal2'].includes(payload.aal)||typeof protectedHeader.kid!=='string'||!protectedHeader.kid)throw Error('claims');
   p=payload;
  }catch{return denied(401,'unauthenticated')}
  // A valid token alone does not prove that a session is still active.
  try{if(await verifyActiveSession({actorId:p.sub,sessionId:p.session_id,issuedAt:p.iat,expiresAt:p.exp})!==true)return denied(401,'session_not_active')}catch{return denied(503,'unavailable')}
  if(['decide','resolve'].includes(cmd.action)&&p.aal!=='aal2')return denied(403,'strong_auth_required');
  // Rate and room access use trusted server state, not user_metadata/app_metadata or request role fields.
  try{
   if(await consumeRateLimit({actorId:p.sub,sessionId:p.session_id,action:cmd.action})!==true)return denied(429,'rate_limited');
   if(await authorizeCase({actorId:p.sub,sessionId:p.session_id,caseId:cmd.caseId,action:cmd.action})!==true)return denied(403,'case_denied');
   const result=await transition({actorId:p.sub,sessionId:p.session_id,...cmd});
   if(!result||!Number.isSafeInteger(result.revision)||result.revision!==cmd.expectedRevision+1||!['visible','hidden'].includes(result.visibility))return denied(503,'unavailable');
   return response(200,{revision:result.revision,visibility:result.visibility});
  }catch{return denied(409,'operation_not_completed')}
 }
}
