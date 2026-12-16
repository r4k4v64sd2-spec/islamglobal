"""Structural, read-only release evidence gate. Not scholarly or security certification."""
from pathlib import Path
import json
import hashlib
import os
import re
import unicodedata
from datetime import date
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]
def read(path):
    return json.loads((ROOT/path).read_text(encoding="utf-8"))
def check(condition,message):
    if not condition:
        raise ValueError(message)
def text(v):
    return isinstance(v,str) and bool(v.strip())
def https(v):
    if not isinstance(v,str) or not v.startswith("https://") or any(c.isspace() or ord(c)<32 or ord(c)==127 for c in v) or "\\" in v:
        return False
    try:
        p=urlsplit(v)
        return p.scheme=="https" and bool(p.hostname) and p.username is None and p.password is None and (p.port is None or 1<=p.port<=65535)
    except ValueError:
        return False
def normalized(v):
    return unicodedata.normalize("NFKC",v).casefold().strip()

def snapshot_manifest(root):
    """Read-only inventory of regular files. Reject symbolic links; no live restore."""
    root=Path(root)
    check(root.is_dir() and not root.is_symlink(),"Missing or unsafe snapshot root")
    manifest={}
    for directory, folders, files in os.walk(root, followlinks=False):
        base=Path(directory)
        for name in folders:
            check(not (base/name).is_symlink(),"Unsafe snapshot directory: "+name)
        for name in files:
            p=base/name
            check(p.is_file() and not p.is_symlink(),"Unsafe snapshot file: "+name)
            digest=hashlib.sha256()
            count=0
            with p.open("rb") as stream:
                for chunk in iter(lambda: stream.read(65536),b""):
                    digest.update(chunk)
                    count+=len(chunk)
            manifest[p.relative_to(root).as_posix()]={"bytes":count,"sha256":digest.hexdigest()}
    check(bool(manifest),"Empty snapshot")
    return manifest

def verify_snapshot(root,expected):
    check(snapshot_manifest(root)==expected,"Snapshot integrity or inventory mismatch")

