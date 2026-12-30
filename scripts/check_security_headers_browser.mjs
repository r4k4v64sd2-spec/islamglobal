import assert from 'node:assert/strict';
import fs from 'node:fs';
import {chromium,webkit} from 'playwright';
const src=fs.readFileSync('site/_headers','utf8');
const holding=fs.readFileSync('deploy/holding-20261230/_headers','utf8');
const full=src.match(/^  Content-Security-Policy: (.+)$/m)[1];
const [hold,app]=[...holding.matchAll(/^  Content-Security-Policy: (.+)$/gm)].map(m=>m[1]);
const origin='https://security-fixture.invalid';
const html='<!doctype html><html><head><script src="/fixture.js"></script><script src="https://blocked.invalid/foreign.js"></script></head><body><img src="https://blocked.invalid/pixel.png"><iframe src="https://blocked.invalid/frame"></iframe></body></html>';
const js="window.localRan=true;Promise.all([fetch('https://blocked.invalid/secret').then(()=>false,()=>true),fetch('https://raw.githubusercontent.com/fixture').then(r=>r.ok,()=>false)]).then(r=>window.result=r);";
let checks=0;
for(const [name,type] of [['Chromium',chromium],['WebKit',webkit]]){
 const b=await type.launch({headless:true});
 try{
  for(const [mode,csp] of [['full-candidate',full],['holding',hold],['app',app]]){
   const ctx=await b.newContext(); const p=await ctx.newPage(),blocked=[],approved=[];
   await ctx.route('**/*',route=>{
    const u=new URL(route.request().url());
    if(u.host==='blocked.invalid'){blocked.push(u.pathname);return route.abort();}
    if(u.origin==='https://raw.githubusercontent.com'){approved.push(u.pathname);return route.fulfill({status:200,headers:{'Access-Control-Allow-Origin':'*'},body:'fixture'});}
    if(u.origin!==origin)return route.abort();
    if(u.pathname==='/fixture.js')return route.fulfill({status:200,contentType:'text/javascript',body:js});
    return route.fulfill({status:200,contentType:'text/html',headers:{'Content-Security-Policy':csp},body:html});
   });
   await p.goto(origin+'/test',{waitUntil:'load'});
   assert.equal(await p.evaluate(()=>!!window.localRan),mode!=='holding',name+' '+mode+' local script');
   if(mode!=='holding'){
    await p.waitForFunction(()=>Array.isArray(window.result));
    assert.deepEqual(await p.evaluate(()=>window.result),[true,mode==='full-candidate']);
   }
   assert.deepEqual(blocked,[],name+' '+mode+' forbidden resource never reaches network');
   assert.equal(approved.length,mode==='full-candidate'?1:0);
   checks++;
   await ctx.close();
  }
 }finally{await b.close();}
}
console.log(checks+' browser CSP fixture scenarios passed; all external requests intercepted, no provider runtime or live edge claim.');
