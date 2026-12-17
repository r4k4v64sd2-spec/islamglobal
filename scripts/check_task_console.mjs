import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const html=fs.readFileSync('review/globalwep-task-console.html','utf8');
const q=JSON.parse(html.match(/<script type="application\/json" id="queue-data">([\s\S]*?)<\/script>/)[1]);
const src=html.split('/* MODEL-BEGIN */')[1].split('/* MODEL-END */')[0];
const context=vm.createContext({URL});
vm.runInContext(src,context);
const m=context.buildModel(q);
assert.equal(m.tasks.length,257);assert.equal(m.owners.ChatGPT,135);assert.equal(m.owners.Qwen,122);assert.equal(m.planned,7500);
assert.equal(m.tasks.filter(t=>t.group==='vaulta_modules').length,50);assert.equal(m.tasks.filter(t=>t.id.startsWith('CM-')).length,0);
assert.equal(m.byId.get('IG-22').owner,'ChatGPT');assert.equal(m.byId.get('IG-23').owner,'Qwen');assert.equal(m.byId.get('VA-25').owner,'ChatGPT');assert.equal(m.byId.get('VA-26').owner,'Qwen');assert.equal(m.byId.get('CR-075').owner,'ChatGPT');assert.equal(m.byId.get('CR-076').owner,'Qwen');
for(const group of ['epics','islam_areas','vaulta_modules','crypto_profiles','common_modules']){const c=structuredClone(q);c[group].pop();assert.throws(()=>context.buildModel(c));}
const bad=structuredClone(q);bad.crypto_profiles[0].required_module_ids[0]='CM-99';assert.throws(()=>context.buildModel(bad));
assert.equal(context.moduleState({module_evidence:{'CM-01':{status:'verified'}}},'CM-01'),'pending');
assert.equal(context.moduleState({module_evidence:{'CM-01':{status:'not_applicable',reason:'documented'}}},'CM-01'),'na');
assert.equal(context.safeUrl('javascript:alert(1)'),null);assert.equal(context.safeUrl('https://user:pass@example.org'),null);
const revision='fixture',r={queue_blob:revision,task_id:'IG-23',reviewer:'Qwen',verdict:'approve',summary:'fixture',artifact_url:'https://example.org/review'};assert.equal(context.validateReview(r,m,revision).authenticated,false);assert.throws(()=>context.validateReview({...r,queue_blob:'other'},m,revision));assert.throws(()=>context.validateReview({...r,task_id:'CM-01'},m,revision));assert.throws(()=>context.validateReview({...r,artifact_url:'javascript:alert(1)'},m,revision));
assert.ok(html.includes('connect-src https://raw.githubusercontent.com'));assert.ok(html.includes('noindex,nofollow'));
const plan=context.executionPlan(m);assert.ok(plan.every(p=>m.byId.get(p.id).status!=='done'));assert.ok(plan.every(p=>p.verified===(m.byId.get(p.id).checkpoints||[]).filter(c=>c.status==='verified').length));const fixture=structuredClone(q);fixture.epics.find(x=>x.id==='GW-004').status='in_progress';fixture.epics.find(x=>x.id==='GW-040').status='in_progress';const before=context.executionPlan(context.buildModel(fixture));assert.equal(before[0].id,'GW-004');assert.ok(before.find(x=>x.id==='GW-040').dependencies.includes('GW-004'));fixture.epics.find(x=>x.id==='GW-004').status='done';const after=context.executionPlan(context.buildModel(fixture));assert.equal(after[0].id,'GW-040');assert.ok(!after.find(x=>x.id==='GW-040').dependencies.includes('GW-004'));assert.equal(m.tasks.filter(t=>t.evidence?.length).length,q.epics.concat(q.islam_areas,q.vaulta_modules,q.crypto_profiles).filter(t=>t.evidence?.length).length);
console.log('257 tasks, 135/122 allocation, 50 standards, 7500 checks and untrusted review gates passed');

// v9 decision intake: canonical IDs, no fabricated titles, transitive closure gates.
assert.equal(m.byId.get('CR-001').profile,'usdtglobal');
assert.equal(m.byId.get('CR-002').profile,'bnbglobal');
for(const mode of ['balanced','closure','priority']){const ranked=context.decisionRank(m,mode);assert.equal(ranked.length,m.tasks.length-m.counts.done);assert.equal(new Set(ranked.map(x=>x.id)).size,ranked.length);assert.ok(ranked.every(x=>Number.isInteger(x.score)&&x.score>=0&&x.score<=100));assert.equal(ranked[0].islam,true);assert.equal(ranked.find(x=>x.id==='GW-050').gate.state,'blocked');assert.ok(ranked.find(x=>x.id==='GW-050').gate.blocked.includes('GW-001'));}
assert.throws(()=>context.decisionRank(m,'unknown'));
const closed=structuredClone(q);closed.epics.find(t=>t.id==='GW-004').status='done';assert.ok(!context.decisionRank(context.buildModel(closed)).some(t=>t.id==='GW-004'));
const verified=structuredClone(q);verified.epics.find(t=>t.id==='GW-004').status='verified';assert.equal(context.decisionRank(context.buildModel(verified)).find(t=>t.id==='GW-040').gate.state,'gated');
const cyclic=structuredClone(q);cyclic.epics.find(t=>t.id==='GW-004').depends_on=['GW-040'];assert.throws(()=>context.buildModel(cyclic));
const dup=structuredClone(q);dup.epics.find(t=>t.id==='GW-040').depends_on=['GW-004','GW-004'];assert.throws(()=>context.buildModel(dup));
console.log('Decision rank scenarios, canonical identities, completed exclusion, transitive blocked dependencies and cycles passed.');

