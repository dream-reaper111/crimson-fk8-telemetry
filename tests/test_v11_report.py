import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from gps_store import GPSStore
from maintenance_store import MaintenanceStore
from receiver_store import ReceiverStore
from scripts.v11_report import write_report
from server import Telemetry
from session_store import SessionStore


class V11ReportTests(unittest.TestCase):
    def test_multi_source_pdf_contains_actual_records(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            sessions=SessionStore(root/"sessions.sqlite")
            sid=sessions.start()
            vehicle=Telemetry("mock");vehicle.state="CONNECTED";vehicle.supported={"rpm","coolant"}
            for t in range(30):
                vehicle.values={"rpm":(3000+t,float(t)),"coolant":(190+t%3,float(t))}
                sessions.append(sid,vehicle.snapshot(float(t)+.1),captured_at=float(t)+.1)
            gps=GPSStore(root/"gps.sqlite")
            route_id=gps.start("fk8-2017-2019")
            for t in range(3):
                gps.append(route_id,{"lat":39,"lon":-105+t*.001,"timestamp":float(t),
                                     "altitude_m":1500+t,"accuracy_m":3,"source":"SYNTHETIC_TEST"})
            maintenance=MaintenanceStore(root/"maintenance.sqlite")
            maintenance.vehicle("fk8-2017-2019","Red FK8")
            maintenance.service("fk8-2017-2019","engine_oil",100,odometer_mi=40000,cost_cents=6500)
            receiver=ReceiverStore(root/"receiver.sqlite")
            receiver.capture({"status":"TEST_FEED","source":"TEST","profile":"cobra480i",
                              "timestamp":100,"reports":[{"band":"K","strength":.5,"direction":"UNKNOWN"}]})
            path=root/"report.pdf"
            write_report(sessions,sid,path,gps_store=gps,route_id=route_id,
                         maintenance_store=maintenance,receiver_store=receiver,
                         readiness={"checks":{"gps":{"status":"NOT CONNECTED"}}})
            self.assertEqual(path.read_bytes()[:4],b"%PDF")
            self.assertGreater(path.stat().st_size,20_000)
            if shutil.which("pdftotext") and shutil.which("pdfinfo"):
                text=subprocess.check_output(["pdftotext",str(path),"-"],text=True)
                info=subprocess.check_output(["pdfinfo",str(path)],text=True)
                self.assertIn("Vehicle and session dossier",text)
                self.assertIn("engine_oil",text)
                self.assertIn("NOT CONNECTED",text)
                self.assertIn("Pages:           6",info)
            receiver.close();maintenance.close();gps.close();sessions.close()
