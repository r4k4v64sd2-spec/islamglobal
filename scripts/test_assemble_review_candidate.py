import hashlib
import tempfile
import unittest
from pathlib import Path
from assemble_review_candidate import read_record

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

if __name__ == "__main__":
    unittest.main()
