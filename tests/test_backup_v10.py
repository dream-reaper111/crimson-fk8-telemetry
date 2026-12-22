import tempfile
import unittest
from pathlib import Path

from scripts.backup_restore import backup
from session_store import SessionStore


class BackupTests(unittest.TestCase):
    def test_backup_restore_and_prune(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "source.sqlite"
            db = SessionStore(source)
            sid = db.start()
            db.append(sid, {"schema": 1, "source": "OBD", "fields": {}, "quality": {}})
            db.finish(sid)
            db.close()
            copied = Path(temp) / "copy.sqlite"
            backup(source, copied)
            with self.assertRaises(ValueError):
                backup(source, copied)
            restored = Path(temp) / "restored.sqlite"
            backup(copied, restored)
            db = SessionStore(restored)
            self.assertEqual(db.sessions()[0]["samples"], 1)
            self.assertEqual(db.prune(0), 0)
            self.assertEqual(db.prune(float("inf")), 1)
            self.assertEqual(db.sessions(), [])
            db.close()
