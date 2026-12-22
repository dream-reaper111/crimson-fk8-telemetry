# Crimson FK8

This is my auxiliary telemetry display for a red 2017 Civic Type R FK8. I want to keep the Honda radio, audio, camera and controls working as built, while letting a small Linux computer collect diagnostics that I can review after a drive. The original photo of the car stays in the standalone dashboard and is also shown here.

![Owner's red FK8](docs/owner-fk8.webp)

![V11 conceptual WebGL twin at 1280×720 using simulated data](docs/screenshots/v11-twin-1280x720.png)

![V11 portrait tablet rendering](docs/screenshots/v11-twin-600x1024.png)

![V11 local GPS route playback from imported fixture](docs/screenshots/v11-route-1280x720.png)

V11 keeps the V9/V10 offline simulator and adds a conceptual WebGL twin, persistent GPS routes, per-vehicle measured baselines, advanced offline DBC decoding, receiver event history, a browser-journal migration path, and an optional authenticated HTTPS dashboard. The display still starts in **SIMULATED** mode. The actual owner photograph is intact. No live-car, Pi, tablet, radio harness, Cobra, or FlashPro hardware integration was verified for this branch.

## Run it on a Linux bench

```bash
bash launch.sh
```

Open `http://127.0.0.1:8765/`. Open `FK8_R_Telemetry.html` directly when you want the simulator without a server. Night Run, the owner photo, the 2D schematic, X-ray view, WebGL twin and the existing data lab work offline. The twin is hand-drawn conceptual geometry with rotation, zoom, exploded and transparent views, component layers and a 2D fallback. It is not an OEM scan or a reliable sensor-location drawing. The display has brightness, automatic day/night palette, low-power rendering and visual warning thresholds. Factory instruments and warnings remain authoritative.

For standard read-only OBD diagnostics, install `requirements-obd.txt`, connect a compatible USB serial adapter, and restart the bridge while parked:

```bash
bash launch.sh --obd-port /dev/serial/by-id/YOUR_ADAPTER
```

Only negotiated Mode 01 PIDs populate. The [telemetry reference](TELEMETRY.md) explains the 58-channel registry, availability and source labels. Unsupported Honda-specific signals stay blank. Diagnostic polling sends read requests; it is distinct from passive CAN listening.

## Keep a local record

Run the bridge in one terminal and the recorder in another:

```bash
python3 datalog.py --database sessions/fk8.sqlite --rate 2
python3 scripts/session_tool.py sessions/fk8.sqlite
python3 scripts/session_tool.py sessions/fk8.sqlite --session SESSION_ID --format csv --output /tmp/fk8.csv
```

The SQLite recorder runs until stopped or its storage limit is reached. It does not depend on the tablet. The older JSONL recorder and browser V1/V2 session import remain available. Snapshots can repeat a slow ECU reading; statistics and the PDF report count independent source timestamps once. To make a report, install `requirements-report.txt` and run:

```bash
python3 scripts/session_report.py sessions/fk8.sqlite SESSION_ID /tmp/fk8-report.pdf
python3 scripts/v11_report.py sessions/fk8.sqlite SESSION_ID /tmp/fk8-dossier.pdf
```

Backups are verified and never overwrite an existing destination. Retention is a dry run unless `--apply` is supplied:

```bash
python3 scripts/backup_restore.py backup sessions/fk8.sqlite /tmp/fk8-backup.sqlite
python3 scripts/retention.py sessions/fk8.sqlite --days 90
```

## Raspberry Pi and tablet

The proposed Pi 5 or Pi 4 is the vehicle-side host. It would handle the USB adapter, local database and any later verified passive CAN or GPS hardware. The removable Android tablet is only a display and maintenance terminal. On 64-bit Raspberry Pi OS, the installer can create a bridge service and optional recorder service:

```bash
bash scripts/install_raspberry_pi.sh --obd-port /dev/serial/by-id/YOUR_ADAPTER --record --kiosk
python3 scripts/system_health.py
systemctl --user status crimson-fk8.service crimson-fk8-recorder.service
bash scripts/uninstall_raspberry_pi.sh
```

The installer defaults to loopback access, no OBD adapter and no recorder unless those options are supplied. The uninstaller leaves recordings intact. These scripts have software and syntax tests, but no Pi power, thermal, ignition or endurance test yet. See [Raspberry Pi notes](RASPBERRY_PI.md) and the [hardware list](HARDWARE.md).

For a tablet browser, an SSH tunnel remains the supported path to the HTTP dashboard:

```bash
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:18765:127.0.0.1:8765 -L 127.0.0.1:18766:127.0.0.1:8766 user@fk8-pi.local
```

Open `http://127.0.0.1:18765/` on the tablet. Verify the Pi host key. The V10 [authenticated WebSocket stream](WIRELESS.md) is opt-in and defaults to loopback. The dashboard's **Links** page can connect with an enrolled token; forward port 8766 as well when using SSH. [NetHunter notes](NETHUNTER.md) distinguish Rootless from device-specific kernels.

## CAN, GPS, receiver and Hondata

The passive CAN tools are for an already verified silent interface or a virtual bench interface. They never transmit or configure a bus. The V10 classic decoder remains available; `can_dbc.py` adds offline multiplexed, signed, extended-ID and CAN FD DBC decoding with a definition hash. A user-supplied DBC is bench evidence only; live vehicle decoding still requires independently verified definitions. See [CANBUS.md](CANBUS.md).

The [GPS module](GPS.md) parses NMEA or local gpsd fixes, stores private routes in SQLite, and imports or exports GPX and GeoJSON. The GPS page can play and compare local route files without uploading coordinates. Lap timing requires an explicit closed-course session and a start point. It has software tests, not GPS hardware validation.

The Cobra RAD 480i remains the owner's receiver. The external feed adapter, SQLite event history and dashboard demo are separate. Cobra's supported app connection does not establish a documented direct alert API for this project. [RECEIVERS.md](RECEIVERS.md) records the boundary. Existing Hondata CSV import and normalized external feed remain; direct FlashPro streaming and tuning commands are absent.

## Behind the factory radio

The radio-side T-harness remains a reversible *concept*. Its pass-through must keep all occupied OEM circuits continuous with the Pi disconnected or powered down. No radio-side connector terminals, colors or orientations are published as installation-ready. The empty Honda 12-pin service cavity stays disconnected. Exact market, head-unit part number, amplifier option and matching Honda drawing are still required. Read [WIRING.md](WIRING.md) and the [original installation research](docs/installation.md) before selecting parts.

```mermaid
flowchart LR
  O[FK8 diagnostic socket] --> E[USB OBD adapter]
  E --> P[Pi 4 or 5]
  P --> D[(Local SQLite recordings)]
  P -->|SSH tunnel / private Wi-Fi| T[Removable tablet]
  L[Factory loom] --> H[Proposed pass-through T-harness]
  H --> R[Factory radio]
  H -. optional, unverified silent branch .-> C[Isolated CAN receiver]
```

## V11 bench tools and status

The [V11 installation guide](V11_INSTALLATION.md) gives exact commands for HTTPS/WSS, offline CAN FD replay, GPS recording, service-journal migration, receiver event recording and the hardware readiness application. The HTTPS server defaults to loopback, shares expiring owner tokens with the WSS service and refuses non-loopback access without TLS. The browser profile selector previews all six vehicle profiles; experimental selections do not change the OBD or CAN adapter.

The [V11 requirements matrix](V11_REQUIREMENTS_MATRIX.md) and [feature ledger](V11_FEATURE_MATRIX.md) separate completed software from partial and blocked work. The [wiring dossier](V11_WIRING_DOSSIER.md) keeps radio terminals unassigned. The [hardware readiness result](V11_HARDWARE_READINESS.md) is from this Pop!_OS development host. The [engineering report](V11_ENGINEERING_REPORT.md) and [test results](V11_TEST_RESULTS.md) carry the release evidence.

## What is verified

The [V10 feature matrix](docs/V10_FEATURE_MATRIX.md) separates implemented software from simulation, partial integrations and hardware blockers. [Test results](docs/V10_TEST_RESULTS.md) include the baseline, new tests, screenshots and accelerated recording run. The [architecture](ARCHITECTURE.md), [security](SECURITY.md), [troubleshooting](TROUBLESHOOTING.md), [compatibility](COMPATIBILITY.md), [roadmap](ROADMAP.md) and [changelog](CHANGELOG.md) cover the rest.

Run the development checks with:

```bash
python3 -m unittest discover -s tests -v
node tests/test_ui.cjs
python3 tests/browser_v10.py  # optional: Playwright and Chromium installed
python3 tests/browser_wireless_v10.py  # optional: real local WebSocket/browser integration
python3 tests/browser_v11.py  # optional: real WebGL and profile selector
python3 tests/endurance_v10.py
sha256sum -c SHA256SUMS
```

## Contributing

Keep wiring claims tied to the exact model year, market, radio or ECU interface and an accessible source. Label simulated, bench and measured values explicitly. Include tests for new data paths. Do not commit VINs, credentials, GPS history, receiver logs, photos of private documents or session databases. No ECU writes, vehicle control or CAN transmission belong in this project.
