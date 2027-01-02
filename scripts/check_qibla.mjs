import assert from 'node:assert/strict';
import {qiblaBearing,KAABA} from '../review/qibla/qibla-core.mjs';
const delta=(a,b)=>Math.abs((a-b+540)%360-180);
const rad=Math.PI/180;
const point=(p,l)=>[Math.cos(p*rad)*Math.cos(l*rad),Math.cos(p*rad)*Math.sin(l*rad),Math.sin(p*rad)];
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
function reference(p,l){const pos=point(p,l),dest=point(KAABA.latitude,KAABA.longitude),proj=dot(pos,dest),tangent=dest.map((v,i)=>v-proj*pos[i]),north=[-Math.sin(p*rad)*Math.cos(l*rad),-Math.sin(p*rad)*Math.sin(l*rad),Math.cos(p*rad)],east=[-Math.sin(l*rad),Math.cos(l*rad),0];return (Math.atan2(dot(tangent,east),dot(tangent,north))/rad+360)%360;}
let checked=0;
for(let p=-80;p<=80;p+=10)for(let l=-180;l<=180;l+=15){const x=qiblaBearing(p,l);assert.ok(x.ok);assert.ok(delta(x.degrees,reference(p,l))<1e-8);checked++;}
for(const [p,l,reason] of [[90,0,'pole'],[-90,0,'pole'],[KAABA.latitude,KAABA.longitude,'near_kaaba'],[-KAABA.latitude,KAABA.longitude-180,'near_antipode'],[91,0,'invalid'],[0,181,'invalid'],[NaN,0,'invalid'],['0',0,'invalid']])assert.equal(qiblaBearing(p,l).reason,reason);
assert.equal(qiblaBearing(40,29,2000).reason,'low_accuracy');
assert.equal(qiblaBearing(40,29,-1).reason,'invalid');
assert.equal(qiblaBearing(KAABA.latitude+.005,KAABA.longitude).reason,'near_kaaba');
assert.equal(qiblaBearing(-KAABA.latitude+.005,KAABA.longitude-180).reason,'near_antipode');
assert.equal(qiblaBearing(89.999,0).reason,'pole');
assert.ok(delta(qiblaBearing(0,180).degrees,qiblaBearing(0,-180).degrees)<1e-9);
console.log('Qibla:',checked,'independent vector comparisons; singularities, invalid input, GPS uncertainty and antimeridian passed.');
