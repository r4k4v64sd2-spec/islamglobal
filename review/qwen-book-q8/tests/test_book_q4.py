"""Q4 birim + vektor + senaryo testleri."""
import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from igbook import (coverage, hashing, jsonschema_lite, languages, matrix_adapter,  # noqa: E402
                    pipeline, probes, report, safepath, schemas)
from igbook.status import BLOCKED, FAIL, NOT_RUN, PASS                              # noqa: E402
from tools import fixtures                                                          # noqa: E402
with open(os.path.join(ROOT, "vectors", "ingest_vectors.json"), encoding="utf-8") as h:
    VS = json.load(h)
WORK = BUNDLE = REGISTRY = REPORT = None
NOW = "2027-01-01"
def setUpModule():
    global WORK, BUNDLE, REGISTRY, REPORT
    WORK = tempfile.mkdtemp(prefix="igbook-q4-")
    _, BUNDLE = fixtures.write_bundle(WORK)
    REGISTRY = fixtures.write_fixture_registry(WORK, VS["fixture_languages"])
    REPORT = pipeline.ingest(WORK, BUNDLE, registry_path=REGISTRY,
                             expected_languages=VS["fixture_languages"], now=NOW)
def tearDownModule():
    if WORK:
        shutil.rmtree(WORK, ignore_errors=True)
def result(aid):
    for a in REPORT["assets"]:
        if a["asset_id"] == aid:
            return a
    raise AssertionError("varlik raporda yok: " + aid)
class VectorTests(unittest.TestCase):
    """Her vektor ayri test olarak raporlanir."""
def _asset(v):
    def run(self):
        a = result(v["asset_id"])
        self.assertEqual(a["status"], v["expect_status"], a["reason"])
        self.assertEqual(a["lifecycle"], v["expect_lifecycle"], a["reason"])
        for t in v["contains"]:
            self.assertIn(t, a["reason"], v["id"] + " neden eksik: " + t)
        self.assertFalse(a["public_release"])
    run.__doc__ = v["id"] + " " + v["name"]
    return run
def _scen(v):
    def run(self):
        s = v["scenario"]
        if s == "empty_archive":
            reg, _ = languages.load_registry(WORK, REGISTRY, 3)
            cov = coverage.build(BUNDLE["works"], BUNDLE["editions"], [], reg, None)
            self.assertEqual(cov["status"], BLOCKED)
            self.assertIn("EMPTY_ARCHIVE_NO_PASS", cov["reason"])
        elif s == "registry_missing":
            reg, b = languages.load_registry(WORK, os.path.join(WORK, "yok.json"))
            self.assertIsNone(reg)
            self.assertEqual(b["reason"], "LANGUAGE_REGISTRY_MISSING")
            self.assertEqual(b["expected_count"], 181)
        elif s == "registry_count_mismatch":
            reg, b = languages.load_registry(WORK, REGISTRY, 181)
            self.assertIsNone(reg)
            self.assertEqual(b["reason"], "LANGUAGE_REGISTRY_COUNT_MISMATCH")
            self.assertEqual(b["found_count"], 3)
        elif s == "fake_coverage":
            for row in REPORT["coverage"]["works"]:
                for c in row["cells"]:
                    if any(m.get("lifecycle") == "QUARANTINED" for m in c["modes"].values()):
                        self.assertNotEqual(c["status"], PASS, "karantina kapsamda sayildi")
            de = [c for r in REPORT["coverage"]["works"] for c in r["cells"]
                  if c["bcp47"] == "de-Latn"]
            self.assertTrue(de)
            for c in de:
                self.assertEqual(c["covered_modes"], [])
        elif s == "matrix_preserve":
            old = {"matrix_version": "ig-matrix-1.0.0", "entries": [
                {"work_id": "W-RISALA", "edition_id": "E-RISALA-TR", "language_bcp47": "tr-latn",
                 "state": "completed", "modes": ["digital"],
                 "evidence": [{"kind": "legacy", "note": "eski kanit"}]}]}
            merged, plan = matrix_adapter.merge(old, REPORT, NOW)
            self.assertEqual(len(plan["preserved"]), 1)
            self.assertEqual(plan["reopened"], [])
            self.assertEqual(plan["evidence_deleted"], 0)
            e = [x for x in merged["entries"] if x["edition_id"] == "E-RISALA-TR"
                 and x["language_bcp47"] == "tr-latn"][0]
            self.assertEqual(e["state"], "completed")
            self.assertEqual(e["evidence"][0]["kind"], "legacy")
            self.assertGreater(len(e["evidence"]), 1)
            merged2, plan2 = matrix_adapter.merge(old, REPORT, NOW, force_reopen=True)
            self.assertEqual(len(plan2["reopened"]), 1)
        elif s == "publish_blocked":
            from igbook.cli import cmd_publish
            self.assertEqual(cmd_publish(None), 2)
        elif s == "ledger_append_only":
            before = len(pipeline.ledger_read(WORK))
            self.assertGreater(before, 0)
            pipeline.ledger_append(WORK, {"kind": "test", "evaluated_at": NOW})
            self.assertEqual(len(pipeline.ledger_read(WORK)), before + 1)
            self.assertEqual(pipeline.ledger_read(WORK)[0]["kind"], "asset_evaluation")
        elif s == "quarantine_manifest":
            items = pipeline.quarantine_list(WORK)
            self.assertTrue(items)
            for i in items:
                self.assertFalse(i["public_release"])
                self.assertTrue(i["reasons"])
                self.assertEqual(len(i["sha256"]), 64)
                self.assertTrue(os.path.isfile(os.path.join(WORK, i["quarantined_file"])))
                self.assertTrue(os.path.isfile(os.path.join(WORK, i["original_path"])))
        else:
            self.fail("bilinmeyen senaryo: " + s)
    run.__doc__ = v["id"] + " " + v["name"]
    return run
