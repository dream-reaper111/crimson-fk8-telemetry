import base64
import http.client
import ssl
import tempfile
import threading
import unittest
from pathlib import Path

from power_controller import ShutdownController
from scripts.provision_tls import provision
from secure_dashboard import create_server
from wireless import AccessStore


class V11HostTests(unittest.TestCase):
    def test_shutdown_requires_validated_protected_hardware(self):
        flushed = []
        disabled = ShutdownController(flush=lambda: flushed.append(1), delay_seconds=5)
        self.assertEqual(disabled.update("OFF", now=0)["state"], "DISABLED")
        self.assertFalse(disabled.update("OFF", now=100)["physical_shutdown_authorized"])
        enabled = ShutdownController(protected_hardware=True, flush=lambda: flushed.append(1), delay_seconds=5)
        self.assertEqual(enabled.update("ON", now=0)["state"], "RUNNING")
        self.assertEqual(enabled.update("OFF", now=1)["state"], "SHUTDOWN_PENDING")
        self.assertFalse(enabled.update("UNKNOWN", now=2)["physical_shutdown_authorized"])
        enabled.update("OFF", now=3)
        self.assertTrue(enabled.update("OFF", now=8)["physical_shutdown_authorized"])
        self.assertEqual(len(flushed), 1)
        self.assertTrue(enabled.update("ON", now=9, storage_free_bytes=0)["storage_guard"])

    def test_https_authentication_and_revocation(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            cert, key = provision(base / "tls", "127.0.0.1", 1)
            access = AccessStore(base / "access.sqlite")
            token = access.enroll("tablet", hours=1)
            dashboard = base / "dashboard.html"
            dashboard.write_text("<h1>Crimson private</h1>")
            with self.assertRaises(ValueError):
                create_server(access, "0.0.0.0", 0, dashboard=dashboard)
            server = create_server(access, "127.0.0.1", 0, cert, key, dashboard)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            context = ssl._create_unverified_context()  # Test-only self-signed certificate.
            def request(password=None):
                connection = http.client.HTTPSConnection("127.0.0.1", server.server_port, context=context)
                headers = {}
                if password is not None:
                    auth = base64.b64encode(("owner:"+password).encode()).decode()
                    headers["Authorization"] = "Basic "+auth
                connection.request("GET", "/", headers=headers)
                response = connection.getresponse();status=response.status;body=response.read();connection.close()
                return status, body
            try:
                self.assertEqual(request()[0], 401)
                self.assertEqual(request("wrong")[0], 401)
                self.assertEqual(request(token), (200, b"<h1>Crimson private</h1>"))
                access.revoke("tablet")
                self.assertEqual(request(token)[0], 401)
            finally:
                server.shutdown();server.server_close();thread.join(timeout=2);access.close()
