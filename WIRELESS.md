# Optional authenticated telemetry stream

The HTTP dashboard remains loopback-only. V10's separate read-only WebSocket service also defaults to loopback. It relays normalized snapshots from the separately running bridge after a client proves a time-limited random token. Tokens are stored only as hashes, can be revoked, and failed authentication is logged locally. A non-loopback bind requires an owner-supplied TLS certificate and key; certificate creation and trusted-device enrollment remain owner tasks.

```bash
python3 -m pip install -r requirements-wireless.txt
python3 wireless.py enroll tablet --hours 24
python3 wireless.py serve
python3 wireless.py revoke tablet
```

The enrollment token prints once. Keep it private. A WebSocket client sends `{"token":"..."}` as its first message within three seconds. The existing browser dashboard does not yet consume this stream directly. For normal tablet use, retain the SSH tunnel documented in the README. Do not bind the HTTP bridge to a public interface.
