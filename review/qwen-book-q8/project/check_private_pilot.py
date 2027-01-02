"""Check one previously archived PDF in private workspace, never copy its content."""
import argparse, hashlib, json
from pathlib import Path
import subprocess
from igbook.project_intake import assess, registry, load_pinned, MODES
p=argparse.ArgumentParser()
p.add_argument("--source-root",required=True);p.add_argument("--pdf",required=True)
p.add_argument("--evidence",required=True);a=p.parse_args()
e=json.loads(Path(a.evidence).read_text())
f=Path(a.pdf); h=hashlib.sha256()
with f.open("rb") as r:
    for b in iter(lambda:r.read(1<<20),b""):h.update(b)
assert h.hexdigest()==e["pdf"]["sha256"] and f.stat().st_size==e["pdf"]["bytes"]
it=subprocess.run(["pdfinfo",str(f)],check=True,capture_output=True,text=True,timeout=30)
pages=int(next(l.split(":",1)[1].strip() for l in it.stdout.splitlines() if l.startswith("Pages:")))
assert pages==e["pdf"]["pages"]
img=subprocess.run(["pdfimages","-list",str(f)],check=True,capture_output=True,text=True,timeout=60)
rows=[l.split() for l in img.stdout.splitlines()[2:] if l.strip()]
actual=[r for r in rows if len(r)>=14 and r[2]=="image"]
assert len(actual)==pages
ppi=min(min(int(r[12]),int(r[13])) for r in actual);assert ppi==e["pdf"]["min_effective_ppi"]
docs=load_pinned(a.source_root);_,tags=registry(docs)
records={r["id"] for r in docs["book-181-language-format-matrix.json"]["record_candidates"]}
# Bibliographic association is a candidate, not approved work mapping.
out={"archive_id":e["identifier"],"candidate_record":"catalogue-052","candidate_mapping":"PENDING_INDEPENDENT_REVIEW",
     "edition":e["edition"],"volumes":"17-18","bytes":f.stat().st_size,"sha256":h.hexdigest(),
     "pages":pages,"min_effective_ppi":ppi,"public_release":False,"modes":{}}
for mode in MODES:
    asset={"scope":{"record_id":"catalogue-052","edition_id":"ACO-CANDIDATE-001417","volume_id":"17-18",
                    "asset_sha256":h.hexdigest(),"iso6393":"ara","tag":"ar","script":"Arab","mode":mode,"content_kind":"commentary"},
           "technical_status":{"read":"NOT_RUN","download":"PASS","print":"FAIL" if ppi<300 else "NOT_RUN","audio":"NOT_RUN"}[mode],"synthetic":False}
    out["modes"][mode]=assess(asset,tags,records,now="2027-01-02")
print(json.dumps(out,indent=2,ensure_ascii=False))
