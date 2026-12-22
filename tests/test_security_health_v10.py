import hashlib
import tempfile
import unittest
from pathlib import Path

from scripts.security_health import verify_checksums


class SecurityHealthTests(unittest.TestCase):
    def test_checksum_integrity(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "a.txt").write_text("original")
            digest = hashlib.sha256(b"original").hexdigest()
            (root / "SHA256SUMS").write_text(f"{digest}  a.txt\n")
            self.assertEqual(verify_checksums(root)["a.txt"], "OK")
            (root / "a.txt").write_text("changed")
            self.assertEqual(verify_checksums(root)["a.txt"], "CHANGED")
