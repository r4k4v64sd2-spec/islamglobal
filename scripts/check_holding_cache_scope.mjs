import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
const filename=process.argv[2]||new URL('../deploy/holding-20261230/app/sw.js',import.meta.url);
const script=fs.readFileSync(filename,'utf8');
const origin='https://local.invalid';
let handlers={},active=null,globalReads=0,networkResult=null,own=new Map();
const cache={
 addAll:async()=>{}, match:async(path)=>own.get(path)
};
const context={
 URL,Response,
 self:{location:{origin},addEventListener:(type,fn)=>handlers[type]=fn},
 caches:{open:async name=>{active=name;return cache},match:async()=>{globalReads++;return new Response('unrelated stale cache')},keys:async()=>[],delete:async()=>true},
 fetch:async()=>{if(networkResult)return networkResult;throw new Error('offline')}
};
vm.runInNewContext(script,context);
async function navigate(path,mode='navigate',method='GET'){
 let response;handlers.fetch({request:{url:origin+path,mode,method},respondWith:p=>response=p});
 return response===undefined?null:await response;
}
own.set('/app/compact.html',new Response('approved own cache'));
assert.equal(await (await navigate('/app/compact')).text(),'approved own cache');
assert.ok(active.startsWith('ig-holding-app-'));
assert.equal(globalReads,0);
own.clear();
const miss=await navigate('/app/tv');
assert.equal(miss.type,'error');
assert.equal(globalReads,0);
own.set('/app/device-nav.js',new Response('approved local script'));
assert.equal(await (await navigate('/app/device-nav.js','cors')).text(),'approved local script');
assert.equal(await navigate('/app/unknown','cors'),null);
assert.equal(await navigate('/app/compact','navigate','POST'),null);
networkResult=new Response('fresh network');
assert.equal(await (await navigate('/app/')).text(),'fresh network');
assert.equal(globalReads,0);
console.log('PASS cache only scoped; missing fallback fail closed; allowlisted static, non-GET, unknown and network unchanged');
