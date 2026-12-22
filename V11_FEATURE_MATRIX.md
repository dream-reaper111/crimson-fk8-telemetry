# V11 feature ledger

The [requirements matrix](V11_REQUIREMENTS_MATRIX.md) records the phase-level audit and evidence. This ledger identifies release boundaries.

| Area | Classification | Evidence or limit |
|---|---|---|
| Existing V9/V10 dashboard, photo, simulator and recording formats | IMPLEMENTED AND VERIFIED | 49 Python tests; Node smoke; V10 Chromium checks |
| Conceptual WebGL twin and fallback | IMPLEMENTED AND VERIFIED | `tests/browser_v11.py`, four viewport sizes, screenshots |
| GPS SQLite routes and import | IMPLEMENTED AND VERIFIED | `tests/test_v11_core.py` persistence and invalid import rollback |
| Browser route playback from local files | IMPLEMENTED AND VERIFIED | Chromium import, scrub, play, visual route and elevation, invalid-file rejection |
| Historical measured baseline model | IMPLEMENTED AND VERIFIED | `tests/test_v11_core.py` quality exclusion, per-vehicle isolation |
| Advanced offline DBC/CAN FD decoder | IMPLEMENTED AND VERIFIED | Multiplex, Motorola, Intel, signed, extended and FD fixture |
| HTTPS dashboard and wireless token revocation | IMPLEMENTED AND VERIFIED | Real TLS loopback request test |
| Multi-source PDF dossier | IMPLEMENTED AND VERIFIED | Six-page PDF fixture includes photo, measured charts, route, service, receiver and readiness |
| Browser maintenance migration and receiver history | IMPLEMENTED AND VERIFIED | Idempotence and provenance tests |
| Pi systemd bridge, recorder and optional kiosk | IMPLEMENTED — HARDWARE UNTESTED | Reversible user services; no Raspberry Pi connected |
| Passive live SocketCAN | IMPLEMENTED — HARDWARE UNTESTED | Interface check exists; physical adapter absent |
| Ignition state machine | SIMULATION ONLY | No protected controller configured |
| Cobra direct Bluetooth alert decoding | BLOCKED | No published authorized alert protocol found |
| Radio pinout and T-harness build | BLOCKED | Exact market, part number, amplifier and factory drawing absent |
| BLE sensor profiles, private AP, direct SQLite-to-browser route binding and unified maintenance UI | PARTIAL | Data paths exist; end-to-end target workflows incomplete |
| Six-hour wall-clock reliability result | PARTIAL | In progress; cannot pass until full time and integrity check finish |
