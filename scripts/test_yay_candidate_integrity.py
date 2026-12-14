import tempfile
import unittest
from pathlib import Path
from yay_candidate_integrity import REQUIRED, inventory, verify

class CandidateIntegrity(unittest.TestCase):
    def test_strict_inventory(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with self.assertRaises(ValueError):
                inventory(root)
            for name in REQUIRED:
                p = root / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(b"review")
            manifest = inventory(root)
            self.assertEqual(verify(root, manifest), len(REQUIRED))
            with self.assertRaises(ValueError):
                verify(root, {})
            p = root / "index.html"
            p.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                verify(root, manifest)
            p.write_bytes(b"review")
            (root / "extra.html").write_bytes(b"extra")
            with self.assertRaises(ValueError):
                verify(root, manifest)
            (root / "extra.html").unlink()
            p.unlink()
            with self.assertRaises(ValueError):
                verify(root, manifest)

if __name__ == "__main__":
    unittest.main()
