import hashlib
import pathlib
import tempfile
import unittest
from recover_archived import inspect_guide, quarantine_rejected, recovery_items, static_preview_candidate, store_static_candidate

def guide(lang="ar", robots="noindex,follow", body="text"):
    return (f'<html lang="{lang}"><head><title>Guide</title>'
            f'<meta name="robots" content="{robots}"></head><body>{body}</body></html>').encode()

class RecoveryTest(unittest.TestCase):
    def test_static_guide(self):
        self.assertTrue(inspect_guide(guide(), "ar")["accepted"])

    def test_active_guide_still_rejected(self):
        result = inspect_guide(guide(body='<script src="/install.js"></script><p onclick="x()">text</p>'), "ar")
        self.assertFalse(result["accepted"])
        self.assertEqual(result["active_tags"], ["script"])
        self.assertEqual(result["active_attributes"], ["onclick"])

    def test_wrong_language_and_indexable_rejected(self):
        self.assertFalse(inspect_guide(guide(lang="tr"), "ar")["accepted"])
        self.assertFalse(inspect_guide(guide(robots="index,follow"), "ar")["accepted"])

    def test_quarantine_preserves_bytes_as_inert_file(self):
        raw = guide(body="<script>example</script>")
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            record = quarantine_rejected(raw, root, "lang/ar")
            self.assertEqual(record["file"], "rejected/lang/ar.bin")
            self.assertEqual(record["sha256"], hashlib.sha256(raw).hexdigest())
            self.assertEqual((root / record["file"]).read_bytes(), raw)
            self.assertFalse((root / "lang/ar.html").exists())

    def test_scope_unchanged(self):
        items = recovery_items("preview")
        self.assertEqual(len(items), 40)
        self.assertEqual(sum(p.startswith("lang/") for p, _ in items), 31)


    def test_exact_beacon_only_candidate(self):
        beacon = '<script defer="" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon="{}"></script>'
        raw = guide(body="before" + beacon + "after")
        clean = static_preview_candidate(raw, "ar")
        self.assertEqual(clean, guide(body="beforeafter"))
        self.assertTrue(inspect_guide(clean, "ar")["accepted"])
        self.assertFalse(inspect_guide(raw, "ar")["accepted"])

    def test_other_activity_never_allowed(self):
        beacon = '<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon="{}"></script>'
        self.assertIsNone(static_preview_candidate(guide(body=beacon + '<script>alert(1)</script>'), "ar"))
        self.assertIsNone(static_preview_candidate(guide(body=beacon + '<p onclick="x()">x</p>'), "ar"))
        self.assertIsNone(static_preview_candidate(guide(body=beacon + beacon), "ar"))
        self.assertIsNone(static_preview_candidate(guide(body=beacon.replace("beacon.min.js", "other.js")), "ar"))
        self.assertIsNone(static_preview_candidate(guide(body=beacon.replace("</script>", "alert(1)</script>")), "ar"))
        self.assertIsNone(static_preview_candidate(guide(body=beacon, robots="index"), "ar"))

    def test_candidate_inert_and_separate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            raw = guide()
            record = store_static_candidate(raw, root, "lang/ar")
            self.assertTrue(record["review_required"])
            self.assertEqual(record["sha256"], hashlib.sha256(raw).hexdigest())
            self.assertEqual((root / record["file"]).read_bytes(), raw)
            self.assertFalse((root / "lang/ar.html").exists())

if __name__ == "__main__":
    unittest.main()
