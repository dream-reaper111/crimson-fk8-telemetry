# V11 engineering report

Development base: `ea2ab9559174d73d097e4e036c55dc726ed09d43`, `feature/v10-vehicle-intelligence`. Development branch: `feature/v11-digital-twin`. Date: 2026-12-22. This report describes software evidence, not a vehicle installation approval.

## V9 → V10 → V11

| Release | Main working scope | Regression count | Hardware state |
|---|---|---:|---|
| V9 | Offline simulator, owner photo, read-only OBD bridge, 31+ baseline channels, session compatibility | 23 Python tests | No owner-vehicle bench validation |
| V10 | 58-channel registry, 16 pages, persistent SQLite sessions, basic passive CAN/DBC, GPS route logic, maintenance, authenticated WSS and PDF | 41 Python tests | Pi/Cobra/radio interfaces untested |
| V11 | Conceptual WebGL twin and fallback; offline advanced DBC/CAN FD; private GPS and receiver stores; measured per-vehicle models; HTTPS; readiness app and journal migration | 49 Python tests | Same hardware gate; no physical vehicle claims |

## Delivered and verified in software

- **IMPLEMENTED AND VERIFIED:** WebGL twin with red conceptual FK8 body, bronze wheels, wing, black trim, rotate/zoom, exploded and transparent body, engine/drivetrain/suspension/brake/tire/cooling/exhaust/electrical layers, quality-tagged telemetry and a forced 2D fallback. Chromium rendered four viewport sizes, including portrait. The original owner photo remains embedded and byte-identical to V10.
- **IMPLEMENTED AND VERIFIED:** offline `can_dbc.py` decoding for multiplexing, Intel/Motorola ordering, signed values, scaling, extended IDs and CAN FD records. Output carries a definition hash and `BENCH_DECODE` label. Live SocketCAN remains read-only and separately gated by verified definitions.
- **IMPLEMENTED AND VERIFIED:** SQLite GPS routes, validated GPX/GeoJSON import, NMEA/gpsd recorder path, local exports and source labels. The GPS screen imports local GPX/GeoJSON for route scrubbing, playback, spatial comparison and elevation, with an explicit `IMPORTED` label and no upload. SQLite external receiver alert history has deduplication; browser maintenance journal migration is non-destructive and detects duplicates.
- **IMPLEMENTED AND VERIFIED:** per-vehicle versioned statistical baselines from independent measured OBD source timestamps, with provenance and explainable inspection prompts. Simulated, derived, stale and malformed values are excluded. No mechanical diagnosis is generated.
- **IMPLEMENTED AND VERIFIED:** authenticated HTTPS dashboard with TLS required outside loopback, owner token expiry/revocation, self-signed private certificate provisioning and a read-only hardware readiness application. An SQLite cross-thread access error found during real TLS testing was repaired.
- **IMPLEMENTED AND VERIFIED:** a six-page multi-source PDF dossier renders the original owner photo, independent measured trends, data quality, GPS route, maintenance, receiver history and hardware readiness when supplied; unavailable data is identified. All inherited V10 pages, the 58-channel registry and recording formats remain in place. A six-profile selector previews status; experimental choices do not alter vehicle adapters.

## Partial, blocked and untested

- **PARTIAL:** The twin is conceptual geometry, not a dimensional FK8 scan. Brake temperature, sensor location calibration and most subsystem overlays have no verified live signals. The existing 16 pages remain; the UI mode names are represented through existing pages and controls rather than a new mode router.
- **PARTIAL:** GPS history has SQLite storage and local browser playback, but no licensed offline map tiles or direct SQLite-to-browser route binding. Maintenance migration uses a CLI; the browser journal still writes its original localStorage data. Live maintenance editing remains pending.
- **IMPLEMENTED — HARDWARE UNTESTED:** Pi 4/5 installer/systemd bridge, optional recorder and fullscreen Chromium kiosk, read-only OBD and passive SocketCAN paths, GPSD and BLE discovery require target hardware verification. Watchdog and AP configuration are not automated by V11.
- **SIMULATION ONLY:** `power_controller.py` models ignition ON/OFF/UNKNOWN and a delayed shutdown decision. Physical ignition sensing and power control remain disabled.
- **BLOCKED:** direct Cobra RAD 480i alert streaming has no documented authorized alert API in the available manufacturer material. The external feed remains usable. Exact Display Audio connector assignments are blocked on radio part number, market, amplifier option and matching authorized factory drawing. The unused Honda 12-pin service cavity remains disconnected.
- **NOT IMPLEMENTED:** CAN injection, actuator control, ECU programming, security bypass, detector interference and automatic development-host network changes. These are outside this project's permitted read-only design.
- **PARTIAL:** The six-hour wall-clock synthetic endurance run is in progress. Its 424-second interim record is not a six-hour pass.

## Hardware purchasing and verification

Use [HARDWARE.md](HARDWARE.md) as a planning list for Pi 5 or Pi 4, protected power, shutdown controller, isolated silent CAN, ELM327 USB OBD, GNSS, SSD/endurance storage, cooling, display, tablet, reversible harness and the already owned Cobra. Prices are planning allowances or require a fresh quote. Validate input transients, current, thermals and continuity on a bench before any vehicle installation. The [readiness report](V11_HARDWARE_READINESS.md) is from a Pop!_OS host and does not validate those parts.

## Launch and next work

Run `bash launch.sh` for the loopback dashboard, or open `FK8_R_Telemetry.html` directly for offline simulation. [V11_INSTALLATION.md](V11_INSTALLATION.md) has exact OBD, SQLite, HTTPS/WSS, CAN FD, GPS, receiver and Raspberry Pi commands. [V11_TEST_RESULTS.md](V11_TEST_RESULTS.md) records executable checks and screenshots. [V11_WIRING_DOSSIER.md](V11_WIRING_DOSSIER.md) records the head-unit research gate.

V11 follow-up priorities: finish the six-hour result; bench target Pi power/storage/CAN/GPS/OBD; obtain exact Honda drawings and radio identification; bind the maintenance/GPS/receiver stores to one authenticated owner workflow; then expand consolidated reports and route playback. Do not substitute an experimental vehicle profile or a user-supplied DBC for verified FK8 definitions.
