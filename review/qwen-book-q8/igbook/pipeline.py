"""Kabul hatti: sema -> dosya -> yapi -> hak -> mod -> karantina -> kanit -> rapor."""
import json
import os
import shutil
from datetime import date
from . import modes
from .coverage import build as build_coverage
from .hashing import sha256_file
from .jsonschema_lite import validate
from .languages import load_registry
from .safepath import resolve_inside
from .schemas import ASSET, BUNDLE, EDITION, WORK, SCHEMA_VERSION
from .status import (BLOCKED, FAIL, NOT_RUN, PASS, Gate, worst, INGESTED,
                     INGESTED_UNVERIFIED, QUARANTINED, CATALOG_ONLY, MISSING_SOURCE)
LEDGER = "evidence_ledger.jsonl"
QDIR = "quarantine"
def load_bundle(path):
    with open(path, "r", encoding="utf-8") as h:
        return json.load(h)
def validate_bundle(b):
    p = validate(b, BUNDLE)
    if p:
        return p
    for i, x in enumerate(b.get("works", [])):
        p += validate(x, WORK, BUNDLE, "$.works[%d]" % i)
    for i, x in enumerate(b.get("editions", [])):
        p += validate(x, EDITION, BUNDLE, "$.editions[%d]" % i)
    for i, x in enumerate(b.get("assets", [])):
        p += validate(x, ASSET, BUNDLE, "$.assets[%d]" % i)
    return p
def ledger_append(root, rec):
    with open(os.path.join(root, LEDGER), "a", encoding="utf-8") as h:
        h.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + chr(10))
    return os.path.join(root, LEDGER)
def ledger_read(root):
    p = os.path.join(root, LEDGER)
    if not os.path.isfile(p):
        return []
    with open(p, "r", encoding="utf-8") as h:
        return [json.loads(line) for line in h if line.strip()]
def quarantine_place(root, asset_id, src, reasons, mode):
    d = os.path.join(root, QDIR)
    os.makedirs(d, exist_ok=True)
    safe = "".join(c for c in asset_id if c.isalnum() or c in "-_.")
    dest = os.path.join(d, safe + (os.path.splitext(src)[1] or ".bin"))
    shutil.copy2(src, dest)
    man = {"asset_id": asset_id, "mode": mode,
           "quarantined_file": os.path.relpath(dest, root),
           "original_path": os.path.relpath(src, root),
           "sha256": sha256_file(dest), "bytes": os.path.getsize(dest),
           "reasons": list(reasons), "public_release": False,
           "note": "Yerel karantina; halka yayin yok. Orijinal dosya kanit olarak korunur."}
    with open(os.path.join(d, safe + ".manifest.json"), "w", encoding="utf-8") as h:
        h.write(json.dumps(man, ensure_ascii=False, indent=2) + chr(10))
    return man
def quarantine_list(root):
    d = os.path.join(root, QDIR)
    if not os.path.isdir(d):
        return []
    out = []
    for n in sorted(os.listdir(d)):
        if n.endswith(".manifest.json"):
            with open(os.path.join(d, n), encoding="utf-8") as h:
                out.append(json.load(h))
    return out
def _lifecycle(gates):
    st = [g.status for g in gates]
    reasons = sorted(set(g.reason for g in gates if g.status != PASS))
    if FAIL in st:
        return QUARANTINED, ",".join(reasons)
    if BLOCKED in st:
        if any(g.reason == "CATALOG_ONLY_NO_FILE" for g in gates):
            return CATALOG_ONLY, "CATALOG_ONLY_NO_FILE"
        if any(g.reason == "FILE_MISSING" for g in gates):
            return MISSING_SOURCE, "FILE_MISSING"
        return BLOCKED, ",".join(reasons)
    if NOT_RUN in st:
        return INGESTED_UNVERIFIED, ",".join(reasons)
    return INGESTED, ""
