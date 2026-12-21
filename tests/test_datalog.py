import json
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from http.server import ThreadingHTTPServer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from server import Telemetry, make_handler

class LoggerTests(unittest.TestCase):
    def test_background_logger_offline_and_no_overwrite(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Telemetry()))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with tempfile.TemporaryDirectory() as d:
                out = Path(d) / "test.jsonl"
                cmd = [sys.executable, str(ROOT / "datalog.py"), "--output", str(out),
                       "--port", str(server.server_port), "--rate", "2", "--seconds", "1"]
                subprocess.run(cmd, check=True, capture_output=True, timeout=10)
                rows = list(map(json.loads, out.read_text().splitlines()))
                self.assertEqual(rows[0]["schema"], "fk8-bridge-log-v1")
                self.assertGreaterEqual(len(rows), 2)
                self.assertEqual(rows[1]["vehicle"]["status"], "NOT_CONFIGURED")
                self.assertEqual(rows[1]["receiver"]["status"], "NOT_CONFIGURED")
                before = out.read_bytes()
                self.assertEqual(subprocess.run(cmd, capture_output=True, timeout=10).returncode, 1)
                self.assertEqual(out.read_bytes(), before)
        finally:
            server.shutdown()
            server.server_close()
            thread.join()