for _v in VS["vectors"]:
    setattr(VectorTests, "test_" + _v["id"],
            (_asset if _v["kind"] == "asset" else _scen)(_v))
class UnitTests(unittest.TestCase):
    def test_vector_count(self):
        self.assertGreaterEqual(len(VS["vectors"]), 25)
    def test_bundle_schema_clean(self):
        self.assertEqual(REPORT["schema_problems"], [])
    def test_sha256_known_vectors(self):
        self.assertEqual(hashing.sha256_bytes(b"abc"),
                         "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        self.assertEqual(hashing.sha256_bytes(b""),
                         "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
        for t in ["ISLAMGLOBAL", "Kur'an tefsir sentetik"]:
            self.assertEqual(hashing.sha256_bytes(t.encode("utf-8")),
                             hashlib.sha256(t.encode("utf-8")).hexdigest())
    def test_path_rules(self):
        self.assertEqual(safepath.check_relative_path("inbox/ok.pdf"), [])
        self.assertIn("PATH_TRAVERSAL", safepath.check_relative_path("../evil.pdf"))
        self.assertIn("PATH_ABSOLUTE", safepath.check_relative_path("/etc/passwd"))
        self.assertIn("PATH_TRAVERSAL", safepath.check_relative_path(".." + chr(92) + "evil.pdf"))
        self.assertIn("PATH_NULL_BYTE", safepath.check_relative_path("a" + chr(0) + "b.pdf"))
    def test_zip_member_rules(self):
        self.assertIn("ZIP_PATH_TRAVERSAL", safepath.check_zip_member("../../etc/passwd"))
        self.assertIn("ZIP_PATH_ABSOLUTE", safepath.check_zip_member("/etc/passwd"))
        self.assertEqual(safepath.check_zip_member("OEBPS/ch1.xhtml"), [])
    def test_schema_validator(self):
        s = {"type": "object", "required": ["a"], "additionalProperties": False,
             "properties": {"a": {"type": "integer", "minimum": 1, "maximum": 3}}}
        self.assertEqual(jsonschema_lite.validate({"a": 2}, s), [])
        self.assertTrue(jsonschema_lite.validate({"a": 9}, s))
        self.assertTrue(jsonschema_lite.validate({"a": 2, "b": 1}, s))
        self.assertTrue(jsonschema_lite.validate({"a": True}, s))
        self.assertTrue(jsonschema_lite.validate({}, s))
        ref = {"$defs": {"x": {"type": "string"}}, "properties": {"v": {"$ref": "#/$defs/x"}}}
        self.assertEqual(jsonschema_lite.validate({"v": "ok"}, ref), [])
        self.assertTrue(jsonschema_lite.validate({"v": 1}, ref))
    def test_pdf_measurements(self):
        f = probes.pdf_probe(os.path.join(WORK, "inbox", "print_tr.pdf"))
        self.assertEqual(f["page_count_actual"], 2)
        self.assertEqual(f["page_count_declared"], 2)
        self.assertAlmostEqual(f["min_effective_ppi"], 300.0, delta=1.0)
        self.assertTrue(all(x["embedded"] for x in f["fonts"]))
        low = probes.pdf_probe(os.path.join(WORK, "inbox", "lowres.pdf"))
        self.assertAlmostEqual(low["min_effective_ppi"], 150.0, delta=1.0)
        nf = probes.pdf_probe(os.path.join(WORK, "inbox", "nofont.pdf"))
        self.assertTrue(any(not x["embedded"] for x in nf["fonts"]))
        self.assertIn("PDF_TRUNCATED",
                      probes.pdf_probe(os.path.join(WORK, "inbox", "trunc.pdf"))["reasons"])
        self.assertIn("PDF_PAGE_COUNT_MISMATCH",
                      probes.pdf_probe(os.path.join(WORK, "inbox", "count.pdf"))["reasons"])
    def test_epub_structure(self):
        f = probes.epub_probe(os.path.join(WORK, "inbox", "risala_ar.epub"))
        self.assertEqual(f["reasons"], [])
        self.assertEqual(f["direction"], "rtl")
        self.assertEqual(f["languages"], ["ar"])
        self.assertEqual(len(f["chapters"]), 2)
        self.assertTrue(f["mimetype_stored"])
        self.assertTrue(f["nav_found"])
        self.assertIn("ZIP_PATH_TRAVERSAL",
                      probes.epub_probe(os.path.join(WORK, "inbox", "trav.epub"))["reasons"])
        bomb = probes.epub_probe(os.path.join(WORK, "inbox", "bomb.epub"))["reasons"]
        self.assertIn("ZIP_ENTRY_TOO_LARGE", bomb)
    def test_html_accessibility(self):
        f = probes.html_probe(os.path.join(WORK, "inbox", "tefsir_ar.html"))
        self.assertEqual(f["html_dir"], "rtl")
        self.assertEqual(f["html_lang"], "ar")
        self.assertTrue(f["unicode_nfc"])
        self.assertEqual(f["images_missing_alt"], 0)
        self.assertEqual(f["remote_refs"], [])
        bad = probes.html_probe(os.path.join(WORK, "inbox", "badmeta.html"))["reasons"]
        for r in ("HTML_LANG_MISSING", "HTML_DIR_MISSING", "HTML_CHARSET_NOT_UTF8"):
            self.assertIn(r, bad)
    def test_audio_durations(self):
        self.assertEqual(probes.audio_probe(os.path.join(WORK, "inbox", "listen_tr.wav"),
                                            "wav")["duration_ms"], 3000)
        self.assertEqual(probes.audio_probe(os.path.join(WORK, "inbox", "listen_ar.wav"),
                                            "wav")["duration_ms"], 4000)
        m = probes.audio_probe(os.path.join(WORK, "inbox", "probe_only.mp3"), "mp3")
        self.assertEqual(m["frames"], 100)
        self.assertEqual(m["duration_ms"], 2612)
    def test_sniffing(self):
        self.assertEqual(probes.sniff(os.path.join(WORK, "inbox", "print_tr.pdf"))[0], "pdf")
        self.assertEqual(probes.sniff(os.path.join(WORK, "inbox", "risala_tr.epub"))[0], "epub")
        self.assertEqual(probes.sniff(os.path.join(WORK, "inbox", "listen_tr.wav"))[0], "wav")
        self.assertEqual(probes.sniff(os.path.join(WORK, "inbox", "probe_only.mp3"))[0], "mp3")
        self.assertIsNone(probes.sniff(os.path.join(WORK, "inbox", "corrupt.epub"))[0])
    def test_rights_not_substitutable(self):
        from igbook.rights import evaluate
        ed = json.loads(json.dumps([e for e in BUNDLE["editions"]
                                    if e["edition_id"] == "E-RISALA-TR"][0]))
        ed["rights"]["redistribution"] = {"status": "missing", "holder": None,
                                          "evidence_ref": None, "decided_at": None}
        gates = evaluate(ed, "download", NOW)
        self.assertTrue(any(g.reason == "REDISTRIBUTION_RIGHT_MISSING" for g in gates))
        self.assertTrue(any(g.status == PASS and g.gate == "scholarly" for g in gates))
    def test_lifecycle_counts(self):
        s = REPORT["summary"]
        self.assertEqual(s["assets"], 40)
        self.assertEqual(s["ingested"], 10)
        self.assertEqual(s["catalog_only"], 1)
        self.assertEqual(s["missing_source"], 1)
        self.assertEqual(s["quarantined"], 28)
        self.assertEqual(s["public_release_count"], 0)
        self.assertEqual(len(s["duplicate_sha_across_languages"]), 1)
    def test_coverage_counts(self):
        cov = REPORT["coverage"]
        self.assertEqual(cov["status"], PASS)
        rows = dict((r["work_id"], r) for r in cov["works"])
        self.assertEqual(rows["W-RISALA"]["covered_languages"], 2)
        self.assertEqual(rows["W-BUKHARI"]["covered_languages"], 1)
        self.assertEqual(rows["W-TEFSIR"]["covered_languages"], 1)
    def test_report_shapes(self):
        d = report.build(REPORT)
        self.assertFalse(d["policy"]["public_release"])
        self.assertEqual(d["policy"]["network_calls"], "none")
        self.assertIn("## Dil kapsami", report.to_markdown(d))
        self.assertEqual(json.loads(report.to_json(d))["summary"]["assets"], 40)
    def test_no_network_imports(self):
        for n in os.listdir(os.path.join(ROOT, "igbook")):
            if not n.endswith(".py"):
                continue
            with open(os.path.join(ROOT, "igbook", n), encoding="utf-8") as h:
                t = h.read()
            for bad in ("import socket", "import urllib", "import requests", "http.client"):
                self.assertNotIn(bad, t)
    def test_schema_export(self):
        out = schemas.export(os.path.join(WORK, "schema"))
        self.assertEqual(len(out), len(schemas.ALL_SCHEMAS))
        for p in out:
            with open(p, encoding="utf-8") as h:
                self.assertIn("$schema", json.load(h))
    def test_cli_coverage_quarantine_matrix(self):
        from igbook import cli
        rp = os.path.join(WORK, "out", "report.json")
        report.to_json(report.build(REPORT), rp)
        class A:
            pass
        a = A(); a.report = rp
        self.assertEqual(cli.cmd_coverage(a), 0)
        a = A(); a.root = WORK
        self.assertEqual(cli.cmd_quarantine(a), 0)
        a = A(); a.report = rp; a.matrix = os.path.join(WORK, "matrix.json")
        a.out = os.path.join(WORK, "out", "merged.json"); a.init = True; a.force_reopen = False
        self.assertEqual(cli.cmd_matrix(a), 0)
        with open(a.out, encoding="utf-8") as h:
            merged = json.load(h)
        self.assertTrue(merged["adapter"]["old_evidence_preserved"])
        a2 = A(); a2.report = rp; a2.matrix = os.path.join(WORK, "yok-matris.json")
        a2.out = os.path.join(WORK, "out", "m2.json"); a2.init = False; a2.force_reopen = False
        self.assertEqual(cli.cmd_matrix(a2), 2)
if __name__ == "__main__":
    unittest.main(verbosity=2)
