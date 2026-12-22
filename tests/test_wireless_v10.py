import asyncio
import tempfile
import unittest
from pathlib import Path

from wireless import AccessStore, BridgeClient, serve
from wireless import stream
from server import Telemetry, make_handler
from http.server import ThreadingHTTPServer
import threading


class WirelessTests(unittest.TestCase):
    def test_bridge_client_reads_existing_loopback_bridge(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Telemetry()))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            result = BridgeClient(server.server_port).snapshot()
            self.assertEqual(result["source"], "OBD")
            self.assertEqual(result["status"], "NOT_CONFIGURED")
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

    def test_enrollment_expiration_and_revocation(self):
        with tempfile.TemporaryDirectory() as temp:
            access = AccessStore(Path(temp) / "access.sqlite")
            token = access.enroll("tablet", 1)
            self.assertEqual(access.authorize(token), "tablet")
            self.assertIsNone(access.authorize("incorrect"))
            access.revoke("tablet")
            self.assertIsNone(access.authorize(token))
            self.assertEqual((Path(temp) / "access.sqlite").stat().st_mode & 0o777, 0o600)
            access.close()
    def test_non_loopback_needs_tls(self):
        with tempfile.TemporaryDirectory() as temp:
            access = AccessStore(Path(temp) / "access.sqlite")
            with self.assertRaises(ValueError):
                asyncio.run(serve(access, Telemetry(), "0.0.0.0", 0))
            access.close()


class WirelessIntegration(unittest.IsolatedAsyncioTestCase):
    async def test_authenticated_stream_and_revoke(self):
        from websockets.asyncio.client import connect
        from websockets.asyncio.server import serve as ws_serve
        from websockets.exceptions import ConnectionClosed
        with tempfile.TemporaryDirectory() as temp:
            access = AccessStore(Path(temp) / "access.sqlite")
            token = access.enroll("tablet", 1)
            async with ws_serve(lambda ws: stream(ws, access, Telemetry(), rate=20), "127.0.0.1", 0) as server:
                port = server.sockets[0].getsockname()[1]
                async with connect(f"ws://127.0.0.1:{port}") as ws:
                    await ws.send('{"token":"bad"}')
                    with self.assertRaises(ConnectionClosed):
                        await ws.recv()
                async with connect(f"ws://127.0.0.1:{port}") as ws:
                    await ws.send('{"token":"' + token + '"}')
                    data = await ws.recv()
                    self.assertIn('"source": "OBD"', data)
                    access.revoke("tablet")
                    with self.assertRaises(ConnectionClosed):
                        await ws.recv()
            access.close()
