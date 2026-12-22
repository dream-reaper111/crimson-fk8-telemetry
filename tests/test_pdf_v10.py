import tempfile
import unittest
from pathlib import Path

from session_store import SessionStore
from scripts.session_report import write_report


class PDFTests(unittest.TestCase):
    def test_report_has_pdf_pages(self):
        with tempfile.TemporaryDirectory() as temp:
            store = SessionStore(Path(temp) / "session.sqlite")
            sid = store.start()
            store.append(sid, {"schema": 1, "source": "OBD", "status": "CONNECTED",
                "timestamp": 100, "fields": {"rpm": 3200, "coolant": 190},
                "quality": {"rpm": "MEASURED", "coolant": "MEASURED"},
                "ages": {"rpm": 0, "coolant": 0}}, captured_at=100)
            target = Path(temp) / "report.pdf"
            write_report(store, sid, target)
            self.assertTrue(target.read_bytes().startswith(b"%PDF-"))
            self.assertGreater(target.stat().st_size, 1000)
            store.close()
