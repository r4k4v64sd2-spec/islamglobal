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
console.log('Legacy curriculum information route and eight referrers verified; no claim of restoring the old curriculum.');

// Verify the global static response policy; actual edge headers still need preview/production readback.
const globalHeaders=h.split(/\r?\n/).slice(1).filter(line=>/^  \S/.test(line));
assert.ok(h.startsWith('/*\n'));
assert.ok(globalHeaders.includes('  X-Content-Type-Options: nosniff'));
assert.ok(globalHeaders.includes('  X-Frame-Options: SAMEORIGIN'));
assert.ok(globalHeaders.includes("  Content-Security-Policy: frame-ancestors 'self'; base-uri 'self'"));
assert.ok(globalHeaders.includes('  X-Permitted-Cross-Domain-Policies: none'));
assert.ok(!/^\s*!\s*(X-Frame-Options|Content-Security-Policy|X-Permitted-Cross-Domain-Policies)/im.test(h));
console.log('Static anti-framing and base-URI policy verified; edge enforcement NOT tested.');
