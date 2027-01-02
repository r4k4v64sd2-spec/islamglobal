import assert from 'node:assert/strict';
import {Client} from '@modelcontextprotocol/sdk/client/index.js';
import {StreamableHTTPClientTransport} from '@modelcontextprotocol/sdk/client/streamableHttp.js';
import worker from './worker.bundle.mjs';
import fs from 'node:fs';
const records=JSON.parse(fs.readFileSync(new URL('./records.generated.json',import.meta.url)));
const env={MCP_CANONICAL_HOST:'review.example'};
const url='https://review.example/mcp';
const run=(path,options={},e=env)=>worker.fetch(new Request('https://review.example'+path,options),e);
const fetcher=(input,init)=>worker.fetch(new Request(input,init),env);
const client=new Client({name:'ISLAMGLOBAL edge review',version:'1.0.0'});
let n=0;
const check=(name,test)=>{assert.ok(test,name);n++;};
await client.connect(new StreamableHTTPClientTransport(new URL(url),{fetch:fetcher}));
const {tools}=await client.listTools();
check('exact two read-only tools',tools.length===2&&tools.every(t=>t.annotations.readOnlyHint===true&&t.annotations.destructiveHint===false));
for(const row of records){
  const r=await client.callTool({name:'fetch',arguments:{id:row.id}});
  assert.deepEqual(r.structuredContent,Object.fromEntries(Object.entries(row).filter(([k])=>k!=='aliases')));
  assert.deepEqual(JSON.parse(r.content[0].text),r.structuredContent);
  n++;
}
for(const [query,id] of [['Türkçe','language-tur'],['181 dil','language-overview'],['iso eng','language-eng'],['Kurdish','language-kur'],['العربية','language-ara'],['all languages','language-overview'],['tüm diller','language-overview'],['dünya dilleri','language-overview'],['Dünyanın bütün dillerinde tamamlandı mı?','language-overview']]){
  const r=await client.callTool({name:'search',arguments:{query}});
  check(query,r.structuredContent?.results.some(x=>x.id===id));
}
const scope=await client.callTool({name:'fetch',arguments:{id:'language-overview'}});
check('global access is goal, not proof of completion',scope.structuredContent?.metadata.snapshot_scope==='initial_wave_public_ledger_only'&&scope.structuredContent.metadata.ultimate_goal==='all_world_languages_no_fixed_ceiling'&&scope.structuredContent.metadata.worldwide_coverage_verified===false);
for(const query of ['iso engdummy','diso eng','iso eng-xyz']){
  const result=await client.callTool({name:'search',arguments:{query}});
  check('partial ISO token rejected',!result.structuredContent?.results.some(x=>x.id==='language-eng'));
}
for(const query of ['','a'.repeat(161)]){
  const r=await client.callTool({name:'search',arguments:{query}});
  check('invalid query',r.isError);
}
for(const id of ['../../private','https://outside.example','language-zzz']){
  const r=await client.callTool({name:'fetch',arguments:{id}});
  check('unknown or unsafe ID',r.isError);
}
const r=await client.callTool({name:'search',arguments:{query:'How many verses prove this religious ruling?'}});
check('no religious answers',r.structuredContent.results.length===0);
check('unconfigured host',(await run('/health',{},{})).status===403);
check('bad host',(await run('/health',{headers:{Host:'evil.example'}})).status===403);
check('bad origin',(await run('/health',{headers:{Origin:'https://evil.example'}})).status===403);
check('other path',(await run('/admin')).status===404);
check('query rejected',(await run('/health?query=private')).status===400);
check('unconfigured verification',(await run('/.well-known/openai-apps-challenge')).status===404);
check('exact test-only token',await (await run('/.well-known/openai-apps-challenge',{}, {...env,OPENAI_APPS_CHALLENGE:'fixture-only'})).text()==='fixture-only');
check('health',(await (await run('/health')).json()).records===185);
check('no GET sessions',(await run('/mcp')).status===405);
const headers={'Content-Type':'application/json','Accept':'application/json, text/event-stream'};
check('oversized body',(await run('/mcp',{method:'POST',headers,body:JSON.stringify({a:'x'.repeat(17000)})})).status===413);
check('malformed JSON',(await run('/mcp',{method:'POST',headers,body:'!'})).status===400);
await client.close();
console.log(n+' edge MCP checks passed (SDK client against generated Worker bundle; not deployed).');
