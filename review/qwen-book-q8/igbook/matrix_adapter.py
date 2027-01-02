"""Mevcut kitap matrisi adaptoru: eski kanit SILINMEZ, tamamlanan is YENIDEN ACILMAZ."""
import json
import os
from .jsonschema_lite import validate
from .schemas import MATRIX
from .status import BLOCKED
MAP = {"INGESTED": "completed", "INGESTED_UNVERIFIED": "in_progress",
       "QUARANTINED": "quarantined", "CATALOG_ONLY": "planned",
       "MISSING_SOURCE": "blocked", "BLOCKED": "blocked"}
TERMINAL = ("completed",)
def load_matrix(path):
    if not os.path.isfile(path):
        return None, {"status": BLOCKED, "reason": "MATRIX_MISSING", "searched_path": path,
                      "detail": "Mevcut matris yok; --init ile yeni matris olusturulabilir."}
    with open(path, "r", encoding="utf-8") as h:
        data = json.load(h)
    p = validate(data, MATRIX)
    if p:
        return None, {"status": BLOCKED, "reason": "MATRIX_INVALID",
                      "searched_path": path, "detail": p[:10]}
    return data, None
def key(e):
    return (e["work_id"], e["edition_id"], e["language_bcp47"].lower())
def merge(matrix, report, now, force_reopen=False):
    if report.get("registry", {}).get("fixture") is not True or not all(a.get("synthetic") is True for a in report.get("assets", [])):
        raise ValueError("REAL_MATRIX_UPDATE_BLOCKED")
    existing = dict((key(e), e) for e in matrix.get("entries", []))
    plan = {"preserved": [], "added": [], "annotated": [], "reopened": [], "evidence_deleted": 0}
    grouped = {}
    for a in report["assets"]:
        if not a.get("work_id"):
            continue
        grouped.setdefault((a["work_id"], a["edition_id"], a["language"].lower()), []).append(a)
    for ident, items in sorted(grouped.items()):
        ms = sorted(set(a["mode"] for a in items))
        states = [MAP.get(a["lifecycle"], "blocked") for a in items]
        new = ("quarantined" if "quarantined" in states else "blocked" if "blocked" in states
               else "completed" if all(s == "completed" for s in states) else "in_progress")
        ev = [{"kind": "q4_ingest", "evaluated_at": now, "asset_id": a["asset_id"],
               "mode": a["mode"], "status": a["status"], "lifecycle": a["lifecycle"],
               "reason": a["reason"], "sha256": (a.get("file") or {}).get("sha256"),
               "public_release": False} for a in items]
        if ident in existing:
            e = json.loads(json.dumps(existing[ident]))
            before = e["state"]
            e["evidence"] = list(e.get("evidence", [])) + ev
            e["modes"] = sorted(set(list(e.get("modes", [])) + ms))
            if before in TERMINAL and not force_reopen:
                plan["preserved"].append({"key": list(ident), "state": before})
                plan["annotated"].append({"key": list(ident), "evidence_added": len(ev)})
            else:
                if before in TERMINAL and force_reopen:
                    plan["reopened"].append({"key": list(ident), "from": before, "to": new})
                e["state"] = new
                plan["annotated"].append({"key": list(ident), "from": before, "to": new,
                                          "evidence_added": len(ev)})
            existing[ident] = e
        else:
            existing[ident] = {"work_id": ident[0], "edition_id": ident[1],
                               "language_bcp47": ident[2], "state": new,
                               "modes": ms, "evidence": ev}
            plan["added"].append({"key": list(ident), "state": new})
    merged = {"matrix_version": matrix.get("matrix_version", "ig-matrix-1.0.0"),
              "merged_at": now, "entries": [existing[k] for k in sorted(existing)],
              "adapter": {"module": "igbook.matrix_adapter",
                          "force_reopen": bool(force_reopen), "old_evidence_preserved": True,
                          "fixture_only": True, "production_eligible": False}}
    return merged, plan
def write_matrix(path, matrix):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as h:
        h.write(json.dumps(matrix, ensure_ascii=False, indent=2) + chr(10))
    return path
