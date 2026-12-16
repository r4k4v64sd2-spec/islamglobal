import assert from 'node:assert/strict';
import fs from 'node:fs';
const r=p=>fs.readFileSync('site/'+p,'utf8');
const base='https://islamglobal.pages.dev';
const h=r('_headers'),robots=r('robots.txt'),sitemap=r('sitemap.xml'),page=r('discover.html'),guide=r('llms.txt');
assert.ok(h.includes('X-Robots-Tag: noindex, follow'));
assert.ok(h.includes(base+'/discover\n  ! X-Robots-Tag\n  X-Robots-Tag: index, follow'));
assert.ok(robots.includes('User-agent: OAI-SearchBot\nAllow: /'));
assert.ok(robots.includes('User-agent: GPTBot\nDisallow: /'));
assert.deepEqual([...sitemap.matchAll(/<loc>(.*?)<\/loc>/g)].map(m=>m[1]),[base+'/discover']);
assert.ok(page.includes('rel="canonical" href="'+base+'/discover"'));
assert.ok(page.includes('full lessons and translations are not yet verified'));
assert.ok(guide.includes('not completed verified lessons'));
assert.ok(!/paypal\.com|github\.com\/sponsors|adsbygoogle/i.test(page+guide));
assert.ok(r('index.html').includes('content="noindex,follow"'));
console.log('Discovery release invariants passed; verify real HTTP headers before launch.');

const legacy=r('curriculum-legacy.html');
assert.match(legacy,/<html lang="tr" dir="ltr">/);
assert.match(legacy,/id="english" lang="en"/);
assert.match(legacy,/id="legacy-curriculum-status"/);
assert.match(legacy,/content="noindex,follow"/);
assert.match(legacy,/href="\/akademi"/);
assert.match(legacy,/href="\/en"/);
assert.ok(legacy.includes('href="https://a4ede886.islamglobal.pages.dev/#curriculum"'));
assert.ok(!sitemap.includes('curriculum-legacy'));
for(const name of ['akademi','dinle','gelistirme','index','istatistik','kaynaklar','privacy','videolar']){
 const html=r(name+'.html');
 assert.match(html,/href="\/curriculum-legacy">Müfredat arşiv bilgisi/);
 assert.ok(!html.includes(base+'/curriculum-legacy'),name+' preview bypass');
}
const originals=r('originals.html');
assert.ok(originals.includes('<a href="/curriculum-legacy">Müfredat</a>'));
assert.ok(!originals.includes('href="/#curriculum"'));
console.log('Legacy curriculum information route and nine referrers verified; no claim of restoring the old curriculum.');

// Static rule scoping, not a test of actual Cloudflare edge behavior.
function validateHeaderPolicy(source){
 const blocks=new Map();let route=null;
 for(const raw of source.split(/\r?\n/)){
  const line=raw.trim();if(!line||line.startsWith('#'))continue;
  if(!/^\s/.test(raw)){if(blocks.has(line))throw Error('Duplicate route: '+line);route=line;blocks.set(route,[]);continue;}
  if(route===null)throw Error('Header outside route');
  const removal=line.match(/^!\s+([A-Za-z0-9-]+)$/),assignment=line.match(/^([A-Za-z0-9-]+):\s*(.+)$/);
  if(!removal&&!assignment)throw Error('Invalid header line: '+line);
  blocks.get(route).push({name:(removal||assignment)[1].toLowerCase(),value:removal?null:assignment[2].trim()});
 }
 const expected={'x-content-type-options':'nosniff','x-frame-options':'SAMEORIGIN','content-security-policy':"frame-ancestors 'self'; base-uri 'self'",'x-permitted-cross-domain-policies':'none','referrer-policy':'strict-origin-when-cross-origin','x-robots-tag':'noindex, follow'};
 const global=blocks.get('/*');if(!global)throw Error('Missing global rule');
 for(const [name,value] of Object.entries(expected)){
  const matches=global.filter(x=>x.name===name);
  if(matches.length!==1||matches[0].value!==value)throw Error('Invalid global '+name);
 }
 const discovery='https://islamglobal.pages.dev/discover';
 for(const [path,rows] of blocks){
  if(path==='/*')continue;
  for(const r of rows)if(Object.hasOwn(expected,r.name)&&!(path===discovery&&r.name==='x-robots-tag'))throw Error('Protected header override: '+path+' '+r.name);
 }
 const robots=blocks.get(discovery)?.filter(x=>x.name==='x-robots-tag')||[];
 if(robots.length!==2||robots[0].value!==null||robots[1].value!=='index, follow')throw Error('Invalid discovery indexing exception');
}
validateHeaderPolicy(h);
const badPolicies = [
 h.replace('  X-Frame-Options: SAMEORIGIN\n','')+'\n  X-Frame-Options: SAMEORIGIN\n',
 h+'\n/other\n  x-frame-options: DENY\n',
 h+'\n/other\n  ! content-security-policy\n',
 h+'\n/other\n  X-Robots-Tag: index, follow\n',
 h.replace('  X-Content-Type-Options: nosniff','  X-Content-Type-Options: nosniff\n  x-content-type-options: nosniff'),
 h.replace('  ! X-Robots-Tag\n',''),
 h+'\n/*\n  X-Frame-Options: SAMEORIGIN\n',
 h.replace('  Referrer-Policy: strict-origin-when-cross-origin','  Referrer-Policy: unsafe-url')
];
for(const bad of badPolicies)assert.throws(()=>validateHeaderPolicy(bad));
console.log('Static global header scope and discovery exception; 8 negative regressions passed. Edge enforcement NOT tested.');
