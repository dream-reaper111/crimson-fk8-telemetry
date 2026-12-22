#!/usr/bin/env python3
"""Opt-in authenticated dashboard HTTPS server; serves one static HTML file."""
import argparse
import base64
import binascii
import ssl
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from wireless import AccessStore

ROOT = Path(__file__).resolve().parent


def handler_factory(access, dashboard=ROOT / "FK8_R_Telemetry.html"):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            token = None
            header = self.headers.get("Authorization", "")
            if header.startswith("Basic ") and len(header) <= 512:
                try:
                    decoded = base64.b64decode(header[6:], validate=True).decode("utf-8")
                    token = decoded.split(":", 1)[1]
                except (ValueError, IndexError, UnicodeDecodeError, binascii.Error):
                    pass
            client = access.authorize(token)
            if client is None:
                access.failed()
                self.send_response(401)
                self.send_header("WWW-Authenticate", 'Basic realm="Crimson FK8 owner dashboard"')
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                return
            if urlsplit(self.path).path != "/":
                self.send_error(404)
                return
            body = dashboard.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Frame-Options", "DENY")
            self.end_headers()
            self.wfile.write(body)

    return Handler


def create_server(access, host="127.0.0.1", port=8443, cert=None, key=None, dashboard=ROOT / "FK8_R_Telemetry.html"):
    if host not in {"127.0.0.1", "::1", "localhost"} and not (cert and key):
        raise ValueError("Non-loopback dashboard access requires TLS")
    server = HTTPServer((host, port), handler_factory(access, dashboard))
    if cert and key:
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.minimum_version = ssl.TLSVersion.TLSv1_2
        context.load_cert_chain(cert, key)
        server.socket = context.wrap_socket(server.socket, server_side=True)
    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=Path("configuration/wireless.sqlite"))
    parser.add_argument("--bind", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8443)
    parser.add_argument("--cert", type=Path)
    parser.add_argument("--key", type=Path)
    args = parser.parse_args()
    access = AccessStore(args.database)
    server = create_server(access, args.bind, args.port, args.cert, args.key)
    try:
        server.serve_forever()
    finally:
        server.server_close()
        access.close()


if __name__ == "__main__":
    main()
