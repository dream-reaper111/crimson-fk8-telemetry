# V10 feature completion matrix

Verification refers to this Linux development host unless stated otherwise. No vehicle or Pi hardware was connected.

| Area | State | Evidence and boundary |
| --- | --- | --- |
| V9 standalone simulator, 3D/X-ray scenes, 16 pages plus Night Run | IMPLEMENTED AND VERIFIED | Node interaction and canvas smoke test; Chromium screenshots at three sizes |
| Brightness, auto day/night palette, warning thresholds, low-power rendering | IMPLEMENTED AND VERIFIED | Node control assertions and browser screenshots; not measured on OLED hardware |
| 58-channel registry and Mode 01 bridge | IMPLEMENTED — HARDWARE UNTESTED | Unit and HTTP tests; 15 direct PIDs plus derived boost remain negotiated and freshness gated |
| Passive CAN observer, local classic capture and replay | IMPLEMENTED — HARDWARE UNTESTED | Replay/format validation tests; no physical interface or capture hardware |
| Plain classic CAN DBC subset | PARTIAL | Intel/Motorola signed and unsigned signals tested; multiplexed, FD and extended constructs rejected; live decode requires explicit verified IDs |
| Offline CAN activity bars in Links page | IMPLEMENTED AND VERIFIED | Node validation/render test; imported reports only, no live CAN connection |
| SQLite recording, backup, retention, PDF session review | IMPLEMENTED AND VERIFIED | Database tests, PDF signature and charts, accelerated timeline test |
| Explainable health observations | IMPLEMENTED AND VERIFIED | Screening rules, quality-gated baseline and deduplication tests; derived values lower confidence; no mechanical diagnosis |
| Multi-vehicle maintenance database | PARTIAL | Persistence, reminders and receipt tests pass; standalone HTML journal remains browser-local and PDF service history is not built |
| NMEA GPS, local gpsd reader, route, GPX and GeoJSON | PARTIAL | NMEA/replay/export tests; no receiver hardware or browser-to-backend synchronization |
| Authenticated read-only WebSocket and dashboard client | PARTIAL | Real browser/loopback bridge integration, authentication and revocation tested; direct TLS and Pi/tablet hardware untested, certificate provisioning manual |
| Raspberry Pi 4/5 installer, optional recorder service, uninstaller | IMPLEMENTED — HARDWARE UNTESTED | Shell syntax checks; no Pi or shutdown controller |
| Cobra RAD 480i direct alerts | BLOCKED | Manufacturer-supported alert data API not established; external feed remains functional |
| Hondata CSV and external feed | PARTIAL | Existing tests pass; no direct FlashPro telemetry interface |
| Factory radio T-harness | BLOCKED | Exact market, radio part number, amplifier option and official connector drawing unavailable |
| BLE pairing/sensor adapters and private access point | NOT IMPLEMENTED | Existing BLE discovery probe only |
| Six-hour real-time endurance and vehicle testing | NOT IMPLEMENTED | Accelerated six-hour timestamp test only |