const dec={kind:'globalwep.decision.review.v1',queue_blob:revision,ids:['GW-004'],mode:'balanced',locked:true};
assert.equal(context.decisionRecord(dec,m,revision).publication_authorized,false);assert.throws(()=>context.decisionRecord({...dec,ids:['GW-004','GW-004']},m,revision));assert.throws(()=>context.decisionRecord({...dec,queue_blob:'wrong'},m,revision));assert.throws(()=>context.decisionRecord({...dec,ids:['CM-01']},m,revision));assert.throws(()=>context.decisionRecord({...dec,ids:[]},m,revision));assert.throws(()=>context.decisionRecord(dec,context.buildModel(closed),revision));
assert.ok(context.dependencyPaths(m,'GW-050').some(e=>e.from==='GW-001'&&e.to==='GW-031'));assert.equal(context.compareMain(q,m).changes.length,0);const wrong=structuredClone(q);wrong.crypto_profiles[0].profile='btcglobal';assert.throws(()=>context.compareMain(wrong,m));const diff=context.compareMain(closed,m);assert.equal(diff.remaining,m.tasks.length-m.counts.done-1);assert.equal(diff.changes[0].id,'GW-004');
console.log('Revision-bound local decisions, dependency edges and non-mutating main comparison passed');

// Parent completion requires every child; a ready label must not conceal unfinished children.
const childGate=structuredClone(q);childGate.epics.find(t=>t.id==='GW-004').status='done';
const childModel=context.buildModel(childGate);const parent=context.decisionRank(childModel).find(t=>t.id==='GW-010');
assert.equal(parent.gate.state,'gated');assert.equal(parent.gate.pending.filter(id=>id.startsWith('IG-')).length,44);
assert.ok(context.executionPlan(childModel).find(t=>t.id==='GW-010').dependencies.includes('IG-44'));
assert.ok(context.dependencyPaths(childModel,'GW-010').some(e=>e.from==='IG-44'&&e.to==='GW-010'));
const blockedChild=structuredClone(childGate);blockedChild.islam_areas[0].status='blocked';assert.equal(context.decisionRank(context.buildModel(blockedChild)).find(t=>t.id==='GW-010').gate.state,'blocked');
const doneChildren=structuredClone(childGate);for(const t of doneChildren.islam_areas)t.status='done';assert.equal(context.decisionRank(context.buildModel(doneChildren)).find(t=>t.id==='GW-010').gate.state,'ready');
const wrongParent=structuredClone(q);wrongParent.islam_areas[0].parent='GW-020';assert.throws(()=>context.buildModel(wrongParent));
const missingParent=structuredClone(q);delete missingParent.islam_areas[0].parent;assert.throws(()=>context.buildModel(missingParent));
const parentCycle=structuredClone(q);parentCycle.islam_areas[0].depends_on.push('GW-010');assert.throws(()=>context.buildModel(parentCycle));
console.log('Child-task closure gate, blocked child and combined dependency cycles passed');

// Verify the embedded queue is bound to the canonical Git blob, not a demo counter.
assert.match(html,/const revision="[0-9a-f]{40,64}",q=JSON.parse/);
const active=m.tasks.filter(t=>['in_progress','review','verified','done'].includes(t.status));
assert.equal(new Set(active.map(t=>t.id)).size,active.length);
assert.ok(active.every(t=>Array.isArray(t.evidence)&&t.evidence.length>0));
assert.equal(m.tasks.length,257);

// The single processed ring must not be confused with final acceptance.
const ps=context.processedSummary(m);
assert.equal(ps.total,257);assert.equal(ps.processed,m.counts.in_progress+m.counts.review+m.counts.verified+m.counts.done);assert.equal(ps.done,m.counts.done);
assert.equal(ps.percent,100*ps.processed/257);
const allOpen=structuredClone(q);for(const group of ['epics','islam_areas','vaulta_modules','crypto_profiles'])for(const row of allOpen[group])row.status='open';
assert.equal(context.processedSummary(context.buildModel(allOpen)).percent,0);
allOpen.epics[0].status='done';const one=context.processedSummary(context.buildModel(allOpen));assert.equal(one.processed,1);assert.equal(one.done,1);
assert.equal((html.match(/id="processed-ring"/g)||[]).length,1);
console.log('Processed ring count, zero baseline and final closure distinction passed');

// Static keyboard accessibility contract; browser verification separate.
assert.ok(html.includes("<main id=\"main\" tabindex=\"-1\">"));
assert.ok(html.includes("<div id=\"matrix\" class=\"scroll\" tabindex=\"0\" role=\"region\" aria-label=\"Ortak modül matrisi, kaydırılabilir tablo\"></div>"));
assert.ok(html.includes("summary:focus-visible,textarea:focus-visible,.scroll:focus-visible{"));
assert.ok(html.includes("<span id=\"matrix-page\" role=\"status\"></span>"));
