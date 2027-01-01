"use strict";
const fs=require("node:fs"),crypto=require("node:crypto"),path=require("node:path"),assert=require("node:assert/strict");
const digest=x=>crypto.createHash("sha256").update(x).digest("hex");
function validate(e,commitment){
 assert.equal(e.status,"confirmed"); assert.equal(e.network,"Ethereum mainnet");assert.equal(e.chain_id,1);
 assert.equal(e.archive_commitment_sha256,digest(commitment));assert.equal(e.project_spend_usd??e.fee_paid_by_project,0);
 assert.equal(e.original_stamp_resubmitted,false);assert.equal(e.receipt_success,true);
 assert.equal(e.independent_providers.length,2);assert.equal(new Set(e.independent_providers).size,2);
 assert.match(e.tx,/^0x[0-9a-f]{64}$/);assert.match(e.block_hash,/^0x[0-9a-f]{64}$/);
 assert.ok(e.block_number>0&&e.confirmations_observed>0);
 assert.equal(e.input,"0x08891a32"+e.merkle_root);
 let hash=e.archive_commitment_sha256;
 for(const n of [...e.merkle_path].reverse()){
  assert.ok(n.direction==="left"||n.direction==="right");
  assert.equal(n[n.direction],hash);assert.match(n.left,/^[a-f0-9]{64}$/);assert.match(n.right,/^[a-f0-9]{64}$/);
  hash=digest(n.left+n.right);assert.equal(hash,n.parent);
 }
 assert.equal(hash,e.merkle_root);assert.equal(e.merkle_path.length,13);
 assert.match(e.scope,/not current release, scholarly approval or rights/);
}
const e=JSON.parse(fs.readFileSync(path.join(__dirname,"ethereum-confirmed.json"),"utf8"));
const c=fs.readFileSync(process.argv[2]||path.join(__dirname,"work-archive-4076e25/ISLAMGLOBAL-work-archive-commitment.json"));
validate(e,c);let count=1;
for(const mutate of [x=>x.merkle_path[0].left="0".repeat(64),x=>x.merkle_path.at(-1).direction="right",x=>x.chain_id=5,x=>x.input="0x",x=>x.fee_paid_by_project=1,x=>x.receipt_success=false,x=>x.scope="full release",x=>x.original_stamp_resubmitted=true,x=>x.independent_providers[1]=x.independent_providers[0]]){
 const x=structuredClone(e);mutate(x);assert.throws(()=>validate(x,c));count++;
}
console.log(count+" Ethereum archive evidence checks PASS (offline; network evidence observed separately)");
