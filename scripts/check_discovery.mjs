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
const pinnedCsp=h.match(/^  Content-Security-Policy: (.+)$/m)?.[1];
assert.match(pinnedCsp,/^default-src 'none'; frame-ancestors 'self'; base-uri 'self'; object-src 'none'; form-action 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self' https:\/\/eth\.drpc\.org https:\/\/ethereum-rpc\.publicnode\.com; media-src 'self' https:\/\/d\.quranenc\.com; worker-src 'self'; manifest-src 'self'; frame-src 'none'$/);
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
 const expected={'x-content-type-options':'nosniff','x-frame-options':'SAMEORIGIN','content-security-policy':pinnedCsp,'x-permitted-cross-domain-policies':'none','referrer-policy':'no-referrer','strict-transport-security':'max-age=31536000','cross-origin-opener-policy':'same-origin','cross-origin-resource-policy':'same-origin','permissions-policy':'camera=(), microphone=(), payment=(), geolocation=(self)','x-robots-tag':'noindex, follow'};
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
 h.replace("script-src 'self';","script-src 'self' 'unsafe-inline';"),
 h.replace("connect-src 'self'","connect-src 'self' https://raw.githubusercontent.com"),
 h.replace('  X-Frame-Options: SAMEORIGIN\n','')+'\n  X-Frame-Options: SAMEORIGIN\n',
 h+'\n/other\n  x-frame-options: DENY\n',
 h+'\n/other\n  ! content-security-policy\n',
 h+'\n/other\n  X-Robots-Tag: index, follow\n',
 h.replace('  X-Content-Type-Options: nosniff','  X-Content-Type-Options: nosniff\n  x-content-type-options: nosniff'),
 h.replace('  ! X-Robots-Tag\n',''),
 h+'\n/*\n  X-Frame-Options: SAMEORIGIN\n',
 h.replace('  Referrer-Policy: no-referrer','  Referrer-Policy: unsafe-url'),
 h.replace('  Strict-Transport-Security: max-age=31536000','  Strict-Transport-Security: max-age=0'),
 h+'\n/other\n  Cross-Origin-Resource-Policy: cross-origin\n'
];
for(const bad of badPolicies)assert.throws(()=>validateHeaderPolicy(bad));
console.log('Static global header scope and discovery exception; 12 negative regressions passed. Edge enforcement NOT tested.');

