import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from tools.fetch_engine import acquire, verify

class FetchTests(unittest.TestCase):
    def test_valid_and_corrupt(self):
        data = b"test asset"
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            src = root / "source"
            src.write_bytes(data)
            asset = {"name":"engine.zip","size":len(data),"sha256":hashlib.sha256(data).hexdigest(),"url":src.as_uri()}
            out = acquire(asset, root / "out")
            self.assertTrue(verify(out, asset))
            with patch("urllib.request.urlopen", side_effect=AssertionError("unexpected download")):
                self.assertEqual(acquire(asset, root / "out"), out)
            out.write_bytes(b"corrupt")
            with self.assertRaises(ValueError):
                acquire(asset, root / "out")
            bad = dict(asset, sha256="0"*64)
            with self.assertRaises(ValueError):
                acquire(bad, root / "bad")
            self.assertEqual(list((root / "bad").iterdir()), [])
    def test_reject_traversal(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                acquire({"name":"../bad"}, Path(d))

if __name__ == "__main__":
    unittest.main()
