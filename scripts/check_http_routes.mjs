import assert from 'node:assert/strict';
import {createServer} from 'node:http';

const canonical = 'https://islamglobal.pages.dev/discover';
const routes = {
  '/curriculum-legacy': ['text/html', /id="legacy-curriculum-status"/, /href="\/akademi"/, /id="english" lang="en"/],
  '/sitemap.xml': ['application/xml', /^\s*(?:<\?xml[^>]*\?>\s*)?<urlset\b/i, /<loc>https:\/\/islamglobal\.pages\.dev\/discover<\/loc>/],
  '/llms.txt': ['text/plain', /^\s*# IslamGlobal\b/, /not completed verified lessons/],
  '/discover': ['text/html', /rel="canonical" href="https:\/\/islamglobal\.pages\.dev\/discover"/, /full lessons and translations are not yet verified/],
  '/dinle': ['text/html', /<audio\b[^>]*\bid="audio"/, /\bid="play"/],
  '/dinle.html': ['text/html', /<audio\b[^>]*\bid="audio"/, /\bid="play"/],
};
function validate(path, status, type, body) {
  const [expected, ...markers] = routes[path];
  assert.equal(status, 200, path + ': HTTP ' + status);
  const mime = type.split(';')[0].trim().toLowerCase();
  assert.ok(mime === expected || (expected === 'application/xml' && mime === 'text/xml'), path + ': MIME ' + mime);
  for (const marker of markers) assert.match(body, marker, path + ': missing route marker');
}
function validateRobots(path, origin, header) {
  const directives = header.toLowerCase().split(',').map(x=>x.trim());
  const eligible = origin === 'https://islamglobal.pages.dev' && path === '/discover';
  if (eligible) {
    assert.ok(directives.includes('index') && !directives.includes('noindex') && !directives.includes('none'), path + ': production discovery index policy');
  } else {
    assert.ok(directives.includes('noindex') || directives.includes('none'), path + ': missing noindex policy');
  }
}
async function probe(base) {
  for (const path of Object.keys(routes)) {
    const response = await fetch(new URL(path, base), {signal: AbortSignal.timeout(10000)});
    const final = new URL(response.url);
    assert.equal(final.origin, new URL(base).origin, path + ': unexpected redirect origin');
    assert.ok(final.pathname === path || (path === '/dinle.html' && final.pathname === '/dinle'), path + ': unexpected redirect path ' + final.pathname);
    validate(path, response.status, response.headers.get('content-type') || '', await response.text());
    // Local static servers do not implement Cloudflare Pages _headers.
    // Real Pages origins must enforce the release indexing policy.
    if (final.hostname === 'islamglobal.pages.dev' || final.hostname.endsWith('.islamglobal.pages.dev')) {
      validateRobots(path, final.origin, response.headers.get('x-robots-tag') || '');
    }
  }
}
const samples = {
  '/curriculum-legacy': ['text/html', '<p id="legacy-curriculum-status"></p><a href="/akademi"></a><section id="english" lang="en"></section>'],
  '/sitemap.xml': ['application/xml', '<urlset><url><loc>' + canonical + '</loc></url></urlset>'],
  '/llms.txt': ['text/plain', '# IslamGlobal\nnot completed verified lessons'],
  '/discover': ['text/html', '<link rel="canonical" href="' + canonical + '">full lessons and translations are not yet verified'],
  '/dinle': ['text/html', '<audio id="audio"></audio><button id="play">Play</button>'],
  '/dinle.html': ['text/html', '<audio id="audio"></audio><button id="play">Play</button>'],
};
async function selftest() {
  const production = 'https://islamglobal.pages.dev', preview = 'https://example.islamglobal.pages.dev';
  validateRobots('/discover', production, 'index, follow');
  validateRobots('/discover', preview, 'noindex, follow');
  validateRobots('/dinle', production, 'noindex, follow');
  assert.throws(()=>validateRobots('/discover', preview, 'index, follow'));
  assert.throws(()=>validateRobots('/discover', production, 'index, noindex'));
  assert.throws(()=>validateRobots('/dinle', production, ''));
  assert.throws(()=>validateRobots('/curriculum-legacy', production, 'index, follow'));
  console.log('Seven indexing policy assertions passed (synthetic headers).');
  for (const [path, [type, body]] of Object.entries(samples)) {
    validate(path, 200, type, body);
    assert.throws(() => validate(path, 200, 'text/html', '<html>Home</html>'));
    assert.throws(() => validate(path, 503, type, body));
  }
  let broken = false;
  const server = createServer((req, res) => {
    const [type, body] = samples[req.url] || ['text/html', 'Home'];
    res.writeHead(200, {'Content-Type': broken && req.url === '/sitemap.xml' ? 'text/html' : type});
    res.end(broken && req.url === '/sitemap.xml' ? '<html>Home</html>' : body);
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  try {
    const base = 'http://127.0.0.1:' + server.address().port;
    await probe(base);
    broken = true;
    await assert.rejects(() => probe(base), /sitemap.xml: MIME/);
  } finally { await new Promise(resolve => server.close(resolve)); }
  console.log('HTTP route checks: 18 validator cases + 2 local HTTP scenarios passed');
}
await selftest();
if (process.argv[2]) {
  await probe(process.argv[2]);
  console.log('Six route HTTP contracts passed for ' + process.argv[2] + '; audio playback and indexing are separate gates.');
}
