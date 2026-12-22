import json
import tempfile
import unittest
from pathlib import Path

from can_dbc import decode, load_dbc, parse_log_line, replay
from gps_store import GPSStore
from intelligence_store import IntelligenceStore, observations
from maintenance_store import MaintenanceStore
from session_store import SessionStore
from server import Telemetry
from gps_track import parse_nmea
from receiver_store import ReceiverStore
from scripts.hardware_readiness import run as readiness
from types import SimpleNamespace


class V11CoreTests(unittest.TestCase):
    def test_receiver_history_and_missing_hardware(self):
        with tempfile.TemporaryDirectory() as temp:
            store = ReceiverStore(Path(temp)/"receiver.sqlite")
            event = {"status":"TEST_FEED","source":"TEST","profile":"cobra480i",
                     "timestamp":100.0,"reports":[{"band":"KA","strength":.7,"direction":"UNKNOWN"}]}
            self.assertEqual(store.capture(event),1)
            self.assertEqual(store.capture(event),0)
            self.assertEqual(store.capture({"status":"STALE","reports":[]}),0)
            self.assertEqual(store.events()[0]["source"],"TEST")
            store.close()
            result = readiness(SimpleNamespace(storage_path=Path(temp),minimum_free_gb=0,
                         obd_device=None,can_interface=None,gps_device=None,
                         access_database=None,recording_database=None))
            for key in ("obd","can","gps"):
                self.assertEqual(result["checks"][key]["status"],"NOT CONNECTED")
            self.assertEqual(result["checks"]["shutdown_recovery"]["status"],"NOT TESTED")

    def test_multiplex_motorola_extended_and_fd(self):
        dbc = '''BO_ 291 Bench: 3 Vector__XXX
 SG_ Mode M : 0|4@1+ (1,0) [0|15] "" Vector__XXX
 SG_ A m1 : 8|8@1+ (0.5,1) [0|128] "psi" Vector__XXX
 SG_ B m2 : 8|8@1+ (1,0) [0|255] "" Vector__XXX
 SG_ Signed : 23|8@0- (1,0) [-128|127] "C" Vector__XXX
BO_ 2147483947 ExtendedFD: 12 Vector__XXX
 SG_ Long : 0|16@1+ (1,0) [0|65535] "" Vector__XXX'''
        defs = load_dbc(dbc)
        first = decode(defs[(291, False)], bytes([1, 55, 254]))
        self.assertEqual(first["A"]["value"], 28.5)
        self.assertEqual(first["Signed"]["value"], -2)
        self.assertNotIn("B", first)
        self.assertIn("B", decode(defs[(291, False)], bytes([2, 55, 254])))
        self.assertEqual(parse_log_line("(100.2) vcan0 0000012B##1" + "00"*12)[4:], (True, True))
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/"frames.log"
            path.write_text("(100.0) vcan0 123#0137FE\n(100.2) vcan0 0000012B##1" + "00"*12 + "\n")
            result = replay(path, defs)
            self.assertEqual(result["frames"], 2)
            self.assertEqual(len(result["decoded_events"]), 2)
            self.assertEqual(result["decoded_events"][1]["source"], "BENCH_DECODE")
            self.assertTrue(result["decoded_events"][1]["definition_sha256"])
        with self.assertRaises(ValueError):
            load_dbc('BO_ 291 X: 1 N\n SG_ A m1 : 0|8@1+ (1,0) [0|255] "" N')

    def test_gps_persistence_and_atomic_import(self):
        observed = parse_nmea("$GPRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W*6A")
        self.assertEqual(observed["timestamp"], 764426119.0)
        with tempfile.TemporaryDirectory() as temp:
            store = GPSStore(Path(temp)/"gps.sqlite")
            identifier = store.start("fk8", closed_course=True)
            for i in range(3):
                store.append(identifier, {"lat": 39.0, "lon": -105+i*.001, "timestamp": 100+i,
                                          "altitude_m": 1500+i, "accuracy_m": 3, "source": "SYNTHETIC_TEST"})
            self.assertEqual(store.route(identifier).summary()["points"], 3)
            self.assertEqual(len(store.list_routes("fk8")), 1)
            geojson = json.dumps(store.route(identifier).geojson())
            imported = store.import_geojson("fk8", geojson)
            self.assertEqual(store.route(imported).summary()["points"], 3)
            self.assertEqual(store.route(imported).points[0]["timestamp"],100)
            before = len(store.list_routes("fk8"))
            bad = json.loads(geojson)
            bad["features"][0]["geometry"]["coordinates"][1] = [999, 0]
            with self.assertRaises(ValueError): store.import_geojson("fk8", json.dumps(bad))
            self.assertEqual(len(store.list_routes("fk8")), before)
            self.assertEqual(store.integrity(), "ok")
            store.close()
            reopened = GPSStore(Path(temp)/"gps.sqlite")
            self.assertEqual(reopened.route(identifier).summary()["points"], 3)
            reopened.close()

    def test_intelligence_excludes_derived_simulated_and_duplicates(self):
        def row(t, v, quality="MEASURED", age=0, source="OBD"):
            return {"vehicle":{"source":source,"timestamp":t,"fields":{"coolant":v},
                               "quality":{"coolant":quality},"ages":{"coolant":age}}}
        rows = [row(t, 190+t%3) for t in range(30)]
        rows += [row(100, 999, "DERIVED"),row(101, 999, "SIMULATED"),row(102, 999, source="SIM")]
        rows += [row(200.1, 190, age=.1),row(200.2, 190, age=.2)]
        self.assertEqual(len(observations(rows, "coolant")), 31)
        with tempfile.TemporaryDirectory() as temp:
            sessions = SessionStore(Path(temp)/"sessions.sqlite")
            sid = sessions.start()
            for i in range(30):
                vehicle = Telemetry("mock");vehicle.state="CONNECTED";vehicle.supported={"coolant"};vehicle.values={"coolant":(190+i%3,float(i))}
                sessions.append(sid, vehicle.snapshot(float(i)+.1), captured_at=float(i)+.1)
            models = IntelligenceStore(Path(temp)/"models.sqlite")
            learned = models.train("fk8", sessions, [sid], channels=("coolant",))
            self.assertEqual(learned["coolant"]["count"],30)
            self.assertEqual(models.models("fk8")["coolant"]["model_version"], "v11-statistical-1")
            warning = models.compare("fk8", [row(100+t, 220) for t in range(10)])
            self.assertEqual(warning[0]["signal"], "coolant")
            self.assertIn("not a mechanical diagnosis", warning[0]["recommendation"])
            self.assertEqual(models.models("other"), {})
            models.close();sessions.close()

    def test_browser_service_migration_deduplicates(self):
        with tempfile.TemporaryDirectory() as temp:
            store = MaintenanceStore(Path(temp)/"maintenance.sqlite")
            store.vehicle("fk8", "Red 2017 FK8")
            export = json.dumps({"schema":"fk8-service-v1","entries":[
                {"date":"2025-02-01","mi":42000,"note":"Oil and filter","due":47000},
                {"date":"2025-06-01","mi":46000,"note":"Tires","due":None}]})
            self.assertEqual(store.import_browser_journal("fk8", export)["inserted"],2)
            self.assertEqual(store.import_browser_journal("fk8", export)["duplicates"],2)
            self.assertEqual(len(store.history("fk8")),2)
            self.assertEqual(store.integrity(),"ok")
            store.close()