def ingest(root, bundle, registry_path=None, expected_languages=None, now=None,
           write_evidence=True, config=None):
    cfg = dict(modes.DEFAULTS)
    cfg.update(config or {})
    now = now or date.today().isoformat()
    problems = validate_bundle(bundle)
    def blocked_report(reason, detail=None):
        gate = {"status": BLOCKED, "reason": reason, "detail": detail}
        return {"schema_version": SCHEMA_VERSION, "evaluated_at": now, "root": root,
                "config": cfg, "schema_problems": problems, "registry": gate,
                "summary": {"assets": 0, "public_release_count": 0}, "assets": [],
                "coverage": dict(gate, works=[])}
    if problems:
        return blocked_report("INVALID_BUNDLE_SCHEMA", problems[:10])
    for kind, key in (("works", "work_id"), ("editions", "edition_id"), ("assets", "asset_id")):
        ids = [x[key] for x in bundle[kind]]
        if len(set(ids)) != len(ids):
            problems.append("DUPLICATE_ID:" + kind)
            return blocked_report("INVALID_BUNDLE_SCHEMA", problems)
    registry, blocked = load_registry(root, registry_path, expected_languages)
    if blocked:
        return blocked_report(blocked["reason"], blocked)
    # Review-only: supplied rights/registry metadata is not proof of independent approval.
    # Until an authenticated evidence resolver is integrated, no real intake or matrix closure.
    if not registry.get("fixture") or not all(a.get("synthetic") is True for a in bundle["assets"]):
        return blocked_report("REAL_EVIDENCE_REVIEW_REQUIRED")
    # Reject output links before any evidence write.
    for out in (LEDGER, QDIR):
        if os.path.islink(os.path.join(root, out)):
            return blocked_report("OUTPUT_SYMLINK_REFUSED", out)
    if os.path.isdir(os.path.join(root, QDIR)):
        if any(os.path.islink(os.path.join(root, QDIR, name)) for name in os.listdir(os.path.join(root, QDIR))):
            return blocked_report("OUTPUT_SYMLINK_REFUSED", QDIR)
    works = dict((w["work_id"], w) for w in bundle.get("works", []))
    editions = dict((e["edition_id"], e) for e in bundle.get("editions", []))
    assets = bundle.get("assets", [])
    text_sha, sha_langs = {}, {}
    for a in assets:
        if a["mode"] == "digital" and a.get("path"):
            t, path_errors = resolve_inside(root, a["path"])
            if t and not path_errors and os.path.isfile(t):
                text_sha.setdefault(a["edition_id"], sha256_file(t))
        if a.get("declared_sha256"):
            sha_langs.setdefault(a["declared_sha256"], set()).add(a["language"]["bcp47"].lower())
    dup = dict((s, sorted(t)) for s, t in sha_langs.items() if len(t) > 1)
    results = []
    for a in assets:
        ed = editions.get(a["edition_id"])
        wk = works.get(ed["work_id"]) if ed else None
        gates, facts, ff = modes.common_gates(a, ed, wk, root, registry, now, cfg)
        if a.get("declared_sha256") in dup:
            gates.append(Gate("duplicate", FAIL, "DUPLICATE_FILE_ACROSS_LANGUAGES",
                              dup[a["declared_sha256"]]))
        m = a["mode"]
        if m == "digital":
            gates += modes.digital_gates(a, facts)
        elif m == "download":
            gates += modes.download_gates(a, ff)
        elif m == "print":
            gates += modes.print_gates(a, ed, facts, cfg) if ed else [Gate("print", BLOCKED, "EDITION_MISSING")]
        elif m == "listen":
            gates += (modes.listen_gates(a, ed, facts, text_sha.get(a["edition_id"]), cfg)
                      if ed else [Gate("listen", BLOCKED, "EDITION_MISSING")])
        life, reason = _lifecycle(gates)
        entry = {"asset_id": a["asset_id"], "edition_id": a["edition_id"],
                 "work_id": ed["work_id"] if ed else None, "mode": m,
                 "language": a["language"]["bcp47"], "status": worst(gates),
                 "lifecycle": life, "reason": reason, "public_release": False,
                 "gates": [g.as_dict() for g in gates], "facts": facts, "file": ff,
                 "synthetic": bool(a.get("synthetic"))}
        if life == QUARANTINED and a.get("path"):
            safe, rs = resolve_inside(root, a["path"])
            if safe and os.path.isfile(safe) and not rs:
                entry["quarantine"] = quarantine_place(
                    root, a["asset_id"], safe,
                    [g.reason for g in gates if g.status in (FAIL, BLOCKED)], m)
        results.append(entry)
        if write_evidence:
            ledger_append(root, {"kind": "asset_evaluation", "evaluated_at": now,
                                 "asset_id": a["asset_id"], "mode": m,
                                 "status": entry["status"], "lifecycle": life,
                                 "reason": reason, "sha256": (ff or {}).get("sha256"),
                                 "public_release": False})
    cov = build_coverage(list(works.values()), list(editions.values()), results, registry, blocked)
    summary = {"assets": len(results),
               "ingested": sum(1 for r in results if r["lifecycle"] == INGESTED),
               "ingested_unverified": sum(1 for r in results if r["lifecycle"] == INGESTED_UNVERIFIED),
               "quarantined": sum(1 for r in results if r["lifecycle"] == QUARANTINED),
               "catalog_only": sum(1 for r in results if r["lifecycle"] == CATALOG_ONLY),
               "missing_source": sum(1 for r in results if r["lifecycle"] == MISSING_SOURCE),
               "blocked": sum(1 for r in results if r["lifecycle"] == BLOCKED),
               "duplicate_sha_across_languages": dup, "public_release_count": 0}
    return {"schema_version": SCHEMA_VERSION, "evaluated_at": now, "root": root,
            "config": cfg, "schema_problems": problems,
            "registry": ({"status": PASS, "count": registry["count"],
                          "fixture": registry["fixture"], "path": registry["path"],
                          "source": registry["source"]} if registry else blocked),
            "summary": summary, "assets": results, "coverage": cov}
