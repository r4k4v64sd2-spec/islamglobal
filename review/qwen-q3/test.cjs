const assert=require('node:assert/strict');
const {target_iso6393:ids,allowedTags}=require('./target-ids.json');
const {validateRegistry,assessExternalFixture}=require('./source-gate.cjs');
const rows=ids.map(x=>({iso6393:x,tag:allowedTags[x][0]}));
const tests=[
()=>assert.equal(validateRegistry(rows).count,181),
()=>assert.equal(validateRegistry([]).status,'BLOCKED'),
()=>assert.equal(validateRegistry([...rows.slice(0,-1),rows[0]]).status,'BLOCKED'),
()=>assert.equal(validateRegistry([...rows.slice(0,-1),{iso6393:'zzz',tag:'zzz'}]).status,'BLOCKED'),
()=>assert.equal(validateRegistry([...rows.slice(0,-1),{iso6393:rows.at(-1).iso6393,tag:'xx-invalid'}]).status,'BLOCKED'),
()=>assert.equal(validateRegistry([...rows.slice(0,-1),{iso6393:rows.at(-1).iso6393,tag:rows[0].tag.toUpperCase()}]).status,'BLOCKED'),
()=>assert.equal(assessExternalFixture({publication_status:'published',scholarly_review:{status:'verified'},sha256:'a'.repeat(64)}).status,'ABSTAIN'),
()=>assert.equal(assessExternalFixture(null).publication_approved,false)
];for(const t of tests)t();console.log(tests.length+' independent public boundary tests PASS');
