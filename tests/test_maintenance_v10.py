import tempfile
import time
import unittest
from pathlib import Path

from maintenance_store import MaintenanceStore


class MaintenanceTests(unittest.TestCase):
    def test_persistence_due_and_receipt(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "service.sqlite"
            db = MaintenanceStore(path)
            db.vehicle("fk8", "Owner's 2017 FK8")
            db.vehicle("bench", "Second vehicle")
            db.interval("fk8", "engine_oil", miles=5000, days=365)
            sid = db.service("fk8", "engine_oil", time.time() - 1000, 20000, 4000, "Changed oil", "Filter")
            db.receipt(sid, "../receipt.png", "image/png", b"image")
            self.assertEqual(db.reminders("fk8", 25000)[0]["status"], "DUE")
            self.assertEqual(db.history("bench"), [])
            self.assertEqual(db.integrity(), "ok")
            db.close()
            db = MaintenanceStore(path)
            self.assertEqual(db.history("fk8")[0]["part"], "Filter")
            self.assertEqual(db.db.execute("SELECT name FROM receipts").fetchone()[0], "receipt.png")
            db.close()

    def test_invalid_records(self):
        with tempfile.TemporaryDirectory() as temp:
            db = MaintenanceStore(Path(temp) / "service.sqlite")
            db.vehicle("fk8", "FK8")
            with self.assertRaises(ValueError):
                db.interval("fk8", "engine_oil", miles=-1)
            with self.assertRaises(ValueError):
                db.service("fk8", "unknown", time.time())
            with self.assertRaises(ValueError):
                db.receipt(1, "x.exe", "application/x-msdownload", b"evil")
            db.close()
