"use strict";
function validate(manifest,catalog) {
  const assert=(b,msg)=>{if(!b)throw new Error(msg);};
  assert(manifest.independent_approved===0&&manifest.publishable===0,"approval gate");
  const expected=new Set(catalog.not_in_hadeethenc_target_catalog);
  assert(manifest.items.length===expected.size,"coverage");
  const ids=new Set(),urls=new Set();
  const allowed=new Set(["association_credit_confirmation_required","third_party_source_permission_required","rights_holder_unverified"]);
  for(const r of manifest.items){
    const c=catalog.entries.find(x=>x.iso_id===r.iso_id&&x.target===true);
    assert(expected.has(r.iso_id)&&c&&c.provider_code===r.provider_code&&c.catalog_url===r.catalog_url,"identity");
    assert(!ids.has(r.iso_id)&&!urls.has(r.item_url),"duplicate");
    ids.add(r.iso_id);urls.add(r.item_url);
    assert(["books","articles"].includes(r.kind)&&/^[1-9][0-9]*$/.test(r.item_id),"kind/id");
    assert(r.item_url==="https://islamhouse.com/"+r.provider_code+"/"+r.kind+"/"+r.item_id+"/","source URL");
    assert(typeof r.title==="string"&&r.title.trim().length>0&&r.attachment_pdf_listed===true,"catalogue evidence");
    assert(allowed.has(r.rights_status)&&r.local_file_sha256===null&&r.independent_approval===false&&r.publishable===false,"fail closed");
    if(r.iso_id==="kas"||r.iso_id==="div")assert(typeof r.scope_note==="string"&&r.scope_note.length>10,"Quran scope");
  }
  return ids.size;
}
function selftest(m,c) {
  if(validate(m,c)!==34)throw new Error("coverage");let pass=1;
  const cases=[
    x=>x.items.pop(),x=>x.items[1].iso_id=x.items[0].iso_id,
    x=>x.items[0].provider_code="xx",x=>x.items[0].item_url="https://example.org/",
    x=>x.items[0].kind="videos",x=>x.items[0].publishable=true,
    x=>x.items[0].independent_approval=true,x=>x.items[0].local_file_sha256="a".repeat(64),
    x=>x.items[0].rights_status="approved",x=>x.independent_approved=1,
    x=>x.items.find(r=>r.iso_id==="kas").scope_note=null,
    x=>x.items[0].attachment_pdf_listed=false
  ];
  for(const change of cases){const x=JSON.parse(JSON.stringify(m));change(x);let rejected=false;try{validate(x,c);}catch{rejected=true;}if(!rejected)throw new Error("negative case accepted");pass++;}
  return pass;
}
const fs=require("node:fs"),path=require("node:path");
const m=JSON.parse(fs.readFileSync(path.join(__dirname,"items.json"),"utf8"));
const c=JSON.parse(fs.readFileSync(path.join(__dirname,"catalog.json"),"utf8"));
console.log(`${selftest(m,c)} item-level catalogue gate checks passed (review only).`);
