# V11 test results — 2026-12-22

## Baseline and final regression

| Check | V10 baseline | V11 final |
|---|---:|---:|
| `python3 -m unittest discover -s tests -q` | 41 pass | 49 pass, 0 fail, 0 skipped |
| `node tests/test_ui.cjs` | pass | pass; 16 inherited pages and 49,000 Canvas calls |
| `python3 tests/browser_v10.py` | pass | pass; 7 viewports, navigation and settings |
| `python3 tests/browser_wireless_v10.py` | pass | pass; authenticated stream and revocation |
| `python3 tests/browser_v11.py` | not present | pass; WebGL at 800×480, 1280×720, 1920×1080, 600×1024; forced 2D fallback; local route import/playback |
| `bash -n` installer, uninstaller and launcher | pass | pass |

V11 Python fixtures cover multiplexed Intel/Motorola DBC signals, signed scaling, extended ID, offline CAN FD, GPS persistence and invalid import rollback, independent measured model training, per-vehicle isolation, journal deduplication, receiver event history, missing-hardware statuses, ignition state transitions, real loopback HTTPS, token expiration/revocation, certificate generation and a populated six-page PDF dossier. Existing PDF tests remain in the full suite.

Real Chromium screenshots: [1280×720 twin](docs/screenshots/v11-twin-1280x720.png), [600×1024 twin](docs/screenshots/v11-twin-600x1024.png) and [local route playback](docs/screenshots/v11-route-1280x720.png). The embedded original photograph was compared to the V10 base commit by SHA-256 extraction and matched exactly.

## Performance and endurance

The V10 accelerated six-hour timestamp simulation is preserved; it is not wall-clock evidence. `scripts/endurance_v11.py` launched a genuine six-hour **wall-clock synthetic** 1 Hz recorder in a live process on this host. At an interim 424-second record: 425 snapshots, 0 skipped slots, 0.052% of one CPU core for the recorder process, peak RSS 22,564 KiB, SQLite main file 3,526,656 bytes, integrity `ok`. SQLite WAL size may vary and is excluded from that main-file figure. The final six-hour outcome remains **PENDING** until the process writes its `finished` record. The test uses synthetic fixtures and says nothing about ECU or Pi resource behavior.

The host hardware readiness run produced 4 PASS, 0 FAIL, 5 NOT CONNECTED, 5 NOT TESTED and 2 UNSUPPORTED. See [V11_HARDWARE_READINESS.md](V11_HARDWARE_READINESS.md). No live FK8, Raspberry Pi, radio harness, Cobra or GPS hardware test was performed.
