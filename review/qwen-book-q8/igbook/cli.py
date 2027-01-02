"""Yerel CLI: ag yok, ucretli servis yok, veri gonderimi yok, halka yayin yok."""
import argparse
import json
import os
import sys
from . import matrix_adapter, pipeline, report, schemas
from .status import BLOCKED, PASS
def _p(o):
    sys.stdout.write(json.dumps(o, ensure_ascii=False, indent=2) + chr(10))
def cmd_fixtures(a):
    from tools.fixtures import write_bundle, write_fixture_registry
    os.makedirs(a.root, exist_ok=True)
    bp, b = write_bundle(a.root)
    rp = write_fixture_registry(a.root, a.fixture_languages)
    _p({"status": PASS, "bundle": bp, "registry_fixture": rp,
        "works": len(b["works"]), "editions": len(b["editions"]), "assets": len(b["assets"]),
        "note": "Sentetik veri; kanonik 181 dil kaydi DEGILDIR."})
    return 0
def cmd_schema(a):
    _p({"status": PASS, "written": schemas.export(a.out)})
    return 0
def cmd_ingest(a):
    b = pipeline.load_bundle(a.bundle)
    res = pipeline.ingest(a.root, b, registry_path=a.registry,
                          expected_languages=a.expected_languages, now=a.now)
    doc = report.build(res)
    if a.out:
        report.to_json(doc, a.out)
        with open(os.path.splitext(a.out)[0] + ".md", "w", encoding="utf-8") as h:
            h.write(report.to_markdown(doc))
    _p({"status": res["coverage"]["status"], "summary": res["summary"],
        "registry": res["registry"], "schema_problems": res["schema_problems"],
        "report": a.out})
    return 1 if res["schema_problems"] else (0 if res["coverage"]["status"] == PASS else 2)
def cmd_coverage(a):
    with open(a.report, "r", encoding="utf-8") as h:
        doc = json.load(h)
    cov = doc["coverage"]
    _p(cov)
    return 0 if cov["status"] == PASS else 2
def cmd_matrix(a):
    with open(a.report, "r", encoding="utf-8") as h:
        doc = json.load(h)
    m, blocked = matrix_adapter.load_matrix(a.matrix)
    if blocked:
        if not a.init:
            _p(blocked)
            return 2
        m = {"matrix_version": "ig-matrix-1.0.0", "entries": []}
    if os.path.realpath(a.out) == os.path.realpath(a.matrix) or os.path.lexists(a.out):
        _p({"status": BLOCKED, "reason": "OUTPUT_MUST_BE_NEW_REVIEW_FILE"})
        return 2
    try:
        merged, plan = matrix_adapter.merge(m, doc, doc["generated_at"], a.force_reopen)
    except ValueError as exc:
        _p({"status": BLOCKED, "reason": str(exc)})
        return 2
    matrix_adapter.write_matrix(a.out, merged)
    _p({"status": PASS, "out": a.out, "preserved": len(plan["preserved"]),
        "added": len(plan["added"]), "annotated": len(plan["annotated"]),
        "reopened": len(plan["reopened"]), "evidence_deleted": plan["evidence_deleted"],
        "plan": plan})
    return 0
def cmd_quarantine(a):
    items = pipeline.quarantine_list(a.root)
    _p({"status": PASS, "count": len(items), "public_release": False, "items": items})
    return 0
def cmd_publish(a):
    _p({"status": BLOCKED, "reason": "PUBLIC_RELEASE_DISABLED_BY_POLICY",
        "detail": "Bu modul halka yayin yapmaz; gercek ilmî/telif onayi olmadan yayin yoktur. "
                  "Ana dal ve canli yayin degistirilmez.",
        "public_release": False})
    return 2
def cmd_selftest(a):
    import unittest
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    suite = unittest.TestLoader().discover(os.path.join(here, "tests"), top_level_dir=here)
    ok = unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()
    return 0 if ok else 1
def build_parser():
    p = argparse.ArgumentParser(prog="igbook", description="ISLAMGLOBAL Q4 kitap kabul CLI")
    s = p.add_subparsers(dest="command", required=True)
    x = s.add_parser("fixtures", help="sentetik veri kumesi uret")
    x.add_argument("--root", default=".")
    x.add_argument("--fixture-languages", type=int, default=3)
    x.set_defaults(func=cmd_fixtures)
    x = s.add_parser("schema", help="JSON Schema dosyalarini yaz")
    x.add_argument("--out", default="schema")
    x.set_defaults(func=cmd_schema)
    x = s.add_parser("ingest", help="kabul + dogrulama hatti")
    x.add_argument("--root", default=".")
    x.add_argument("--bundle", required=True)
    x.add_argument("--registry", default=None)
    x.add_argument("--expected-languages", type=int, default=None)
    x.add_argument("--now", default=None)
    x.add_argument("--out", default=None)
    x.set_defaults(func=cmd_ingest)
    x = s.add_parser("coverage", help="dil kapsami raporu (PASS=0, diger=2)")
    x.add_argument("--report", required=True)
    x.set_defaults(func=cmd_coverage)
    x = s.add_parser("matrix", help="mevcut kitap matrisiyle birlestir")
    x.add_argument("--matrix", required=True)
    x.add_argument("--report", required=True)
    x.add_argument("--out", required=True)
    x.add_argument("--init", action="store_true")
    x.add_argument("--force-reopen", action="store_true")
    x.set_defaults(func=cmd_matrix)
    x = s.add_parser("quarantine", help="karantina listesi")
    x.add_argument("--root", default=".")
    x.set_defaults(func=cmd_quarantine)
    x = s.add_parser("publish", help="her zaman BLOCKED (politika)")
    x.set_defaults(func=cmd_publish)
    x = s.add_parser("selftest", help="birim + vektor testlerini calistir")
    x.set_defaults(func=cmd_selftest)
    return p
def main(argv=None):
    a = build_parser().parse_args(argv)
    return a.func(a)
if __name__ == "__main__":
    sys.exit(main())
