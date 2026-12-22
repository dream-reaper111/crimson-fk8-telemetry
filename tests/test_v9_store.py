import json
import tempfile
import unittest
from pathlib import Path

from session_store import SessionStore
from server import Telemetry
from telemetry_channels import UNITS


class StoreTests(unittest.TestCase):
    def test_registry_provenance_and_unavailable(self):
        snapshot = Telemetry().snapshot(100)
        self.assertGreaterEqual(len(UNITS), 31)
        self.assertEqual(snapshot["channels"]["rpm"]["value"], None)
        self.assertEqual(snapshot["channels"]["rpm"]["quality"], "OFFLINE")
        self.assertEqual(snapshot["channels"]["tirePressureFL"]["quality"], "UNSUPPORTED")
        self.assertFalse(snapshot["channels"]["tirePressureFL"]["available"])

    def test_crash_recovery_and_independent_measurements(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "run.sqlite"
            store = SessionStore(path)
            sid = store.start(target_hz=2)
            t = Telemetry("mock")
            t.state = "CONNECTED"
            t.supported = {"rpm"}
            t.values = {"rpm": (3000, 100.0)}
            store.append(sid, t.snapshot(100.1), captured_at=100.1)
            store.append(sid, t.snapshot(100.2), captured_at=100.2)
            store.close()  # interrupted session is retained
            store = SessionStore(path)
            self.assertEqual(store.sessions()[0]["samples"], 2)
            self.assertIsNone(store.sessions()[0]["ended_at"])
            self.assertEqual(store.stats(sid)["channels"]["rpm"]["measurements"], 1)
            self.assertEqual(store.integrity(), "ok")
            store.finish(sid)
            self.assertIsNotNone(store.sessions()[0]["ended_at"])
            store.close()

    def test_reject_non_obd(self):
        with tempfile.TemporaryDirectory() as temp:
            store = SessionStore(Path(temp) / "run.sqlite")
            sid = store.start()
            with self.assertRaises(ValueError):
                store.append(sid, {"schema": 1, "source": "SIM"})
            self.assertEqual(store.sessions()[0]["samples"], 0)
            store.close()
