# V11 installation and bench launch

From the repository root, a browser can open `FK8_R_Telemetry.html` directly. It starts in **SIMULATED** mode. The owner photograph and WebGL twin are embedded in that one file. WebGL falls back to the earlier 2D schematic.

```bash
bash launch.sh
# browser: http://127.0.0.1:8765/
python3 -m unittest discover -s tests -q
node tests/test_ui.cjs
python3 tests/browser_v10.py
python3 tests/browser_wireless_v10.py
python3 tests/browser_v11.py
```

For recorded OBD data, connect a compatible serial ELM327 adapter while parked. The bridge uses negotiated Mode 01 queries and is not passive CAN.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-obd.txt -r requirements-wireless.txt -r requirements-report.txt
bash launch.sh --obd-port /dev/serial/by-id/YOUR_ADAPTER
python3 datalog.py --database sessions/fk8.sqlite --rate 1
```

The optional authenticated dashboard uses the same owner-issued access tokens as the WSS telemetry server. Leave both on loopback unless a private address, firewall and trusted certificate are explicitly configured.

```bash
python3 wireless.py --database configuration/wireless.sqlite enroll owner-tablet --hours 24
python3 scripts/provision_tls.py configuration/tls 192.168.50.10
python3 secure_dashboard.py --database configuration/wireless.sqlite --bind 192.168.50.10 --port 8443 --cert configuration/tls/dashboard.crt --key configuration/tls/dashboard.key
python3 wireless.py --database configuration/wireless.sqlite serve --bind 192.168.50.10 --port 8766 --cert configuration/tls/dashboard.crt --key configuration/tls/dashboard.key
```

The certificate is self-signed. Install and trust it explicitly on the owner's tablet before opening `https://192.168.50.10:8443/`. The browser will request Basic authentication; any username and the enrolled token as password work. Enter `wss://192.168.50.10:8766` and the same token on the dashboard Links page. If the private network has no suitable certificate trust path, keep the services on loopback and use an SSH tunnel. Token revocation is `python3 wireless.py --database configuration/wireless.sqlite revoke owner-tablet`.

Offline data tools:

```bash
python3 can_dbc.py definitions/authorized.dbc bench.candump --output /tmp/can-events.json
python3 scripts/gps_record.py sessions/gps.sqlite --nmea-file /tmp/route.nmea
python3 scripts/gps_record.py sessions/gps.sqlite --gpsd --seconds 60
python3 scripts/import_service_journal.py sessions/maintenance.sqlite fk8-2017-2019 /tmp/FK8_service.json --vehicle-description "Owner red 2017 FK8"
python3 scripts/receiver_record.py /tmp/authorized-receiver.json sessions/receiver.sqlite --seconds 60
python3 scripts/hardware_readiness.py --output /tmp/fk8-readiness.json
python3 scripts/v11_report.py sessions/fk8.sqlite SESSION_ID /tmp/fk8-dossier.pdf --vehicle fk8-2017-2019 --gps-db sessions/gps.sqlite --route-id ROUTE_ID --maintenance-db sessions/maintenance.sqlite --receiver-db sessions/receiver.sqlite --readiness /tmp/fk8-readiness.json
```

The journal command creates the vehicle row if needed and leaves the source JSON untouched. The DBC command is **bench decoding only**; a DBC file alone never authorizes live FK8 signal interpretation.

To review a route in the browser, open **GPS Track**, choose a local `.gpx` or `.geojson` file under **Local route**, and use the slider or Play button. A second file can be selected under **Compare**. The page labels imported coordinates and keeps them in browser memory; it does not upload them or treat them as live GPS.

On Raspberry Pi OS 64-bit, the existing systemd installer can be used after target verification:

```bash
bash scripts/install_raspberry_pi.sh --obd-port /dev/serial/by-id/YOUR_ADAPTER --record --kiosk
python3 scripts/hardware_readiness.py --obd-device /dev/serial/by-id/YOUR_ADAPTER --recording-database sessions/fk8.sqlite
bash scripts/uninstall_raspberry_pi.sh
```

`--kiosk` requires a Raspberry Pi OS desktop with Chromium already installed. It enables a user service for the next graphical session and is removed by the uninstaller. Power-controller GPIO, ignition detection, watchdog configuration and private AP creation remain disabled. An automotive protected power design and bench results are prerequisites.
