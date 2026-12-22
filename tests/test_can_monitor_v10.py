import tempfile
import unittest
from pathlib import Path

from can_monitor import Activity, decode, format_candump, parse_candump, parse_dbc, replay


DBC = '''VERSION "bench"
BO_ 291 Bench: 3 Vector__XXX
 SG_ Value : 0|12@1+ (0.5,0) [0|2047.5] "kPa" Vector__XXX
 SG_ Signed : 23|8@0- (1,0) [-128|127] "C" Vector__XXX
'''


class CanMonitorTests(unittest.TestCase):
    def test_dbc_and_replay_are_bench_only(self):
        dbc = parse_dbc(DBC)
        self.assertEqual(decode(dbc[291], bytes([0xD2, 0x04, 0xFE]))["Value"]["value"], 617)
        self.assertEqual(decode(dbc[291], bytes([0xD2, 0x04, 0xFE]))["Signed"]["value"], -2)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "bench.log"
            path.write_text("(100.000) vcan0 123#D204FE\n(100.100) vcan0 123#D204FE\n")
            result = replay(path, dbc)
            self.assertEqual(result["total_frames"], 2)
            self.assertEqual(result["decoded"]["123"]["source"], "BENCH_DECODE")
            self.assertAlmostEqual(result["frames_per_second"], 0.4)

    def test_live_requires_verified_definition(self):
        dbc = parse_dbc(DBC)
        activity = Activity(dbc)
        activity.accept(100, 291, bytes([1, 0, 0]), "LIVE")
        self.assertEqual(activity.report(100)["decoded"], {})
        authorized = Activity(dbc, verified_ids={291})
        authorized.accept(100, 291, bytes([1, 0, 0]), "LIVE")
        self.assertEqual(authorized.report(100)["decoded"]["123"]["source"], "VERIFIED_CAN")
        measured = Activity(bitrate=500000)
        measured.accept(100, 291, bytes([1, 0, 0]))
        self.assertGreater(measured.report(100)["estimated_bus_load_percent"], 0)
        self.assertIsNone(activity.report(100)["estimated_bus_load_percent"])

    def test_invalid_frames_and_dbc(self):
        self.assertEqual(parse_candump(format_candump(1, "can0", 0x123, b"\x01"))[2:], (0x123, b"\x01"))
        for line in ("can0 123#01", "(1) can0 123#0", "(1) can0 123#010203040506070809"):
            with self.assertRaises(ValueError):
                parse_candump(line)
        with self.assertRaises(ValueError):
            parse_dbc("BO_ 1 X: 1 Node\n SG_ X m0 : 0|8@1+ (1,0) [0|255] \"\" Node")
        with self.assertRaises(ValueError):
            parse_dbc("BO_ 1 X: 1 Node\n SG_ X : 0|16@1+ (1,0) [0|255] \"\" Node")
