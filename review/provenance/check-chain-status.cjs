"use strict";
function verify(s,p,site){
 const ok=(x,msg)=>{if(!x)throw Error(msg);};
 const b=s.bitcoin_archive,e=s.ethereum,f=s.final_release_anchor;
 ok(s.schema===1&&s.release_state==="review_only"&&s.rights_or_scholarly_approval===false&&s.personal_data_on_chain===false,"scope");
 ok(b.status==="anchored_verified_against_two_public_apis"&&b.commitment_sha256===p.commitment_sha256&&b.full_node_verified===false,"btc");
 ok(JSON.stringify(b.block_heights)===JSON.stringify(p.blocks.map(x=>x.height))&&b.minimum_confirmations_at_check===Math.min(...p.blocks.map(x=>x.confirmations_min_observed))&&p.blocks.every(x=>x.two_provider_height_hash_and_header_match&&x.proof_of_work_valid&&x.ots_merkle_root_match),"btc evidence");
 ok(e.network==="Ethereum mainnet"&&e.chain_id===1&&site.includes(e.reference_contract)&&site.includes(e.reference_transaction)&&site.includes(String(e.reference_block)),"reference");
 ok(e.reference_belongs_to_project===false&&e.official_turkiye_integration===false&&e.status==="not_anchored"&&e.project_transaction===null&&e.project_contract===null&&e.transaction_sent===false,"eth gate");
 ok(e.proposed_commitment_sha256===p.commitment_sha256&&/^[0-9a-f]{64}$/.test(e.proposed_commitment_sha256)&&e.gas_sponsor_confirmed===false&&e.spend_usd===0,"unsigned commitment");
 ok(f.status==="pending_exact_approved_release"&&f.commitment_sha256===null&&f.transaction===null,"release gate");
}
function selftest(s,p,site){
 verify(s,p,site);let n=1;
 for(const mutate of [x=>x.ethereum.status="anchored",x=>x.ethereum.project_transaction=x.ethereum.reference_transaction,x=>x.ethereum.official_turkiye_integration=true,x=>x.bitcoin_archive.block_heights[0]++,x=>x.ethereum.proposed_commitment_sha256="0".repeat(64),x=>x.final_release_anchor.status="anchored",x=>x.rights_or_scholarly_approval=true,x=>x.ethereum.spend_usd=1,x=>x.personal_data_on_chain=true]){
   const x=JSON.parse(JSON.stringify(s));mutate(x);let rejected=false;try{verify(x,p,site)}catch{rejected=true}if(!rejected)throw Error("false claim accepted");n++;
 }
 return n;
}
const fs=require("node:fs"),path=require("node:path");const read=p=>JSON.parse(fs.readFileSync(path.join(__dirname,p),"utf8"));console.log(selftest(read("chain-status.json"),read("work-archive-4076e25/bitcoin-anchor-verification.json"),fs.readFileSync(path.join(__dirname,"../../site/yayin-kontrol.js"),"utf8"))+" blockchain evidence gate checks passed");
