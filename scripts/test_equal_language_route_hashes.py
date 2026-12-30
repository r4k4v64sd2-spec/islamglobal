import tempfile,unittest
from pathlib import Path
from check_equal_language_coverage import page_payload,digest
class RouteHashTests(unittest.TestCase):
    def test_locale_variant_drift_changes_unit_digest(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/'page.html').write_text('original root',encoding='utf-8')
            (root/'page-en.html').write_text('first locale',encoding='utf-8')
            paths=['page.html','page-en.html']
            first=page_payload(root,'page.html',paths)
            self.assertEqual(digest(first),digest(page_payload(root,'page.html',list(reversed(paths)))))
            (root/'page-en.html').write_text('changed locale',encoding='utf-8')
            second=page_payload(root,'page.html',paths)
            self.assertEqual(first['source_bytes_sha256'],second['source_bytes_sha256'])
            self.assertNotEqual(first['route_bytes_sha256']['page-en.html'],second['route_bytes_sha256']['page-en.html'])
            self.assertNotEqual(digest(first),digest(second))
            (root/'page-en.html').unlink()
            with self.assertRaises(FileNotFoundError):page_payload(root,'page.html',paths)
    def test_root_drift_changes_unit_digest(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);p=root/'page.html';p.write_text('first')
            a=digest(page_payload(root,'page.html',['page.html']));p.write_text('second')
            self.assertNotEqual(a,digest(page_payload(root,'page.html',['page.html'])))
if __name__=='__main__':unittest.main()
