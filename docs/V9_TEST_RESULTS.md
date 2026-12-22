# V9 test results

Baseline on 2026-12-21: 20 Python tests passed with loopback socket access; Node UI smoke passed and reported 16 pages. In the restricted sandbox, four HTTP tests errored on socket creation; all passed with approved loopback access.

V9 after storage and metadata changes: 23 Python tests passed, 0 failed, 0 skipped; Node UI mock-browser smoke passed. Chromium screenshots were captured and visually inspected at 1280×720, 800×480, and 600×1024. The default Night Run scene, gauges and responsive controls rendered at all three sizes. This is a rendering check of the default simulator view, not a complete interactive browser test. No Pi or vehicle resource/endurance run was possible.

The new tests verify unsupported channel states, interrupted SQLite session recovery, SQLite integrity, repeated timestamp deduplication, and rejection of simulator snapshots from the OBD session store. The existing suites verify Mode 01 allowlisting, read-only HTTP behavior, stale signal handling, passive CAN mode checks, and receiver adapter provenance.

The session export CLI was smoke tested with a one-sample SQLite session: CSV, JSON, JSONL, and a distinct SQLite backup completed. `scripts/system_health.py` produced a Linux host snapshot; Pi-specific throttle, Bluetooth, Wi-Fi, and USB fields were unavailable on this host. `bash -n` and Python compilation passed for the new scripts. The standalone dashboard contains 16 navigation pages plus Night Run and 10 chart/trend canvases; the mock test exercises drawing, but every chart has not been independently visualized with historical data.

On this Pop!_OS host, a temporary SQLite database accepted 1,000 small bridge snapshots in 2.975 seconds (336 snapshots/s) with `PRAGMA integrity_check=ok`. That test is a local storage microbenchmark, not a Pi or extended recording result. The sample contained one source timestamp, so the statistics correctly reported one independent RPM measurement.
