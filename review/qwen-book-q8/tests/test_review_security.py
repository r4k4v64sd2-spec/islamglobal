"""Independent review-only admission guards, synthetic files only."""
import copy
import json
import os
import tempfile
import unittest
from unittest.mock import patch
from igbook import pipeline, languages, rights, matrix_adapter, modes
from tools import fixtures
from pathlib import Path

class ReviewSecurity(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        _, self.bundle = fixtures.write_bundle(self.root)
        self.registry = fixtures.write_fixture_registry(self.root)
    def run_ingest(self, bundle=None):
        return pipeline.ingest(self.root, self.bundle if bundle is None else bundle,
                               self.registry, 3, now="2027-01-01", write_evidence=False)
    def test_malformed_bundle_rejected(self):
        r = self.run_ingest({"assets": "invalid"})
        self.assertEqual(r["coverage"]["reason"], "INVALID_BUNDLE_SCHEMA")
        self.assertEqual(r["assets"], [])
    def test_duplicate_asset_ids_rejected(self):
        self.bundle["assets"].append(copy.deepcopy(self.bundle["assets"][0]))
        self.assertEqual(self.run_ingest()["coverage"]["reason"], "INVALID_BUNDLE_SCHEMA")
    def test_fixture_does_not_accept_real_asset(self):
        self.bundle["assets"][0]["synthetic"] = False
        self.assertEqual(self.run_ingest()["coverage"]["reason"], "REAL_EVIDENCE_REVIEW_REQUIRED")
    def test_nonfixture_registry_blocked(self):
        p = Path(self.registry)
        r = json.loads(p.read_text()); r["fixture"] = False; p.write_text(json.dumps(r))
        self.assertEqual(self.run_ingest()["coverage"]["reason"], "REAL_EVIDENCE_REVIEW_REQUIRED")
    def test_distinct_iso_required(self):
        p = Path(self.registry)
        r = json.loads(p.read_text()); r["languages"][1]["iso639_3"] = r["languages"][0]["iso639_3"]
        p.write_text(json.dumps(r))
        self.assertEqual(languages.load_registry(self.root, self.registry, 3)[1]["reason"], "LANGUAGE_REGISTRY_INVALID")
    def test_output_ledger_symlink_blocked(self):
        f = Path(self.root)/"witness.txt"; f.write_text("untouched")
        os.symlink(f, Path(self.root)/pipeline.LEDGER)
        self.assertEqual(self.run_ingest()["coverage"]["reason"], "OUTPUT_SYMLINK_REFUSED")
        self.assertEqual(f.read_text(), "untouched")
    def test_quarantine_symlink_blocked(self):
        q = Path(self.root)/pipeline.QDIR; q.mkdir()
        f = Path(self.root)/"witness.txt"; f.write_text("untouched")
        os.symlink(f, q/"out")
        self.assertEqual(self.run_ingest()["coverage"]["reason"], "OUTPUT_SYMLINK_REFUSED")
    def test_digital_prepass_does_not_hash_external_file(self):
        asset = next(a for a in self.bundle["assets"] if a["mode"] == "digital")
        with tempfile.TemporaryDirectory() as outside:
            p = Path(outside)/"witness"; p.write_text("synthetic witness")
            asset["path"] = str(p)
            original = pipeline.sha256_file
            def check(target):
                self.assertNotEqual(os.path.realpath(target), str(p))
                return original(target)
            with patch.object(pipeline, "sha256_file", side_effect=check):
                res = self.run_ingest()
            self.assertTrue(any("PATH_ABSOLUTE" in x["reason"] for x in res["assets"]))
    def test_future_rights_rejected(self):
        rec={"status":"granted","holder":"fixture","evidence_ref":"fixture","decided_at":"2028-01-01","scope":["print"]}
        self.assertIn("REDISTRIBUTION_DECISION_IN_FUTURE", [g.reason for g in rights._record("redistribution",rec,"print",True,"2027-01-01")])
    def test_invalid_rights_date_rejected(self):
        rec={"status":"granted","holder":"fixture","evidence_ref":"fixture","decided_at":"2027-02-31","scope":["print"]}
        self.assertIn("REDISTRIBUTION_DECISION_DATE_INVALID", [g.reason for g in rights._record("redistribution",rec,"print",True,"2027-01-01")])
    def test_matrix_rejects_unverified_report(self):
        with self.assertRaisesRegex(ValueError,"REAL_MATRIX_UPDATE_BLOCKED"):
            matrix_adapter.merge({"entries":[]},{"registry":{"fixture":False},"assets":[]},"2027-01-01")
    def test_fixture_matrix_marked_not_production(self):
        r = self.run_ingest()
        m,_=matrix_adapter.merge({"entries":[]},r,"2027-01-01")
        self.assertFalse(m["adapter"]["production_eligible"])
        self.assertTrue(m["adapter"]["fixture_only"])
