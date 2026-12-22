import json
import sys
import threading
import time
import unittest
from pathlib import Path
from http.server import ThreadingHTTPServer
from urllib.request import urlopen, Request
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from server import Telemetry, PIDS, make_handler, numeric


class BridgeTests(unittest.TestCase):
    def test_no_config_no_data(self):
        s = Telemetry().snapshot()
        self.assertEqual(s["status"], "NOT_CONFIGURED")
        self.assertTrue(all(v is None for v in s["fields"].values()))

    def test_derived_boost_and_stale(self):
        t = Telemetry("mock")
        t.state = "CONNECTED"
        t.supported = {"map", "baro", "rpm"}
        t.values = {"map": (200, 100), "baro": (100, 100), "rpm": (5000, 100)}
        s = t.snapshot(101)
        self.assertAlmostEqual(s["fields"]["boost"], 14.50377377)
        self.assertEqual(s["quality"]["boost"], "DERIVED")
        self.assertEqual(s["ages"]["boost"], 1)
        self.assertEqual(s["ages"]["rpm"], 1)
        self.assertEqual(s["quality"]["oil"], "UNSUPPORTED")
        s = t.snapshot(106)
        self.assertIsNone(s["fields"]["boost"])
        self.assertIsNone(s["fields"]["rpm"])
        self.assertEqual(s["quality"]["rpm"], "STALE")
        self.assertNotIn("rpm", s["ages"])
        self.assertNotIn("boost", s["ages"])

    def test_offline_clears_samples(self):
        t = Telemetry("mock")
        t.state = "CONNECTED"
        t.supported = {"rpm"}
        t.values = {"rpm": (3400, time.time())}
        self.assertEqual(t.snapshot()["fields"]["rpm"], 3400)
        t._set("OFFLINE", True)
        self.assertIsNone(t.snapshot()["fields"]["rpm"])

    def test_numeric(self):
        for v in (float("nan"), float("inf"), "bad", None):
            self.assertIsNone(numeric(v))
        self.assertEqual(numeric("4"), 4)

    def test_http(self):
        t = Telemetry()
        server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(t))
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            with urlopen(base + "/") as r:
                self.assertTrue(b"CRIMSON FK8" in r.read(), "Personalized HTML was not served")
            with urlopen(base + "/api/telemetry") as r:
                self.assertEqual(json.load(r)["status"], "NOT_CONFIGURED")
            with urlopen(base + "/api/version") as r:
                self.assertEqual(json.load(r)["channels_registered"], 58)
            with self.assertRaises(HTTPError) as e:
                urlopen(Request(base + "/api/telemetry", data=b"{}"))
            self.assertEqual(e.exception.code, 405)
            with self.assertRaises(HTTPError) as e:
                urlopen(base + "/server.py")
            self.assertEqual(e.exception.code, 404)
        finally:
            server.shutdown()
            server.server_close()
            worker.join()


if __name__ == "__main__":
    unittest.main()