def validate(q,catalog,curriculum):
    tasks=q["epics"]+q["islam_areas"]+q["vaulta_modules"]+q["crypto_profiles"]
    ids=[t["id"] for t in tasks]
    check(len(ids)==len(set(ids)),"Duplicate task ID")
    check(len(q["epics"])>=13 and len(q["islam_areas"])>=44 and len(q["vaulta_modules"])>=50,"Required work packages lost")
    required_ids={
        "epics": {"GW-001","GW-002","GW-003","GW-004","GW-010","GW-011","GW-020","GW-030","GW-031","GW-032","GW-040","GW-041","GW-050"},
        "islam_areas": {f"IG-{i:02d}" for i in range(1,45)},
        "vaulta_modules": {f"VA-{i:02d}" for i in range(1,51)},
        "crypto_profiles": {f"CR-{i:03d}" for i in range(1,151)},
    }
    for group, required in required_ids.items():
        missing=required-{t["id"] for t in q[group]}
        check(not missing,group+": original task IDs missing: "+", ".join(sorted(missing)))
        extra={t["id"] for t in q[group]}-required
        check(not extra,group+": unauthorized task IDs: "+", ".join(sorted(extra)))
    byid={t["id"]:t for t in tasks}
    raw_states=q["workflow"]["states"]
    allowed_states={"open","ready","in_progress","blocked","review","verified","done"}
    check(isinstance(raw_states,list) and all(isinstance(s,str) for s in raw_states),"Invalid workflow states")
    states=set(raw_states)
    check(states==allowed_states and len(raw_states)==len(states),"Invalid workflow states: missing, unknown or duplicate state")
    for group,parent in (("islam_areas","GW-010"),("vaulta_modules","GW-020"),("crypto_profiles","GW-030")):
        check(all(t.get("parent")==parent for t in q[group]),group+": incorrect parent")
    # Baseline prerequisite gates cannot be removed to manufacture completion.
    required_dependencies = {
        "GW-010": {"GW-004"}, "GW-011": {"GW-004"},
        "GW-020": {"GW-002"}, "GW-030": {"GW-003", "GW-004"},
        "GW-031": {"GW-001", "GW-003"}, "GW-032": {"GW-003", "GW-004"},
        "GW-040": {"GW-004"}, "GW-041": {"GW-003", "GW-004"},
        "GW-050": {"GW-004", "GW-031", "GW-040"},
    }
    for group, required in (("islam_areas", {"GW-004"}),
                            ("vaulta_modules", {"GW-002"}),
                            ("crypto_profiles", {"GW-003", "GW-004"})):
        for task in q[group]:
            required_dependencies[task["id"]] = required
    # Preserve the four existing prerequisite epics' 27 baseline checks.
    # Additional named checks may be added, but baseline checks cannot disappear.
    required_checkpoints = {
        "GW-001": [
            "Üretim teşhisi",
            "Sınırlı kod düzeltmesi ve açık PR",
            "Regresyon CI (5/5)",
            "403/429 bekleme ve arşiv kapasitesi koruma testleri",
            "Gerçek cron çağrısı gözlemi",
            "İnsan incelemesi ve onay",
            "Üretim dağıtımı, rollback ve gerçek kapasite kontrolü",
            "Başarılı gerçek piyasa ve holder arşiv gözlemi"
        ],
        "GW-002": [
            "12 varlık ve legacy arşiv kodu teşhisi",
            "Kesin atomik birim doğrulaması ve taslak PR",
            "Web, Cloudflare ve mobil CI",
            "İnsan incelemesi",
            "XSAT, USDT/USDC, EOS/CHEX kaynak uyuşmazlıkları",
            "Native RAM adaptörü",
            "Canlı üretim doğrulaması"
        ],
        "GW-003": [
            "150 varlık kanıt envanteri",
            "İlk altı kaynak belgesi ve dokuz sözleşme eşleşmesi",
            "PR ve yapısal CI",
            "Kalan varlık ve tüm ağ kimlikleri",
            "Piyasa kimliği, canlı zincir ve Top333 uyumu",
            "İnceleme ve yayın"
        ],
        "GW-004": [
            "Mevcut yayın ve içerik kontrolü",
            "Görev kanıtı ve modül bütünlüğü denetim kodu",
            "Yedi regresyon testi ve müfredat büyüme kontrolü CI",
            "Lisans ve insan/uzman incelemesi",
            "Güvenlik, erişilebilirlik ve yayın geri dönüş testi",
            "Üretim kabulü"
        ]
    }
    for t in tasks:
        checkpoints = t.get("checkpoints", [])
        check(isinstance(checkpoints,list),t["id"]+": invalid checkpoint list")
        check(all(isinstance(c,dict) and text(c.get("name")) and c.get("status") in {"verified","pending"} for c in checkpoints),t["id"]+": invalid checkpoint record")
        names=[normalized(c["name"]) for c in checkpoints]
        check(len(names)==len(set(names)),t["id"]+": duplicate checkpoint")
        check(set(required_checkpoints.get(t["id"],[])) <= {c["name"] for c in checkpoints},t["id"]+": required checkpoint missing")
        dependencies = t.get("depends_on", [])
        check(isinstance(dependencies, list) and all(text(v) for v in dependencies),
              t["id"]+": invalid dependency list")
        check(len(dependencies)==len(set(dependencies)),t["id"]+": duplicate dependency")
        check(required_dependencies.get(t["id"],set())<=set(dependencies),
              t["id"]+": required dependency missing")
        check(t["status"] in states,t["id"]+": invalid status")
        evidence=t.get("evidence",[])
        check(isinstance(evidence,list) and all(isinstance(e,dict) and text(e.get("detail")) for e in evidence),t["id"]+": invalid evidence records")
        for item in evidence:
            check(text(item.get("type")),t["id"]+": evidence type missing")
            stamp=item.get("date")
            try:
                observed=date.fromisoformat(stamp)
                check(observed.isoformat()==stamp and observed<=date.today(),t["id"]+": invalid evidence date")
            except (ValueError,TypeError):
                raise ValueError(t["id"]+": invalid evidence date")
            links=[item[k] for k in ("url","source") if k in item]
            check(bool(links) and all(https(link) for link in links),t["id"]+": invalid evidence source URL")
        if t["status"] in {"in_progress","review","verified"}:
            check(bool(evidence),t["id"]+": active status without evidence")
        check(t["priority"] in {"P0","P1","P2","P3"},t["id"]+": invalid priority")
        check(all(d in byid and d!=t["id"] for d in t.get("depends_on",[])),t["id"]+": missing or self dependency")
        if "parent" in t:
            check(t["parent"] in byid and t["parent"]!=t["id"],t["id"]+": invalid parent")
        if t["status"]=="blocked":
            check(text(t.get("blocker")),t["id"]+": blocked without reason")
        if t["status"]=="done":
            # A human-reviewed evidence record is a separate release gate, not a claim made by CI.
            r=t.get("completion",{})
            check(all(text(r.get(k)) for k in ("scope","reviewer","review_date","test_summary","rollback_note")),t["id"]+": missing completion record")
            check(all(https(r.get(k)) for k in ("source_url","change_url","test_url")),t["id"]+": missing evidence links")
            check(bool(evidence),t["id"]+": closure without task evidence")
            try:
                review_date=date.fromisoformat(r["review_date"]) 
                check(review_date.isoformat()==r["review_date"] and review_date<=date.today(),
                      t["id"]+": invalid review date")
            except (KeyError,ValueError,TypeError):
                raise ValueError(t["id"]+": invalid review date")
            check(r.get("production_status") in {"verified","not_applicable"},t["id"]+": production status missing")
            check(https(r.get("production_url")) if r["production_status"]=="verified" else text(r.get("production_explanation")),t["id"]+": production evidence missing")
            check(all(byid[d]["status"]=="done" for d in t.get("depends_on",[])),t["id"]+": dependency incomplete")
            check(all(x["status"]=="done" for x in tasks if x.get("parent")==t["id"]),t["id"]+": child task incomplete")
            check(all(x.get("status")=="verified" for x in t.get("checkpoints",[])),t["id"]+": checkpoint incomplete")
            # These epics explicitly require production acceptance; N/A cannot waive it.
            if t["id"] in {"GW-004","GW-050"}:
                check(r["production_status"]=="verified",t["id"]+": production acceptance required")
    visited=set()
    active=set()
    def visit(k):
        check(k not in active,"Circular dependency: "+k)
        if k in visited: return
        active.add(k)
        for d in byid[k].get("depends_on",[]): visit(d)
        for child in tasks:
            if child.get("parent")==k: visit(child["id"])
        active.remove(k)
        visited.add(k)
    for k in ids: visit(k)
    profiles=q["crypto_profiles"]
    assets=catalog["assets"]
    a_ids=[a["id"] for a in assets]
    p_ids=[p["profile"] for p in profiles]
    check(len(a_ids)==len(set(a_ids)) and len(p_ids)==len(set(p_ids)) and len(p_ids)>=150 and set(p_ids)==set(a_ids),"Catalog/profile mismatch")
    modules=[m["id"] for m in q["common_modules"]]
    check(len(modules)==len(set(modules)) and len(modules)>=50,"Common module inventory incomplete")
    check({f"CM-{i:02d}" for i in range(1,51)}<=set(modules),"Original common module IDs missing")
    check(not set(modules)&set(ids),"Task and common module IDs overlap")
    check(set(modules)=={f"CM-{i:02d}" for i in range(1,51)},"Unauthorized common module IDs")
    amap={a["id"]:a for a in assets}
    for p in profiles:
        a=amap[p["profile"]]
        check(https(p.get("url")),p["id"]+": invalid profile HTTPS URL")
        topics=p.get("existing_topics")
        check(isinstance(topics,list) and bool(topics) and all(text(s) for s in topics),p["id"]+": missing or blank profile topics")
        check(len({normalized(s) for s in topics})==len(topics),p["id"]+": duplicate profile topic")
        check(p["url"]==a["primary"] and p["hosting"]==a["hosting"],p["id"]+": stale catalog mapping")
        check(set(p["required_module_ids"])==set(modules) and len(p["required_module_ids"])==len(modules),p["id"]+": incomplete module coverage")
        if p["status"]=="done":
            m=p.get("module_evidence",{})
            check(set(m)==set(modules),p["id"]+": module evidence missing")
            for key,v in m.items():
                check(v.get("status") in {"verified","not_applicable"},p["id"]+":"+key+": invalid result")
                check(https(v.get("source_url")) and text(v.get("evidence")) if v["status"]=="verified" else text(v.get("reason")),p["id"]+":"+key+": no evidence")
    areas=curriculum["areas"]
    check(len({a["id"] for a in areas})==len(areas)>=44,"Curriculum area inventory lost")
    check(len(q["islam_areas"])==len(areas),"Islam area task count mismatch")
    check({t["id"] for t in q["islam_areas"]}=={f"IG-{a['id']:02d}" for a in areas},"Islam area ID mapping mismatch")
    for a in areas:
        names=[normalized(s) for s in a["topics"]]
        check(bool(names) and all(names) and len(names)==len(set(names)),str(a["id"])+": empty or duplicate topic")
    counts={s:sum(t["status"]==s for t in tasks) for s in sorted(states)}
    return {"task_count":len(tasks),"status_counts":counts,"fully_closed_percent":round(100*counts.get("done",0)/len(tasks),2),"crypto_profiles":len(profiles),"planned_module_checks":len(profiles)*len(modules),"islam_topics":sum(len(a["topics"]) for a in areas),"scope":"Structural gate only; no external evidence or human identity certified"}

if __name__=="__main__":
    print(json.dumps(validate(read("portfolio/work-queue.json"),read("portfolio/research-catalog-v2.json"),read("site/curriculum.json")),ensure_ascii=False,indent=2))
