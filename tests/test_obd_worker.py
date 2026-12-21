import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from server import Telemetry

class StopAfterOneRequest:
    def __init__(self):
        self.set = False
    def is_set(self):
        return self.set
    def wait(self, timeout):
        self.set = True
        return True

class WorkerTests(unittest.TestCase):
    def test_only_supported_mode01_and_no_force(self):
        t = Telemetry('/dev/mock')
        t.stop = StopAfterOneRequest()
        rpm = SimpleNamespace(command=b'010C')
        speed = SimpleNamespace(command=b'090D')   # wrong service, must reject
        load = SimpleNamespace(command=b'0104')    # unsupported, must reject
        requested = []
        class Connection:
            def is_connected(self): return True
            def supports(self, cmd): return cmd is not load
            def query(self, cmd, force=False):
                requested.append((cmd.command, force))
                return SimpleNamespace(is_null=lambda:False,
                    value=SimpleNamespace(to=lambda unit:SimpleNamespace(magnitude=1234)))
            def close(self): pass
        fake = SimpleNamespace(OBD=lambda **kwargs: Connection(),
            commands=SimpleNamespace(RPM=rpm, SPEED=speed, ENGINE_LOAD=load))
        with patch.dict(sys.modules, {"obd": fake}):
            t.run()
        self.assertEqual(requested, [(b'010C', False)])
        self.assertEqual(t.supported, {"rpm"})
        self.assertEqual(t.snapshot()["fields"]["rpm"], 1234)

if __name__ == '__main__': unittest.main()