const manifest=r('discovery.json');
const curriculum=JSON.parse(r('curriculum.json'));
const cldr=JSON.parse(r('locales/current-languages.json'));
const extension=JSON.parse(r('locales/language-goal-extension.json'));
const worldwide=JSON.parse(r('locales/world-language-scope.json'));
const isoBase=new Set(cldr.rows.map(row=>row.iso6393));
const isoSupplement=new Set(extension.rows.map(row=>row.iso6393));
const distinctIso=new Set([...isoBase,...isoSupplement]);
assert.equal(cldr.rows.length,181);
assert.equal(isoBase.size,167);
assert.equal(isoSupplement.size,14);
assert.equal(distinctIso.size,181);
assert.ok([...isoSupplement].every(id=>!isoBase.has(id)));
function validateDiscoveryInventory(value){
 assert.equal(value.schemaVersion,1);
 assert.equal(value.kind,'ISLAMGLOBAL discovery and citation inventory');
 assert.equal(value.project.name,'ISLAMGLOBAL');
 assert.equal(value.project.canonicalDiscoveryUrl,base+'/discover');
 assert.equal(value.project.isAccessibleForFree,true);
 assert.deepEqual(Object.keys(value.scope).sort(),['cldrDistinctIso6393Identities','cldrLocaleEntries','curriculumAreas','fullLessonsVerified','fullTranslationsVerified','independentScholarlyReviewComplete','plannedDistinctIso6393Identities','supplementalDistinctIso6393Identities','topicHeadings','topicHeadingsAreCompletedLessons','ultimateLanguageScope','fixedLanguageLimit','initialDeliveryWaveNotFinalLimit','worldCatalogueIsSnapshotNotCeiling','worldCatalogueCompletedTranslations'].sort());
 assert.equal(value.scope.curriculumAreas,curriculum.areas.length);
 assert.equal(value.scope.topicHeadings,curriculum.areas.flatMap(area=>area.topics).length);
 assert.equal(value.scope.plannedDistinctIso6393Identities,distinctIso.size);
 assert.equal(value.scope.ultimateLanguageScope,worldwide.ultimate_scope);
 assert.equal(value.scope.fixedLanguageLimit,worldwide.fixed_target_limit);
 assert.equal(value.scope.initialDeliveryWaveNotFinalLimit,true);
 assert.equal(value.scope.worldCatalogueIsSnapshotNotCeiling,worldwide.catalog_is_snapshot_not_ceiling);
 assert.equal(value.scope.worldCatalogueCompletedTranslations,false);
 assert.equal(value.provenance.worldLanguageScope,base+'/locales/world-language-scope.json');
 assert.equal(value.navigation.filter(item=>item.url===value.provenance.worldLanguageScope).length,1);
 assert.equal(value.scope.cldrLocaleEntries,cldr.rows.length);
 assert.equal(value.scope.cldrDistinctIso6393Identities,isoBase.size);
 assert.equal(value.scope.supplementalDistinctIso6393Identities,isoSupplement.size);
 for(const key of ['topicHeadingsAreCompletedLessons','fullLessonsVerified','fullTranslationsVerified','independentScholarlyReviewComplete'])assert.equal(value.scope[key],false,key);
 assert.equal(value.indexingPolicy.productionEligibleUrl,base+'/discover');
 assert.equal(value.indexingPolicy.otherRoutesAndPreviews,'noindex');
 assert.equal(value.indexingPolicy.searchAccessIsNotTrainingPermission,true);
 assert.equal(value.indexingPolicy.trainingPolicyUrl,base+'/robots.txt');
 assert.equal(new Set(value.navigation.map(item=>item.url)).size,value.navigation.length);
 assert.ok(value.navigation.every(item=>new URL(item.url).origin===base&&typeof item.status==='string'&&item.status.length>0));
 assert.equal(value.originalReferenceDirectories.length,5);
 for(const item of value.originalReferenceDirectories){
  assert.equal(new URL(item.url).protocol,'https:');
  assert.ok(page.includes('href="'+item.url+'"'));
  assert.ok(guide.includes('('+item.url+')'));
  assert.ok(typeof item.citationType==='string'&&item.citationType.length>0);
 }
 assert.ok(value.citationGuidance.some(line=>line.includes('original source')));
 assert.ok(value.citationGuidance.some(line=>line.includes('state uncertainty')));
 assert.ok(value.citationGuidance.some(line=>line.includes('not partners')));
 assert.match(value.provenance.status,/review candidate/);
}
const parsedInventory=JSON.parse(manifest);
validateDiscoveryInventory(parsedInventory);
for(const mutate of [
 d=>d.scope.ultimateLanguageScope='initial_wave_only',
 d=>d.scope.fixedLanguageLimit=181,
 d=>d.scope.initialDeliveryWaveNotFinalLimit=false,
 d=>d.scope.worldCatalogueIsSnapshotNotCeiling=false,
 d=>d.scope.worldCatalogueCompletedTranslations=true,
 d=>d.provenance.worldLanguageScope=base+'/other',
 d=>d.scope.plannedDistinctIso6393Identities=167,
 d=>d.scope.cldrDistinctIso6393Identities=181,
 d=>d.scope.supplementalDistinctIso6393Identities=0,
 d=>d.scope.fullTranslationsVerified=true,
 d=>d.scope.topicHeadingsAreCompletedLessons=true,
 d=>d.scope.independentScholarlyReviewComplete=true,
 d=>d.indexingPolicy.productionEligibleUrl=base+'/akademi',
 d=>d.indexingPolicy.otherRoutesAndPreviews='index',
 d=>d.indexingPolicy.searchAccessIsNotTrainingPermission=false,
 d=>d.navigation[0].url='https://example.com/',
 d=>d.originalReferenceDirectories[0].url='https://example.com/',
]){
 const copy=structuredClone(parsedInventory);mutate(copy);assert.throws(()=>validateDiscoveryInventory(copy));
}
assert.ok(page.includes('All world languages are the ultimate target, without a fixed numerical limit.'));
assert.ok(guide.includes('All world languages are the ultimate target, without a fixed numerical limit.'));
assert.ok(page.includes('181 distinct ISO 639-3 language identities'));
assert.ok(guide.includes('181 distinct ISO 639-3 language identities'));
assert.ok(page.includes('href="/discovery.json"'));
assert.ok(page.includes('href="/llms.txt"'));
assert.ok(guide.includes(base+'/discovery.json'));
assert.ok(!page.includes('33 navigation languages'));
const ld=JSON.parse(page.match(/<script type="application\/ld\+json">([^<]+)<\/script>/)[1]);
assert.equal(ld['@context'],'https://schema.org');
assert.equal(ld['@type'],'WebPage');
assert.equal(ld.url,base+'/discover');
assert.equal(ld['@id'],base+'/discover#page');
assert.equal(ld.inLanguage,'en');
assert.equal(ld.isAccessibleForFree,true);
assert.equal(ld.isPartOf['@type'],'WebSite');
assert.equal(ld.isPartOf.url,base+'/');
assert.ok(!page.includes('<script src='));
assert.ok(!ld.sameAs&&!ld.aggregateRating&&!ld.author&&!ld.publisher&&!ld.isPartOf.sameAs);
const groups=robots.split(/\r?\n\s*\r?\n/).map(block=>block.split(/\r?\n/).filter(line=>!line.startsWith('#')));
function directives(name){
 const matching=groups.filter(group=>group.includes('User-agent: '+name));
 assert.equal(matching.length,1,name+' group count');
 return matching[0].filter(line=>/^(?:Allow|Disallow):/.test(line));
}
assert.deepEqual(directives('*'),['Allow: /']);
assert.deepEqual(directives('GPTBot'),['Disallow: /']);
for(const name of ['OAI-SearchBot','ChatGPT-User','Claude-SearchBot','Claude-User','PerplexityBot','Perplexity-User'])assert.deepEqual(directives(name),['Allow: /'],name);
assert.equal([...robots.matchAll(/^User-agent:\s*(.*)$/gm)].length,8,'no unexpected explicit crawler group');
console.log('Discovery inventory: canonical WebPage JSON-LD, all-world scope + 181 initial identities, 17 false-claim negative regressions, explicit search/retrieval groups and unchanged wildcard/GPTBot policy passed.');
