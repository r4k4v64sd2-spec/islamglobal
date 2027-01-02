import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {prayerTimes,METHODS} from './prayer-core.mjs';
const f=JSON.parse(readFileSync(new URL('./authority-benchmark.json',import.meta.url),'utf8'));
assert.equal(f.schema,'ig.prayer.authority-benchmark.v1');assert.equal(f.cities.length,2);assert.equal(f.asrFactor,1);assert.equal(f.highLatitude,'none');
const minute=s=>{assert.match(s,/^(?:[01]\d|2[0-3]):[0-5]\d$/);const [h,m]=s.split(':').map(Number);return h*60+m};let count=0;
for(const c of f.cities){assert.equal(c.cases.length,3);assert.ok(c.source.startsWith('https://'));for(const t of c.cases){assert.deepEqual(Object.keys(t.methods).sort(),Object.keys(METHODS).sort());for(const [method,[computed,delta]] of Object.entries(t.methods)){const got=prayerTimes({date:t.date,latitude:c.latitude,longitude:c.longitude,timeZone:c.timeZone,method,asrFactor:f.asrFactor,highLatitude:f.highLatitude});assert.equal(got.ok,true);assert.equal(got.reviewOnly,true);assert.ok(got.warnings.includes('approximate_not_official'));const actual=f.order.map(k=>got.events[k].time);assert.deepEqual(actual,computed,`${c.city}/${t.date}/${method} computed`);assert.deepEqual(actual.map((v,i)=>minute(v)-minute(t.official[i])),delta,`${c.city}/${t.date}/${method} delta`);count++;}}}
assert.equal(count,24);
for(const method of ['Diyanet','MUIS']){const c=f.cities[0]; assert.equal(prayerTimes({date:c.cases[0].date,latitude:c.latitude,longitude:c.longitude,timeZone:c.timeZone,method,asrFactor:1}).ok,false);}
console.log(`${count} sampled comparisons reproduced; NOT official parity, approval, or certification`);
