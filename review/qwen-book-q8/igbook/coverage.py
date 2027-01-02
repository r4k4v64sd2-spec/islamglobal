"""Eser x dil kapsami. BOS ARSIV PASS VERMEZ; sahte kapsam uretilmez."""
from .status import BLOCKED, FAIL, NOT_RUN, PASS
MODES = ("digital", "download", "print", "listen")
COVERED = ("INGESTED",)
def build(works, editions, results, registry, blocked):
    if blocked:
        return {"status": BLOCKED, "reason": blocked["reason"],
                "expected_language_count": blocked.get("expected_count"),
                "detail": "Kanonik dil kaydi olmadan kapsam hesaplanmaz; liste uydurulmaz.",
                "works": []}
    langs = registry["languages"]
    if not results:
        return {"status": BLOCKED, "reason": "EMPTY_ARCHIVE_NO_PASS",
                "expected_language_count": len(langs),
                "detail": "Arsivde hic dosya yok; PASS verilmez.", "works": []}
    by_ed = {}
    for r in results:
        by_ed.setdefault(r["edition_id"], []).append(r)
    rows = []
    for wk in works:
        eds = [e for e in editions if e["work_id"] == wk["work_id"]]
        cells = []
        for lg in langs:
            tag = lg["bcp47"].lower()
            match = [e for e in eds if e["language"]["bcp47"].lower() == tag]
            cell = {"project_language_id": lg["project_language_id"], "bcp47": lg["bcp47"],
                    "direction": lg["direction"],
                    "editions": [e["edition_id"] for e in match], "modes": {}, "covered_modes": []}
            if not match:
                cell["status"] = NOT_RUN
                cell["reason"] = "NO_EDITION_FOR_LANGUAGE"
                for m in MODES:
                    cell["modes"][m] = {"status": NOT_RUN, "reason": "NO_EDITION_FOR_LANGUAGE"}
            else:
                best = []
                for m in MODES:
                    rs = [r for e in match for r in by_ed.get(e["edition_id"], []) if r["mode"] == m]
                    if not rs:
                        cell["modes"][m] = {"status": NOT_RUN, "reason": "NO_ASSET_FOR_MODE"}
                        continue
                    ok = [r for r in rs if r["lifecycle"] in COVERED]
                    pick = ok[0] if ok else rs[0]
                    cell["modes"][m] = {"status": pick["status"], "lifecycle": pick["lifecycle"],
                                        "asset_id": pick["asset_id"], "reason": pick["reason"]}
                    if ok:
                        best.append(m)
                cell["covered_modes"] = best
                cell["status"] = PASS if best else FAIL
                cell["reason"] = "" if best else "NO_MODE_FULLY_VERIFIED"
            cells.append(cell)
        covered = sum(1 for c in cells if c["status"] == PASS)
        rows.append({"work_id": wk["work_id"], "title": wk["title"],
                     "language_count": len(langs), "covered_languages": covered,
                     "coverage_ratio": round(covered / len(langs), 6), "cells": cells})
    return {"status": PASS if rows else BLOCKED, "reason": "" if rows else "NO_WORKS",
            "expected_language_count": len(langs),
            "registry_fixture": registry.get("fixture", False),
            "no_fabrication": True, "works": rows}
