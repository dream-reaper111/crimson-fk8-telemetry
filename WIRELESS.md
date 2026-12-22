# Optional authenticated telemetry stream

The HTTP dashboard remains loopback-only. V10's separate read-only WebSocket service also defaults to loopback. It relays normalized snapshots from the separately running bridge after a client proves a time-limited random token. Tokens are stored only as hashes, can be revoked, and failed authentication is logged locally. A non-loopback bind requires an owner-supplied TLS certificate and key; certificate creation and trusted-device enrollment remain owner tasks.

```bash
python3 -m pip install -r requirements-wireless.txt
python3 wireless.py enroll tablet --hours 24
python3 wireless.py serve
python3 wireless.py revoke tablet
```

Start `bash launch.sh --obd-port /dev/serial/by-id/YOUR_ADAPTER` separately. The WebSocket service reads its loopback bridge at port 8765; `--bridge-port` changes that fixed local source. The enrollment token prints once. Keep it private. The dashboard's **Links** page accepts a WebSocket URL and token, sends the token as the first message, and clears its token field. It holds the token only in memory for reconnects and clears all live gauges when the stream is stale or disconnected.

For a removable tablet, forward both loopback ports over SSH:

```bash
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:18765:127.0.0.1:8765 -L 127.0.0.1:18766:127.0.0.1:8766 user@fk8-pi.local
```

Open `http://127.0.0.1:18765/`, then enter `ws://127.0.0.1:18766` in **Links** with the enrolled token. A direct non-loopback connection requires `wss://` and an owner-provided trusted TLS certificate. Do not bind the HTTP bridge to a public interface.
# V11 authenticated HTTPS

`secure_dashboard.py` serves only the standalone dashboard file. It requires an enrolled `wireless.py` token via HTTP Basic password, checks expiration and revocation on every request, and refuses a non-loopback bind without TLS. `scripts/provision_tls.py` can create a 30-day self-signed certificate for a chosen private address; the owner must trust that certificate on the tablet. Use WSS with the same certificate and an enrolled token for telemetry. The services remain loopback by default. No private access point or BLE pairing is configured automatically. See [V11_INSTALLATION.md](V11_INSTALLATION.md) for commands.
