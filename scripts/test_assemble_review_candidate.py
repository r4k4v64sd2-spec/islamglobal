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
        self.assertEqual(set(REVIEW_LINK_LABELS), set(CODES))
        for code in CODES:
            self.assertIn(f'href="/locale?lang={code}"', result)
            direction = 'rtl' if code in ('ar', 'fa', 'ur') else 'ltr'
            self.assertIn(f'href="/lang/{code}" lang="{code}" dir="{direction}">{REVIEW_LINK_LABELS[code]}</a>', result)
        self.assertNotIn('Draft reference guide', result)

    def test_missing_duplicate_or_invalid_card_fails(self):
        for source, codes in [('', ['ar']), (card('ar') * 2, ['ar']), (card('ar'), ['../ar']), (card('xx'), ['xx'])]:
            with self.assertRaises(ValueError):
                add_review_guide_links(source, codes)

    def test_rtl_card_preserved(self):
        source = card('ar').replace('lang="ar">', 'lang="ar" dir="rtl">')
        result = add_review_guide_links(source, ['ar'])
        self.assertIn('href="/locale?lang=ar" lang="ar" dir="rtl">Name</a>', result)
        self.assertIn('href="/lang/ar" lang="ar" dir="rtl">مسودة الدليل</a>', result)
        self.assertEqual(review_link_direction('fa'), 'rtl')
        self.assertEqual(review_link_direction('ur'), 'rtl')
        self.assertEqual(review_link_direction('fr'), 'ltr')


from check_legacy_locale_parity import REVIEW_DESCRIPTIONS, review_description_html, DescriptionHead, REVIEW_LINK_LABELS, review_link_direction

class GuideDescriptionTest(unittest.TestCase):
    def test_all_locales_and_body_preserved(self):
        self.assertEqual(set(REVIEW_DESCRIPTIONS), set(CODES))
        self.assertEqual(len(set(REVIEW_DESCRIPTIONS.values())), 31)
        for code in CODES:
            body = '<body><main>Existing content &amp; references</main></body></html>'
            source = f'<html lang="{code}"><head><title>Guide</title><meta name="robots" content="noindex,follow"></head>' + body
            result = review_description_html(source, code)
            parsed = DescriptionHead()
            parsed.feed(result)
            self.assertEqual(parsed.descriptions, [(True, REVIEW_DESCRIPTIONS[code])])
            self.assertTrue(result.endswith(body))
            self.assertIn('noindex,follow', result)
            self.assertEqual(review_description_html(result, code), result)

    def test_bad_head_existing_metadata_and_unknown_locale_fail(self):
        for source, code in [
            ('<html><body>Guide</body></html>', 'fr'),
            ('<head></head><head></head>', 'fr'),
            ('<head><meta name="description" content="Other"></head>', 'fr'),
            ('<head></head><body><meta name="description" content="Other"></body>', 'fr'),
            ('<head></head>', 'xx'),
        ]:
            with self.assertRaises(ValueError):
                review_description_html(source, code)


class IndexIdentityTest(unittest.TestCase):
    def test_actual_source_and_negative_variants(self):
        import json
        from check_legacy_locale_parity import index_routes, index_identity_errors
        site = Path(__file__).resolve().parents[1] / 'site'
        locales = json.loads((site / 'locales/navigation.json').read_text(encoding='utf-8'))['locales']
        source = json.loads((site / 'kuran.json').read_text(encoding='utf-8'))
        routes = index_routes(locales)
        self.assertEqual(len(routes), 33)
        for code in ('tr', 'en', 'fa', 'uk'):
            locale = next(x for x in locales if x['code'] == code)
            html = (site / (routes[code][1:] + '.html')).read_text(encoding='utf-8')
            self.assertEqual(index_identity_errors(html, locale, routes, source), [])
            for changed in (
                html.replace('lang="' + code + '"', 'lang="zz"', 1),
                html.replace('noindex,follow', 'index,follow'),
                html.replace('https://quran.com/114"', 'https://quran.com/113"'),
                html.replace('href="/kuran-uk"', 'href="/kuran-en"', 1),
                '<html lang="' + code + '"><main>Fallback</main></html>',
            ):
                self.assertNotEqual(changed, html)
                self.assertTrue(index_identity_errors(changed, locale, routes, source))
        with self.assertRaises(ValueError):
            index_routes(locales[:-1])


class ProtectedIndexTest(unittest.TestCase):
    def test_copy_preserves_exact_bytes_and_detects_tampering(self):
        from assemble_review_candidate import protected_index_hashes, verify_protected_indexes
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            source, candidate = root / "source", root / "candidate"
            source.mkdir()
            candidate.mkdir()
            for folder in (source, candidate):
                (folder / "kuran.json").write_bytes(b'{"fixture":true}')
                (folder / "kuran-ar.html").write_bytes(b'<html lang="ar"></html>')
            expected = protected_index_hashes(source, ["kuran.json", "kuran-ar.html"])
            verify_protected_indexes(candidate, expected)
            (candidate / "kuran-ar.html").write_bytes(b'<html lang="en"></html>')
            with self.assertRaisesRegex(ValueError, "bytes changed"):
                verify_protected_indexes(candidate, expected)

    def test_missing_and_symlink_fail_closed(self):
        from assemble_review_candidate import protected_index_hashes
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "real").write_bytes(b"fixture")
            with self.assertRaisesRegex(ValueError, "Missing or unsafe"):
                protected_index_hashes(root, ["kuran.json"])
            (root / "kuran.json").symlink_to(root / "real")
            with self.assertRaisesRegex(ValueError, "Missing or unsafe"):
                protected_index_hashes(root, ["kuran.json"])



class MediaMarkupTest(unittest.TestCase):
    def test_real_markup_and_boolean_attribute_semantics(self):
        from assemble_review_candidate import audit_media_markup
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "safe.html").write_text('<audio controls></audio><video controls></video><!-- <audio autoplay> -->', encoding="utf-8")
            self.assertEqual(audit_media_markup(root)["autoplay_attributes"], [])
            (root / "unsafe.html").write_text('<AUDIO AUTOPLAY="false"></AUDIO>\n<video autoplay></video>', encoding="utf-8")
            result = audit_media_markup(root)
            self.assertEqual(result["pages_checked"], 2)
            self.assertEqual(result["autoplay_attributes"], [
                {"file": "unsafe.html", "tag": "audio", "line": 1},
                {"file": "unsafe.html", "tag": "video", "line": 2},
            ])

    def test_empty_tree_and_symlink_are_not_a_pass(self):
        from assemble_review_candidate import audit_media_markup
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with self.assertRaisesRegex(ValueError, "No HTML"):
                audit_media_markup(root)
            (root / "asset").write_text("<audio controls></audio>", encoding="utf-8")
            (root / "linked.html").symlink_to(root / "asset")
            with self.assertRaisesRegex(ValueError, "unsafe HTML"):
                audit_media_markup(root)


if __name__ == "__main__":
    unittest.main()
