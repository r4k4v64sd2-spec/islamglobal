import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';

const downloadable = {
  '/daily-spiritual-offline.html': '../site/daily-spiritual-offline.html',
  '/ilim-irfan.html': '../site/ilim-irfan.html',
};
const exactBytes = Object.fromEntries(Object.entries(downloadable).map(([route,file]) =>
  [route, readFileSync(new URL(file,import.meta.url))]));
const digest = bytes => createHash('sha256').update(bytes).digest('hex');
const expectedThemeCount = (exactBytes['/daily-spiritual-offline.html'].toString('utf8').match(/data-daily-index="\d+"/g)||[]).length;
assert.ok(expectedThemeCount > 0, 'source daily theme count');
function verifyDownload(path,bytes) {
  if (Object.hasOwn(exactBytes,path)) {
    assert.equal(digest(bytes),digest(exactBytes[path]),path+': exact source SHA-256 mismatch');
  }
}

const canonical = 'https://islamglobal.pages.dev/discover';
const routes = {
  '/robots.txt': ['text/plain', /^User-agent: \*/m, /User-agent: GPTBot\r?\nDisallow: \//, /User-agent: OAI-SearchBot\r?\nAllow: \//],
  '/discovery.json': ['application/json', /"canonicalDiscoveryUrl"\s*:/, /"plannedDistinctIso6393Identities"\s*:/],
  '/curriculum-legacy': ['text/html', /id="legacy-curriculum-status"/, /href="\/akademi"/, /id="english" lang="en"/],
  '/sitemap.xml': ['application/xml', /^\s*(?:<\?xml[^>]*\?>\s*)?<urlset\b/i, /<loc>https:\/\/islamglobal\.pages\.dev\/discover<\/loc>/],
  '/llms.txt': ['text/plain', /^\s*# IslamGlobal\b/, /not completed verified lessons/],
  '/discover': ['text/html', /rel="canonical" href="https:\/\/islamglobal\.pages\.dev\/discover"/, /full lessons and translations are not yet verified/],
  '/dinle': ['text/html', /<audio\b[^>]*\bid="audio"/, /\bid="play"/],
  '/dinle.html': ['text/html', /<audio\b[^>]*\bid="audio"/, /\bid="play"/],
  '/world-languages': ['text/html', /id="world-results"/, /181 dil hedefi/, /src="\/world-languages\.js"/],
  '/locales/current-languages.json': ['application/json', /"rows"\s*:/],
  '/daily-spiritual.html': ['text/html', /id="daily-date"/, /id="hourly-verse"/, /download="islamglobal-gunluk-egitim.html"/, /src="\/daily-spiritual\.js"/],
  '/daily-spiritual-offline.html': ['text/html', /<h1>Günlük mânevî eğitim<\/h1>/, /Bağımsız ilmî inceleme bekleniyor/],
  '/offline-library.html': ['text/html', /<h1>Çevrimdışı kitaplık<\/h1>/, /href="\/ilim-irfan\.html" download="islamglobal-ilim-irfan.html"/],
  '/ilim-irfan.html': ['text/html', /<h1>İlim, irfan ve mârifetullah<\/h1>/, /Bağımsız ilmî inceleme bekleniyor/],
};
function validate(path, status, type, body) {
  const [expected, ...markers] = routes[path];
  assert.equal(status, 200, path + ': HTTP ' + status);
  const mime = type.split(';')[0].trim().toLowerCase();
  assert.ok(mime === expected || (expected === 'application/xml' && mime === 'text/xml'), path + ': MIME ' + mime);
  for (const marker of markers) assert.match(body, marker, path + ': missing route marker');
  if(path==='/daily-spiritual.html'||path==='/daily-spiritual-offline.html') {
    const ids=[...body.matchAll(/data-daily-index="(\d+)"/g)].map(m=>Number(m[1]));
    assert.deepEqual(ids,Array.from({length:expectedThemeCount},(_,i)=>i),path+': missing, duplicate or unordered themes');
  }
  if(Object.hasOwn(downloadable,path)) {
    assert.ok(!/<(?:script|img|iframe|link)\b|url\s*\(/i.test(body),path+': unexpected resource in standalone guide');
  }
  if(path==='/discovery.json') {
    const {schemaVersion,project,scope,indexingPolicy}=JSON.parse(body);
    assert.equal(schemaVersion,1,path+': schema version');
    assert.equal(project.canonicalDiscoveryUrl,canonical,path+': canonical discovery');
    assert.equal(scope.plannedDistinctIso6393Identities,181,path+': target count');
    for (const key of ['topicHeadingsAreCompletedLessons','fullLessonsVerified','fullTranslationsVerified','independentScholarlyReviewComplete']) assert.equal(scope[key],false,path+': false-claim guard '+key);
    assert.equal(indexingPolicy.productionEligibleUrl,canonical,path+': indexing scope');
    assert.equal(indexingPolicy.otherRoutesAndPreviews,'noindex',path+': preview indexing scope');
    assert.equal(indexingPolicy.searchAccessIsNotTrainingPermission,true,path+': training distinction');
  }
  if(path==='/locales/current-languages.json') {
    const {rows}=JSON.parse(body);
    assert.ok(Array.isArray(rows) && rows.length===181, path+': invalid target count');
    assert.equal(new Set(rows.map(r=>r.tag)).size,181,path+': duplicate locale');
    assert.ok(rows.every(r=>typeof r.tag==='string' && r.translationStatus==='not_verified'),path+': invalid target status');
  }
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
function validateSecurity(path,headers) {
  const csp=(headers.get('content-security-policy')||'').split(';').map(x=>x.trim()).filter(Boolean);
  for(const name of ['frame-ancestors','base-uri']) {
    const matches=csp.filter(x=>x.split(/\s+/)[0].toLowerCase()===name);
    assert.deepEqual(matches,[name+" 'self'"],path+': missing or ambiguous '+name);
  }
  for(const [name,value] of [['x-frame-options','sameorigin'],['x-content-type-options','nosniff'],['x-permitted-cross-domain-policies','none'],['referrer-policy','strict-origin-when-cross-origin']]) assert.equal((headers.get(name)||'').trim().toLowerCase(),value,path+': invalid '+name);
}
async function probe(base,verifyBytes=false) {
  for (const path of Object.keys(routes)) {
    const response = await fetch(new URL(path, base), {signal: AbortSignal.timeout(10000)});
    const final = new URL(response.url);
    assert.equal(final.origin, new URL(base).origin, path + ': unexpected redirect origin');
    // Pages may canonicalize .html to the same clean route, but not to a different page.
    assert.ok(final.pathname === path || (path.endsWith('.html') && final.pathname === path.slice(0,-5)), path + ': unexpected redirect path ' + final.pathname);
    const bytes=Buffer.from(await response.arrayBuffer());
    validate(path,response.status,response.headers.get('content-type')||'',bytes.toString('utf8'));
    if(verifyBytes) verifyDownload(path,bytes);
    // Local static servers do not implement Cloudflare Pages _headers.
    // Real Pages origins must enforce the release indexing policy.
    if (final.hostname === 'islamglobal.pages.dev' || final.hostname.endsWith('.islamglobal.pages.dev')) {
      validateRobots(path, final.origin, response.headers.get('x-robots-tag') || '');
      validateSecurity(path,response.headers);
    }
  }
}
const themeFixture=Array.from({length:expectedThemeCount},(_,i)=>'<section data-daily-index="'+i+'"></section>').join('');
const samples = {
  '/robots.txt': ['text/plain', 'User-agent: *\nAllow: /\n\nUser-agent: OAI-SearchBot\nAllow: /\n\nUser-agent: GPTBot\nDisallow: /\n'],
  '/discovery.json': ['application/json', JSON.stringify({"schemaVersion":1,"project":{"canonicalDiscoveryUrl":"https://islamglobal.pages.dev/discover"},"scope":{"plannedDistinctIso6393Identities":181,"topicHeadingsAreCompletedLessons":false,"fullLessonsVerified":false,"fullTranslationsVerified":false,"independentScholarlyReviewComplete":false},"indexingPolicy":{"productionEligibleUrl":"https://islamglobal.pages.dev/discover","otherRoutesAndPreviews":"noindex","searchAccessIsNotTrainingPermission":true}})],
  '/curriculum-legacy': ['text/html', '<p id="legacy-curriculum-status"></p><a href="/akademi"></a><section id="english" lang="en"></section>'],
  '/sitemap.xml': ['application/xml', '<urlset><url><loc>' + canonical + '</loc></url></urlset>'],
  '/llms.txt': ['text/plain', '# IslamGlobal\nnot completed verified lessons'],
  '/discover': ['text/html', '<link rel="canonical" href="' + canonical + '">full lessons and translations are not yet verified'],
  '/dinle': ['text/html', '<audio id="audio"></audio><button id="play">Play</button>'],
  '/dinle.html': ['text/html', '<audio id="audio"></audio><button id="play">Play</button>'],
  '/world-languages': ['text/html', '<h1>181 dil hedefi</h1><ol id="world-results"></ol><script src="/world-languages.js"></script>'],
  '/locales/current-languages.json': ['application/json', JSON.stringify({rows:Array.from({length:181},(_,i)=>({tag:'synthetic-'+i,translationStatus:'not_verified'}))})],
  '/daily-spiritual.html': ['text/html','<p id="daily-date"></p><p id="hourly-verse"></p><a download="islamglobal-gunluk-egitim.html"></a><script src="/daily-spiritual.js"></script>'+themeFixture],
  '/daily-spiritual-offline.html': ['text/html','<h1>Günlük mânevî eğitim</h1>Bağımsız ilmî inceleme bekleniyor'+themeFixture],
  '/offline-library.html': ['text/html','<h1>Çevrimdışı kitaplık</h1><a href="/ilim-irfan.html" download="islamglobal-ilim-irfan.html"></a>'],
  '/ilim-irfan.html': ['text/html','<h1>İlim, irfan ve mârifetullah</h1>Bağımsız ilmî inceleme bekleniyor'],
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
  const goodHeaders={'content-security-policy':"frame-ancestors 'self'; base-uri 'self'",'x-frame-options':'SAMEORIGIN','x-content-type-options':'nosniff','x-permitted-cross-domain-policies':'none','referrer-policy':'strict-origin-when-cross-origin'};
  validateSecurity('/world-languages',new Headers(goodHeaders));
  for(const key of Object.keys(goodHeaders)){const bad={...goodHeaders};delete bad[key];assert.throws(()=>validateSecurity('/world-languages',new Headers(bad)));}
  assert.throws(()=>validateSecurity('/world-languages',new Headers({...goodHeaders,'content-security-policy':"frame-ancestors 'self'; frame-ancestors *; base-uri 'self'"})));
  const discovery=JSON.parse(samples['/discovery.json'][1]);
  for(const mutate of [x=>x.scope.fullTranslationsVerified=true,x=>x.scope.plannedDistinctIso6393Identities=167,x=>x.indexingPolicy.otherRoutesAndPreviews='index',x=>x.indexingPolicy.searchAccessIsNotTrainingPermission=false]){const copy=structuredClone(discovery);mutate(copy);assert.throws(()=>validate('/discovery.json',200,'application/json',JSON.stringify(copy)));}
  const catalog=JSON.parse(samples['/locales/current-languages.json'][1]);
  for(const mutate of [x=>x.rows.pop(),x=>x.rows[0].tag=x.rows[1].tag,x=>x.rows[0].translationStatus='verified']){const copy=structuredClone(catalog);mutate(copy);assert.throws(()=>validate('/locales/current-languages.json',200,'application/json',JSON.stringify(copy)));}
  console.log('Security header and catalogue negative regressions passed (synthetic fixtures).');
  for (const [path, [type, body]] of Object.entries(samples)) {
    validate(path, 200, type, body);
    assert.throws(() => validate(path, 200, 'text/html', '<html>Home</html>'));
    assert.throws(() => validate(path, 503, type, body));
  }
  for(const path of Object.keys(downloadable)) {
    verifyDownload(path,exactBytes[path]);
    assert.throws(()=>verifyDownload(path,Buffer.concat([exactBytes[path],Buffer.from(' ')])),/SHA-256 mismatch/);
    assert.throws(()=>validate(path,200,'text/html',samples[path][1]+'<script src="/unexpected.js"></script>'),/unexpected resource/);
  }
  for(const path of ['/daily-spiritual.html','/daily-spiritual-offline.html']) {
    assert.throws(()=>validate(path,200,'text/html',samples[path][1].replace('data-daily-index="0"','data-daily-index="9999"')),/themes/);
  }
  console.log('Download hash, standalone resource and daily theme negative regressions passed.');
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
  console.log('HTTP route checks: all route validator cases + 2 local HTTP scenarios passed');
}
await selftest();
if (process.argv[2]) {
  await probe(process.argv[2],true);
  console.log(Object.keys(routes).length+' route HTTP contracts and two exact source download SHA-256 checks passed for '+process.argv[2]+'; physical devices, audio playback, scholarly approval and rollback are separate gates.');
}
