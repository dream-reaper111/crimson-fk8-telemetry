# V9 implementation report

## Implemented and verified in this environment

- Standalone simulator and existing 16-page UI: original Python and mock-browser suites passed.
- Read-only OBD Mode 01 bridge and loopback API: regression tests passed with loopback access.
- 53-channel registry with per-channel unit, source, timestamp, age, quality, availability, and nullable estimate confidence: unit tests passed. Registry presence is not ECU support.
- SQLite WAL session recording, crash retention, session listing, per-channel summaries that collapse repeated source timestamps, and CSV/JSON/JSONL/SQLite export: software tests passed for core storage; export formats were manually smoke checked. SQLite export backs up the entire database.
- Existing CAN activity counter, receiver file adapter, and Hondata file adapter: regression tests passed.

## Implemented, hardware untested

- Raspberry Pi 5 installation, user service, host health snapshot, and reversible service removal. Syntax/software checks only.
- ELM327 vehicle connection, silent CAN interface, BLE scan, tablet SSH tunnel, and external adapter feeds. Their software paths exist; no target hardware was available.

## Partial, simulation only, or blocked

- Dashboard 3D/X-ray/cityscape views are graphical illustrations; simulated vehicle motion is not a live measurement.
- The browser recorder retains its 30-minute cap. The SQLite backend removes that cap when space remains and runs independently of the tablet.
- Proprietary Honda channels, direct Cobra RAD 480i alerts, FlashPro direct streaming, factory radio harness fitment, GPS and lap timing, and real vehicle installation remain unverified or unimplemented. See [the feature ledger](V9_UNIMPLEMENTED_FEATURES.md).
