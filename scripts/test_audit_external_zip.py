import hashlib
import stat
import tempfile
import unittest
import warnings
import zipfile
from pathlib import Path
from unittest.mock import patch

from audit_external_zip import audit

class ExternalZipTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "candidate.zip"

    def pack(self, entries=None, manifest=None, extras=()):
        entries = {"index.html": b"<html>review</html>", "site/app.js": b"// review"} if entries is None else entries
        if manifest is None:
            manifest = "".join(f"{hashlib.sha256(content).hexdigest()}  {name}\n"
                               for name, content in entries.items())
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            with zipfile.ZipFile(self.path, "w", compression=zipfile.ZIP_DEFLATED) as z:
                for name, content in entries.items():
                    z.writestr(name, content)
                z.writestr("SHA256SUMS.txt", manifest)
                for name, content in extras:
                    z.writestr(name, content)
        return self.path

    def test_readonly_success(self):
        self.pack()
        original = self.path.read_bytes()
        result = audit(self.path)
        self.assertEqual(result["files_verified"], 2)
        self.assertEqual(result["archive_sha256"], hashlib.sha256(original).hexdigest())
        self.assertFalse(result["expected_archive_sha256_matched"])
        self.assertFalse(result["production_ready"])
        self.assertFalse(result["origin_authenticated"])
        self.assertFalse(result["content_approved"])
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(list(Path(self.tmp.name).iterdir()), [self.path])

    def test_independent_archive_digest(self):
        self.pack()
        digest = hashlib.sha256(self.path.read_bytes()).hexdigest()
        result = audit(self.path, expected_archive_sha256=digest.upper())
        self.assertTrue(result["expected_archive_sha256_matched"])
        self.assertFalse(result["origin_authenticated"])
        self.assertFalse(result["production_ready"])

    def test_repacked_consistent_manifest_rejected_by_independent_digest(self):
        self.pack({"index.html": b"original"})
        original_digest = hashlib.sha256(self.path.read_bytes()).hexdigest()
        self.pack({"index.html": b"replacement"})
        self.assertTrue(audit(self.path)["manifest_verified"])
        with self.assertRaisesRegex(ValueError, "independent archive SHA-256 mismatch"):
            audit(self.path, expected_archive_sha256=original_digest)

    def test_invalid_independent_digest(self):
        self.pack()
        for value in ("", "0"*63, "z"*64, 42):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "invalid independent"):
                audit(self.path, expected_archive_sha256=value)

    def test_missing_entry(self):
        with self.assertRaises(ValueError):
            audit(self.pack({"app.js": b"x"}))

    def test_nested_entry(self):
        self.assertTrue(audit(self.pack({"site-v30/index.html": b"x"}),
                              "site-v30/index.html")["manifest_verified"])

    def test_tampered_digest(self):
        with self.assertRaises(ValueError):
            audit(self.pack({"index.html": b"changed"}, "0"*64+"  index.html\n"))

    def test_unlisted_file(self):
        with self.assertRaises(ValueError):
            audit(self.pack(extras=[("extra.js", b"x")]))

    def test_missing_manifest(self):
        with zipfile.ZipFile(self.path, "w") as z:
            z.writestr("index.html", b"x")
        with self.assertRaises(ValueError):
            audit(self.path)

    def test_path_traversal_and_windows_paths(self):
        for name in ("../escape", "/absolute", "a/../b", "C:/file", "a\\b",
                     "a//b", "NUL.txt", "a. /x", "a/\x01b"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                audit(self.pack(extras=[(name, b"x")]))

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            audit(self.pack(extras=[("index.html", b"x")]))

    def test_implicit_directory_case_collision(self):
        for paths in (("Media/tr/a", "media/en/b"),
                      ("site/Images/a", "site/images/b"),
                      ("site/images/b", "site/Images/a")):
            with self.subTest(paths=paths):
                self.pack({"index.html": b"review", paths[0]: b"a", paths[1]: b"b"})
                with self.assertRaisesRegex(ValueError, "directory spelling"):
                    audit(self.path)

    def test_explicit_directory_case_collision(self):
        self.pack(extras=[("Site/", b"")])
        with self.assertRaisesRegex(ValueError, "directory spelling"):
            audit(self.path)

    def test_matching_directory_spelling(self):
        self.pack(extras=[("site/", b"")])
        self.assertEqual(audit(self.path)["files_verified"], 2)

    def test_case_collision(self):
        with self.assertRaises(ValueError):
            audit(self.pack(extras=[("INDEX.HTML", b"x")]))

    def test_file_directory_collision(self):
        with self.assertRaises(ValueError):
            audit(self.pack(extras=[("index.html/child", b"x")]))

    def test_symlink(self):
        link = zipfile.ZipInfo("link")
        link.create_system = 3
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        with self.assertRaises(ValueError):
            audit(self.pack(extras=[(link, b"/etc/passwd")]))

    def test_manifest_duplicate(self):
        row = hashlib.sha256(b"x").hexdigest()+"  index.html\n"
        with self.assertRaises(ValueError):
            audit(self.pack({"index.html": b"x"}, row+row))

    def test_limits(self):
        self.pack()
        for key in ("MAX_MEMBER", "MAX_ARCHIVE", "MAX_TOTAL", "MAX_MEMBERS"):
            with self.subTest(key=key), patch("audit_external_zip."+key, 1):
                with self.assertRaises(ValueError):
                    audit(self.path)

    def test_manifest_not_rewritten(self):
        self.pack({"index.html": b"x"}, "invalid\n")
        original = self.path.read_bytes()
        with self.assertRaises(ValueError):
            audit(self.path)
        self.assertEqual(self.path.read_bytes(), original)

if __name__ == "__main__":
    unittest.main()
