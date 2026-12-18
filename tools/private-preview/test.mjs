import assert from 'node:assert/strict';
import {onRequest} from './_middleware.mjs';
assert.ok(globalThis.crypto?.subtle, 'Node 22 Web Crypto required');
const password='test-only-credential-not-for-deployment-123';
let calls=0;
async function run(path,auth,env={PREVIEW_PASSWORD:password}){return onRequest({request:new Request('https://preview.example'+path,{headers:auth?{Authorization:auth}:{}}),env,next:async()=>{calls++;return new Response('private asset')}})}
for(const path of ['/','/book.pdf','/data.json','/app.js','/index.html']){assert.equal((await run(path)).status,401);assert.equal((await run(path,'Basic '+btoa('review:wrong'))).status,401);}
assert.equal((await run('/',null,{})).status,503);assert.equal((await run('/',null,{PREVIEW_PASSWORD:'short'})).status,503);assert.equal(calls,0);
const r=await run('/book.pdf','Basic '+btoa('review:'+password));assert.equal(r.status,200);assert.equal(r.headers.get('Cache-Control'),'private, no-store');assert.equal(calls,1);console.log('PASS: 12 denial cases, authorized asset and cache policy');
