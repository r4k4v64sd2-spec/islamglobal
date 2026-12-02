import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
const manifest=JSON.parse(await fs.readFile(new URL('./manifest.json', import.meta.url),'utf8'));
assert.equal(manifest.sources.length,15);
assert.equal(new Set(manifest.sources.map(x=>x.name)).size,15);
for(const entry of manifest.sources){
 test(entry.name+' archived source',async()=>{
  const worker=(await import('./'+entry.name+'.mjs')).default;
  const request=(path,method='GET')=>new Request('https://example.invalid'+path,{method});
  const home=await worker.fetch(request('/'));
  assert.equal(home.status,200);
  assert.match(home.headers.get('X-Robots-Tag'),/noindex/);
  assert.match(home.headers.get('Content-Security-Policy'),/default-src 'none'/);
  assert.ok((await home.text()).includes(entry.symbol+'GLOBAL'));
  const health=await(await worker.fetch(request('/health'))).json();
  assert.equal(health.asset,entry.symbol);
  const profile=await(await worker.fetch(request('/api/v1/profile'))).json();
  assert.equal(profile.symbol,entry.symbol);
  assert.equal(profile.holder_snapshot,null);
  assert.equal(profile.supply,null);
  assert.equal(profile.market,null);
  assert.equal((await worker.fetch(request('/unknown'))).status,404);
  assert.equal((await worker.fetch(request('/','POST'))).status,405);
 });
}
