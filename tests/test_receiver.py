import json
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from http.server import ThreadingHTTPServer
from urllib.request import urlopen, Request
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from receiver import Receiver, decode_snapshot, PROFILES
from server import Telemetry, make_handler

class ReceiverTests(unittest.TestCase):
    def frame(self, profile="cobra480i", source="EXTERNAL", timestamp=100):
        return {"schema":1,"profile":profile,"source":source,"timestamp":timestamp,
                "reports":[{"band":"KA","strength":0.7,"direction":"UNKNOWN","range_m":1100},{"band":"LASER","strength":None}]}

    def test_unconfigured_missing_and_stale(self):
        self.assertEqual(Receiver().snapshot(now=100)["status"],"NOT_CONFIGURED")
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"signal.json"
            recv=Receiver(p)
            self.assertEqual(recv.snapshot(now=100)["status"],"NO_FEED")
            p.write_text(json.dumps(self.frame(timestamp=96)))
            out=recv.snapshot(now=100)
            self.assertEqual(out["status"],"STALE")
            self.assertEqual(out["reports"],[])
            self.assertIsNone(out["timestamp"])

    def test_all_profiles_and_no_inferred_position(self):
        for profile in PROFILES:
            data=decode_snapshot(self.frame(profile=profile),100)
            self.assertEqual(data["profile"],profile)
            self.assertEqual(data["reports"][0],{"band":"KA","strength":.7,"direction":"UNKNOWN"})
            self.assertIsNone(data["reports"][1]["strength"])
            self.assertNotIn("range_m",data["reports"][0])

    def test_invalid_payload(self):
        for edit in [
            lambda f:f.update(profile="unsupported"),
            lambda f:f.update(source="DEMO"),
            lambda f:f["reports"][0].update(strength=1.5),
            lambda f:f["reports"][0].update(strength=True),
            lambda f:f["reports"][0].update(band="UNKNOWN"),
            lambda f:f["reports"][0].update(direction="120 degrees"),
            lambda f:f.update(timestamp=101),
        ]:
            f=self.frame();edit(f)
            with self.assertRaises((ValueError,TimeoutError)):decode_snapshot(f,100)

    def test_bad_or_oversized_file(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"signal.json";recv=Receiver(p)
            p.write_text("{bad")
            self.assertEqual(recv.snapshot(now=100)["status"],"INVALID_FEED")
            p.write_bytes(b" " * 65537)
            self.assertEqual(recv.snapshot(now=100)["status"],"INVALID_FEED")
            self.assertEqual(Receiver(Path(d)).snapshot(now=100)["status"],"INVALID_FEED")

    def test_external_vs_test_feed_and_empty_report(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"signal.json";recv=Receiver(p)
            p.write_text(json.dumps(self.frame(source="TEST")))
            self.assertEqual(recv.snapshot(now=100)["status"],"TEST_FEED")
            f=self.frame();f["reports"]=[];p.write_text(json.dumps(f))
            result=recv.snapshot(now=100)
            self.assertEqual(result["status"],"EXTERNAL_FEED")
            self.assertEqual(result["reports"],[])

    def test_http_read_only(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"signal.json";p.write_text(json.dumps(self.frame(timestamp=time.time(),source="TEST")))
            srv=ThreadingHTTPServer(("127.0.0.1",0),make_handler(Telemetry(),Receiver(p)))
            worker=threading.Thread(target=srv.serve_forever,daemon=True);worker.start()
            base=f"http://127.0.0.1:{srv.server_port}"
            try:
                with urlopen(base+"/api/receiver") as r:
                    res=json.load(r);self.assertEqual(res["status"],"TEST_FEED");self.assertEqual(res["profile"],"cobra480i")
                with self.assertRaises(HTTPError) as e:urlopen(Request(base+"/api/receiver",data=b"{}"))
                self.assertEqual(e.exception.code,405)
            finally:
                srv.shutdown();srv.server_close();worker.join()

if __name__=="__main__":unittest.main()
