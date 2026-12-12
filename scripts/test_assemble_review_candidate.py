import hashlib
import tempfile
import unittest
from pathlib import Path
from assemble_review_candidate import read_record, add_review_guide_links

class ArtifactTest(unittest.TestCase):
    def test_exact_record(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            raw = b"review fixture"
            (p / "asset").write_bytes(raw)
            row = {"file": "asset", "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
            self.assertEqual(read_record(p, row, "asset"), raw)
            (p / "asset").write_bytes(b"modified bytes")
            with self.assertRaises(ValueError):
                read_record(p, row, "asset")

    def test_unexpected_path(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                read_record(Path(d), {"file": "../other"}, "asset")


CODES = 'am ar bn de es fa fil fr ha hi id it ja ko ms nl pa pl pt ru so sw ta te th uk ur uz vi zh-Hans zh-Hant'.split()

def card(code):
    return f'<article><a href="/locale?lang={code}" lang="{code}">Name</a></article>'

class GuideLinksTest(unittest.TestCase):
    def test_all_guides_and_existing_navigation(self):
        source = '<meta name="robots" content="noindex,follow">' + ''.join(map(card, CODES))
        result = add_review_guide_links(source, CODES)
        self.assertEqual(result.count('href="/lang/'), 31)
        self.assertIn('noindex,follow', result)
        for code in CODES:
            self.assertIn(f'href="/locale?lang={code}"', result)
            self.assertIn(f'href="/lang/{code}"', result)

    def test_missing_duplicate_or_invalid_card_fails(self):
        for source, codes in [('', ['ar']), (card('ar') * 2, ['ar']), (card('ar'), ['../ar'])]:
            with self.assertRaises(ValueError):
                add_review_guide_links(source, codes)

    def test_rtl_card_preserved(self):
        source = card('ar').replace('lang="ar">', 'lang="ar" dir="rtl">')
        self.assertIn('lang="ar" dir="rtl">', add_review_guide_links(source, ['ar']))


if __name__ == "__main__":
    unittest.main()
