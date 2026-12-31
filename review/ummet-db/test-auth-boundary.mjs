import assert from 'node:assert/strict';
import {generateKeyPair,SignJWT,exportJWK,createLocalJWKSet} from 'jose';
import {createModerationBoundary,trustedSupabaseJWKS} from './auth-boundary.mjs';
const {publicKey,privateKey}=await generateKeyPair('ES256',{extractable:true});
const other=await generateKeyPair('ES256');const jwk=await exportJWK(publicKey);jwk.kid='fixture';jwk.alg='ES256';
const resolve=createLocalJWKSet({keys:[jwk]});
const issuer='https://fixture.supabase.co/auth/v1',origin='https://review.example',user='00000000-0000-4000-8000-000000000001',session='00000000-0000-4000-8000-000000000002',caseId='00000000-0000-4000-8000-000000000003';
let sessionActive=true,access=true,rate=true,failSession=false,failTransition=false,invalidResult=false,calls=[];
const build=()=>createModerationBoundary({issuer,keyResolver:resolve,allowedOrigin:origin,
 verifyActiveSession:async x=>{assert.equal(x.actorId,user);assert.equal(x.sessionId,session);if(failSession)throw Error('private');return sessionActive;},
 authorizeCase:async x=>{assert.equal(x.actorId,user);assert.equal(x.caseId,caseId);return access;},
 consumeRateLimit:async x=>{assert.equal(x.actorId,user);return rate;},
 transition:async x=>{calls.push(x);if(failTransition)throw Error('private db payload');return {revision:invalidResult?99:x.expectedRevision+1,visibility:'visible',private:'must not leak'};}
});
const handle=build();
const clock=Math.floor(Date.now()/1000);
const token=async(over={},header={},key=privateKey)=>new SignJWT({sub:user,session_id:session,iss:issuer,aud:'authenticated',role:'authenticated',is_anonymous:false,aal:'aal1',iat:clock,exp:clock+600,...over}).setProtectedHeader({alg:'ES256',kid:'fixture',...header}).sign(key);
const valid=await token();const body={caseId,expectedRevision:0,action:'report',reason:'abuse'};
const req=(t=valid,b=body,extra={})=>({method:'POST',origin,contentType:'application/json',authorization:'Bearer '+t,body:JSON.stringify(b),...extra});
let n=0;const test=async(name,fn)=>{await fn();n++;console.log('PASS',name);};
const rejection=async(r,expected)=>{let before=calls.length;const x=await handle(r);assert.equal(x.status,expected);assert.equal(calls.length,before);assert.equal(x.headers['cache-control'],'no-store');return x};
await test('trusted issuer configuration only',async()=>{assert.throws(()=>trustedSupabaseJWKS('https://example.com/auth/v1'));assert.throws(()=>createModerationBoundary({issuer,keyResolver:resolve,allowedOrigin:origin}));});
await test('signed valid JWT: actor derived from verified claim, public fields only',async()=>{const r=await handle(req());assert.equal(r.status,200);assert.deepEqual(r.body,{revision:1,visibility:'visible'});assert.equal(calls.at(-1).actorId,user);});
await test('client actor/role injection rejected',async()=>{for(const x of [{actorId:'fake'},{role:'moderator'},{user_metadata:{role:'moderator'}}])await rejection(req(valid,{...body,...x}),400);});
await test('wrong issuer and audience denied',async()=>{await rejection(req(await token({iss:'https://other.supabase.co/auth/v1'})),401);await rejection(req(await token({aud:'anon'})),401);});
await test('wrong signature and missing kid denied',async()=>{await rejection(req(await token({}, {},other.privateKey)),401);await rejection(req(await token({}, {kid:''})),401);});
await test('expired, future, missing session rejected',async()=>{await rejection(req(await token({exp:clock-100})),401);await rejection(req(await token({iat:clock+300})),401);await rejection(req(await token({session_id:null})),401);});
await test('anonymous and non-member JWT roles rejected',async()=>{await rejection(req(await token({is_anonymous:true})),401);await rejection(req(await token({role:'service_role'})),401);});
await test('missing/overlong/unsigned bearer denied',async()=>{for(const h of ['', 'Bearer abc', 'Bearer '+ 'x'.repeat(9000), 'Bearer eyJhbGciOiJub25lIn0.e30.'])await rejection(req(valid,body,{authorization:h}),401);});
await test('expired session denied even with verified JWT',async()=>{sessionActive=false;await rejection(req(),401);sessionActive=true;});
await test('session lookup failure fails closed',async()=>{failSession=true;await rejection(req(),503);failSession=false;});
await test('MFA required for moderation even when user metadata claims role',async()=>{await rejection(req(await token({user_metadata:{role:'moderator'},app_metadata:{role:'moderator'}}),{caseId,expectedRevision:0,action:'decide',reason:'abuse',outcome:'hide'}),403);});
await test('AAL2 goes to trusted downstream authorization, not client role',async()=>{const r=await handle(req(await token({aal:'aal2'}),{caseId,expectedRevision:0,action:'decide',reason:'abuse',outcome:'hide'}));assert.equal(r.status,200);assert.equal(calls.at(-1).actorId,user);});
await test('rate limiter and room authorization fail closed',async()=>{rate=false;await rejection(req(),429);rate=true;access=false;await rejection(req(),403);access=true;});
await test('bad origin, method and content type rejected',async()=>{await rejection(req(valid,body,{origin:'https://evil.example'}),403);await rejection(req(valid,body,{method:'GET'}),405);await rejection(req(valid,body,{contentType:'text/plain'}),415);});
await test('invalid case, revision, operation, oversized request, extra fields blocked',async()=>{for(const b of [{...body,caseId:'invalid'},{...body,expectedRevision:-1},{...body,reason:'fake'},{...body,action:'delete'},{...body,reason:'x'.repeat(1100)},{...body,visibility:'hidden'}])await rejection(req(valid,b),400);});
await test('backend error redacted and result shape checked',async()=>{failTransition=true;let r=await handle(req());assert.equal(r.status,409);assert(!JSON.stringify(r).includes('private'));failTransition=false;invalidResult=true;r=await handle(req());assert.equal(r.status,503);invalidResult=false;});
console.log(n+' actual asymmetric JWT/request-boundary test groups passed; no production credentials or users');
