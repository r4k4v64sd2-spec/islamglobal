import {readFileSync} from "node:fs";
import assert from "node:assert/strict";
import {acceptFormat,validateManifest} from "./book-format-gate.mjs";
const m=JSON.parse(readFileSync(new URL("./book-format-delivery-20270101.json",import.meta.url),"utf8"));
assert.deepEqual(validateManifest(m),[]);
assert.equal(m.records.length,85);
assert.equal(m.source_series[0].volumes.length,10);
assert.equal(m.source_series[1].volumes.length,9);
assert.equal(new Set(m.source_series.flatMap(s=>s.volumes.map(v=>v.url))).size,19);
const r=m.records[0],sha="0".repeat(64);
const proof={record_id:r.id,edition:"synthetic edition",source_binding_verified:true,source_url:r.source,sha256:sha,test_sha256:sha,rights_verified:true,rights_scope:{read:true,download:true,print:true},rights_evidence:"synthetic",scholarship_verified:true,scholarship_evidence:"synthetic",iso6393:"ara",language_review_verified:true,language_review_evidence:"synthetic",edition_complete:true,reader_verified:true,accessibility_verified:true,rtl_if_applicable_verified:true,offline_behavior_verified:true,file_opened:true,integrity_verified:true,print_preview_passed:true,resolution_layout_verified:true,fonts_or_original_scan_verified:true,no_fake_upscale:true};
for(const mode of ["read","download","print"]){const p={...proof,mode};assert(acceptFormat(r,mode,p));assert(!acceptFormat(r,mode,{...p,rights_scope:{}}));assert(!acceptFormat(r,mode,{...p,test_sha256:"1".repeat(64)}));assert(!acceptFormat(r,mode,{...p,scholarship_verified:false}));assert(!acceptFormat(r,mode,{...p,edition_complete:false}));}
assert(!acceptFormat(r,"print",{...proof,mode:"print",no_fake_upscale:false}));assert(!acceptFormat(r,"read",{...proof,mode:"read",accessibility_verified:false}));assert(!acceptFormat(r,"download",{...proof,mode:"download",file_opened:false}));assert(!acceptFormat(m.records.find(x=>x.kind==="directory_or_research"),"read",{...proof,mode:"read"}));
console.log("Book format acceptance gate: PASS (synthetic evidence only)");
