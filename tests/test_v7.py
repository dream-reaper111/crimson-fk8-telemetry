import json,sys,tempfile,unittest,threading
from pathlib import Path
from http.server import ThreadingHTTPServer
from urllib.request import urlopen
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from hondata import HondataFeed,normalize
from read_dtc import read_codes
from server import Telemetry,make_handler

class V7Tests(unittest.TestCase):
    def test_hondata_normalization(self):
        x={"schema":1,"profile":"hondata","source":"TEST","timestamp":100,"fields":{"afr":14.7,"lambda":1,"knock":0}}
        self.assertEqual(normalize(x,101)["status"],"TEST_FEED")
        with self.assertRaises(TimeoutError): normalize(x,104)
        with self.assertRaises(ValueError): normalize({**x,"fields":{"afr":float("nan")}},101)
        with self.assertRaises(ValueError): normalize({**x,"source":"SIM"},101)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"feed.json"
            self.assertEqual(HondataFeed(p).snapshot(101)["status"],"NO_FEED")
            p.write_text(json.dumps(x))
            self.assertEqual(HondataFeed(p).snapshot(101)["fields"]["lambda"],1)
            self.assertEqual(HondataFeed(p).snapshot(105)["status"],"STALE")
    def test_hondata_endpoint(self):
        s=ThreadingHTTPServer(("127.0.0.1",0),make_handler(Telemetry()))
        t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
        try:
            with urlopen(f"http://127.0.0.1:{s.server_port}/api/hondata") as r:
                self.assertEqual(json.load(r)["status"],"NOT_CONFIGURED")
        finally: s.shutdown();s.server_close();t.join()
    def test_dtc_only_when_parked(self):
        class Connection:
            def __init__(self,speed): self.speed=speed;self.calls=[]
            def supports(self,cmd): return True
            def query(self,cmd,force):
                self.calls.append((cmd.command,force))
                return SimpleNamespace(is_null=lambda:False,value=SimpleNamespace(to=lambda _:SimpleNamespace(magnitude=self.speed)) if cmd.command==b"010D" else [("P0300","test description")])
        commands=SimpleNamespace(SPEED=SimpleNamespace(command=b"010D"),GET_DTC=SimpleNamespace(command=b"03"))
        c=Connection(0)
        self.assertEqual(read_codes(c,commands)[0]["code"],"P0300")
        self.assertEqual(c.calls,[(b"010D",False),(b"03",False)])
        c=Connection(10)
        with self.assertRaises(RuntimeError): read_codes(c,commands)
        self.assertEqual(c.calls,[(b"010D",False)])
        commands.GET_DTC.command=b"04"
        c=Connection(0)
        with self.assertRaises(RuntimeError): read_codes(c,commands)
        self.assertEqual(c.calls,[])
