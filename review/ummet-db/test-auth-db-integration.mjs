import {PGlite} from '@electric-sql/pglite';
import {generateKeyPair,SignJWT,exportJWK,createLocalJWKSet} from 'jose';
import fs from 'node:fs';import assert from 'node:assert/strict';
import {createModerationBoundary} from './auth-boundary.mjs';
import {parameterizedTransition} from './transition-adapter.mjs';
const db=new PGlite();await db.exec(fs.readFileSync(new URL('./schema.sql',import.meta.url),'utf8'));
const ids=n=>'00000000-0000-4000-8000-'+String(n).padStart(12,'0'),author=ids(1),reporter=ids(2),mod=ids(3),appealMod=ids(4),caseId=ids(100),session=ids(999);
await db.exec('SET ROLE ig_ummet_owner');
await db.query("INSERT INTO ig_ummet_review.language_registry(id) VALUES('tur')");
for(const [id,role] of [[author,'member'],[reporter,'member'],[mod,'moderator'],[appealMod,'moderator']])await db.query('INSERT INTO ig_ummet_review.actor_registry(id,role) VALUES($1,$2)',[id,role]);
await db.exec('RESET ROLE;SET ROLE ig_ummet_backend');
await db.query('SELECT * FROM ig_ummet_review.create_case($1,$2,$3,$4)',[caseId,author,'tur',1]);
const {publicKey,privateKey}=await generateKeyPair('ES256',{extractable:true}),jwk=await exportJWK(publicKey);jwk.alg='ES256';jwk.kid='review';
const issuer='https://fixture.supabase.co/auth/v1';const origin='https://review.example';
const handle=createModerationBoundary({issuer,keyResolver:createLocalJWKSet({keys:[jwk]}),allowedOrigin:origin,
 verifyActiveSession:async x=>x.sessionId===session&&[author,reporter,mod,appealMod].includes(x.actorId),
 consumeRateLimit:async()=>true,authorizeCase:async x=>x.caseId===caseId,transition:parameterizedTransition(db)});
const tok=(actor,aal='aal1')=>new SignJWT({session_id:session,role:'authenticated',is_anonymous:false,aal}).setSubject(actor).setIssuer(issuer).setAudience('authenticated').setIssuedAt().setExpirationTime('5m').setProtectedHeader({alg:'ES256',kid:'review'}).sign(privateKey);
const go=async(actor,expectedRevision,action,reason=null,outcome=null,aal='aal1')=>handle({method:'POST',origin,contentType:'application/json',authorization:'Bearer '+await tok(actor,aal),body:JSON.stringify({caseId,expectedRevision,action,reason,outcome})});
let n=0;const test=async(name,fn)=>{await fn();n++;console.log('PASS',name)};
await test('signed real report goes through parameterized SQL and remains visible',async()=>assert.deepEqual((await go(reporter,0,'report','abuse')).body,{revision:1,visibility:'visible'}));
await test('member cannot hide even after AAL2',async()=>assert.equal((await go(reporter,1,'decide','abuse','hide','aal2')).status,409));
await test('moderator requires AAL2, then DB hides',async()=>{assert.equal((await go(mod,1,'decide','abuse','hide')).status,403);assert.deepEqual((await go(mod,1,'decide','abuse','hide','aal2')).body,{revision:2,visibility:'hidden'})});
await test('stale authenticated operation rejected by DB',async()=>assert.equal((await go(appealMod,1,'decide','abuse','retain','aal2')).status,409));
await test('author can appeal; first reviewer cannot resolve; independent review restores',async()=>{assert.deepEqual((await go(author,2,'appeal')).body,{revision:3,visibility:'hidden'});assert.equal((await go(mod,3,'resolve','other','retain','aal2')).status,409);assert.deepEqual((await go(appealMod,3,'resolve','other','retain','aal2')).body,{revision:4,visibility:'visible'});});
console.log(n+' signed JWT-to-real SQL integration test groups passed; mocked session/room/rate registries');await db.close();
