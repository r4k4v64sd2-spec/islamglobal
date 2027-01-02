import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { onRequest } from './functions/_middleware.js';

const routes = JSON.parse(readFileSync(new URL('./public/_routes.json', import.meta.url)));
assert.deepEqual(routes, {version:1, include:['/*'], exclude:[]});
const secret = crypto.randomUUID();
const auth = 'Basic '+btoa('review:'+secret);
let calls = 0;
function run(method, path, headers, value = secret) {
  return onRequest({
    request: new Request('https://preview.invalid'+path,{method,headers}),
    env:{PREVIEW_PASSWORD:value},
    next: async req => {
      calls++;
      assert.equal(req.headers.has('Authorization'), false);
      assert.equal(req.headers.get('Range'), 'bytes=0-1');
      return new Response('ok',{status:206,headers:{'Cache-Control':'public'}});
    }
  });
}
for (const path of ['/assets/audio.mp3','/nested/book.pdf?v=2','/sw.js','/manifest.webmanifest','/missing/','/favicon.ico']) {
  for (const method of ['GET','HEAD','OPTIONS','POST']) {
    const r = await run(method,path,{Range:'bytes=0-1',Authorization:'Bearer invalid'});
    assert.equal(r.status,401);
    assert.equal(r.headers.get('Cache-Control'),'no-store');
    assert.match(r.headers.get('WWW-Authenticate'),/^Basic/);
    assert.match(r.headers.get('X-Robots-Tag'),/noindex/);
  }
}
for (const invalid of [null,{},' '.repeat(40),'ş'.repeat(35)]) {
  assert.equal((await run('GET','/assets/audio.mp3',{Authorization:auth},invalid)).status,503);
}
assert.equal(calls,0);
const response = await run('GET','/assets/audio.mp3',{Authorization:auth,Range:'bytes=0-1'});
assert.equal(response.status,206);
assert.equal(await response.text(),'ok');
assert.equal(response.headers.get('Cache-Control'),'private, no-store');
assert.match(response.headers.get('X-Robots-Tag'),/noindex/);
assert.equal(calls,1);
console.log('PASS routes /*, 24 method/path denials, 4 invalid settings, 1 authorized range with credentials stripped');
