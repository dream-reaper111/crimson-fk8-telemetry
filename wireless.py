#!/usr/bin/env python3
"""Opt-in authenticated read-only WebSocket telemetry transport."""
import argparse
import asyncio
import hashlib
import json
import os
import secrets
import sqlite3
import ssl
import time
import threading
from pathlib import Path

from datalog import snapshot as bridge_snapshot


class BridgeClient:
    """Fixed loopback source for the separately running read-only bridge."""
    def __init__(self, port=8765):
        if not 1 <= port <= 65535:
            raise ValueError("Invalid bridge port")
        self.port = port

    def snapshot(self):
        return bridge_snapshot(self.port, "telemetry", "vehicle")


class AccessStore:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path, timeout=5, check_same_thread=False)
        self.lock = threading.RLock()
        os.chmod(self.path, 0o600)
        self.db.execute("CREATE TABLE IF NOT EXISTS clients (id TEXT PRIMARY KEY, token_hash TEXT NOT NULL, "
                        "expires_at REAL NOT NULL, revoked INTEGER NOT NULL DEFAULT 0, created_at REAL NOT NULL)")
        self.db.execute("CREATE TABLE IF NOT EXISTS events (at REAL NOT NULL, kind TEXT NOT NULL, client_id TEXT)")
        self.db.commit()

    def close(self):
        with self.lock:
            self.db.close()

    def enroll(self, client_id, hours=24):
        if not client_id or len(client_id) > 64 or not 0 < hours <= 720:
            raise ValueError("Invalid client or expiration")
        token = secrets.token_urlsafe(32)
        with self.lock, self.db:
            self.db.execute("INSERT INTO clients(id,token_hash,expires_at,created_at) VALUES(?,?,?,?)",
                            (client_id, hashlib.sha256(token.encode()).hexdigest(), time.time() + hours * 3600, time.time()))
            self.db.execute("INSERT INTO events(at,kind,client_id) VALUES(?,?,?)", (time.time(), "ENROLLED", client_id))
        return token

    def authorize(self, token):
        if not isinstance(token, str) or len(token) > 128:
            return None
        digest = hashlib.sha256(token.encode()).hexdigest()
        with self.lock:
            for client_id, expected, expires, revoked in self.db.execute(
                    "SELECT id,token_hash,expires_at,revoked FROM clients"):
                if secrets.compare_digest(digest, expected) and not revoked and expires > time.time():
                    return client_id
        return None

    def revoke(self, client_id):
        with self.lock, self.db:
            self.db.execute("UPDATE clients SET revoked=1 WHERE id=?", (client_id,))
            self.db.execute("INSERT INTO events(at,kind,client_id) VALUES(?,?,?)", (time.time(), "REVOKED", client_id))

    def failed(self):
        with self.lock, self.db:
            self.db.execute("INSERT INTO events(at,kind) VALUES(?,?)", (time.time(), "AUTH_FAILED"))


async def stream(websocket, access, telemetry, rate=1):
    try:
        raw = await asyncio.wait_for(websocket.recv(), timeout=3)
        request = json.loads(raw)
        client_id = access.authorize(request.get("token")) if isinstance(request, dict) else None
    except (asyncio.TimeoutError, ValueError, TypeError, ConnectionError):
        client_id = None
    if client_id is None:
        access.failed()
        await websocket.close(code=1008, reason="Authentication required")
        return
    try:
        while access.authorize(request["token"]) == client_id:
            await websocket.send(json.dumps(await asyncio.to_thread(telemetry.snapshot), allow_nan=False))
            await asyncio.sleep(1 / rate)
    finally:
        await websocket.close(code=1008, reason="Session expired or revoked")


async def serve(access, telemetry, host="127.0.0.1", port=8766, cert=None, key=None):
    from websockets.asyncio.server import serve as ws_serve
    if host not in {"127.0.0.1", "::1", "localhost"} and not (cert and key):
        raise ValueError("Non-loopback WebSocket requires a TLS certificate and key")
    context = None
    if cert and key:
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.minimum_version = ssl.TLSVersion.TLSv1_2
        context.load_cert_chain(cert, key)
    async with ws_serve(lambda socket: stream(socket, access, telemetry), host, port,
                        ssl=context, max_size=4096):
        await asyncio.Future()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=Path("configuration/wireless.sqlite"))
    command = parser.add_subparsers(dest="command", required=True)
    enroll = command.add_parser("enroll")
    enroll.add_argument("client_id")
    enroll.add_argument("--hours", type=int, default=24)
    revoke = command.add_parser("revoke")
    revoke.add_argument("client_id")
    run = command.add_parser("serve")
    run.add_argument("--bind", default="127.0.0.1")
    run.add_argument("--port", type=int, default=8766)
    run.add_argument("--bridge-port", type=int, default=8765)
    run.add_argument("--cert")
    run.add_argument("--key")
    args = parser.parse_args()
    access = AccessStore(args.database)
    try:
        if args.command == "enroll":
            print(access.enroll(args.client_id, args.hours))
        elif args.command == "revoke":
            access.revoke(args.client_id)
        else:
            asyncio.run(serve(access, BridgeClient(args.bridge_port), args.bind, args.port, args.cert, args.key))
    finally:
        access.close()


if __name__ == "__main__":
    main()
