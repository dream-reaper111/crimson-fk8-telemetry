# V11 requirements audit

Audited against V10 commit `ea2ab9559174d73d097e4e036c55dc726ed09d43` on 2026-12-22. Baseline: 41 Python tests, Node UI smoke test, Chromium responsive and wireless checks all passed. The 58-channel registry, owner photograph, 16 dashboard pages, JSONL and V1/V2 import, SQLite session files, read-only OBD bridge and external adapters were retained.

| Requirement | V10 baseline | V11 result | Classification |
|---|---|---|---|
| Offline dashboard, owner photo, Night Run, 16 pages | Working | Preserved; Chromium checked | IMPLEMENTED AND VERIFIED |
| 3D vehicle | Canvas schematic | Conceptual WebGL model with rotate, zoom, explode, transparent body, layer selection and 2D fallback; four Chromium sizes | IMPLEMENTED AND VERIFIED |
| OEM-accurate FK8 digital geometry | None | No authorized CAD or dimensional scan | BLOCKED |
| Live subsystem overlays | Partial channel labels | Quality-tagged RPM, boost, coolant and voltage in twin; brake temperature unavailable | PARTIAL |
| Baseline learning | In-memory screening | Per-vehicle SQLite model with version and training provenance; measured OBD only | IMPLEMENTED AND VERIFIED |
| CAN classic replay | Working | Preserved | IMPLEMENTED AND VERIFIED |
| Advanced DBC and CAN FD | Classic simple subset | Multiplex, Intel/Motorola, signed, scale, extended ID and FD **offline** decoding | IMPLEMENTED AND VERIFIED |
| Live FK8 CAN interpretation | No authorized definitions | Live gate still requires independently verified IDs | BLOCKED |
| Pi 4/5 systemd, recorder and kiosk | Installer provided | Optional fullscreen Chromium user service with reversible removal; no Pi hardware bench | IMPLEMENTED — HARDWARE UNTESTED |
| Ignition shutdown | Documentation only | Pure state machine and simulated inputs; no physical control | SIMULATION ONLY |
| Authenticated wireless | WSS option, token revoke | HTTPS static dashboard, private cert tool and thread-safe revocation | IMPLEMENTED AND VERIFIED |
| Private AP and BLE pairing | Discovery only | No automated AP or sensor profile pairing | NOT IMPLEMENTED |
| Persistent GPS | In-memory route | SQLite route store, GPSD/NMEA recorder, GPX/GeoJSON import/export data | IMPLEMENTED AND VERIFIED |
| Offline map tiles, interactive route playback | Canvas illustration | Local GPX/GeoJSON route import, scrub, play, comparison and elevation verified in Chromium; no licensed map tiles or direct SQLite browser binding | PARTIAL |
| Cobra RAD 480i direct alerts | No documented API | Manufacturer app compatibility researched; direct alert interface remains unavailable | BLOCKED |
| External receiver alerts | Fresh read-only feed | SQLite alert history, deduplication, CLI recorder | IMPLEMENTED AND VERIFIED |
| Browser service journal | Local browser JSON | Non-destructive SQLite migration with deduplication | IMPLEMENTED AND VERIFIED |
| Fully unified live maintenance UI | Two stores | CLI migration; browser journal still writes localStorage | PARTIAL |
| Factory Display Audio harness | Concept only | Updated dossier and diagrams; no terminal assignments | BLOCKED |
| Hardware readiness | Host snapshot | Individual statuses and JSON report; no car/Pi hardware present | IMPLEMENTED AND VERIFIED |
| Advanced PDF with all data sources | Session PDF | Six-page local PDF with photo, measured charts, GPS, maintenance, receiver, readiness and quality; Hondata and DTC sections pending | PARTIAL |
| Vehicle profiles | Six profile records | Profiles retained; only 2017–19 FK8 enabled | PARTIAL |
| Genuine six-hour endurance | Accelerated V10 test | Wall-clock synthetic soak started; completion requires final record | PARTIAL |

All “verified” entries above mean software behavior was observed in tests. They do not mean vehicle hardware, head-unit wiring, Pi power, Cobra or GPS receiver validation.
