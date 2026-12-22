# V10 test record

Date: 2026-12-21. Baseline commit `d97a8a489cc8d10abf9979001097bc88043319b7` had a clean working tree, 23/23 Python tests, a passing Node dashboard smoke test, and valid V9 SHA256SUMS.

V10 final software run: 41 Python unit/integration tests passed, 0 failed, 0 skipped. The Node mock-browser interaction/canvas test passed, including the V10 CAN report view and display controls. `bash -n`, Python compilation, checksum validation and `git diff --check` passed. The WebSocket integration tests read the running loopback bridge, rejected a bad token, accepted an enrolled token and closed after revocation. The PDF test generated a two-page PDF with a populated measured RPM/coolant graph. No direct hardware tests were possible.

Real Chromium through Playwright passed page navigation, source fail-closed behavior, brightness, day palette, low-power control, and horizontal-overflow checks at 800×480, 1024×600, 1280×720, 1920×1080, 2560×1440, 3440×1440 and 600×1024. Default simulator screenshots were captured and inspected at [800×480](v10-800.png), [1280×720](v10-1280.png) and [portrait 600×1024](v10-portrait.png). No full touchscreen hardware test was possible.

`tests/browser_wireless_v10.py` additionally passed in real Chromium: an enrolled token opened the dashboard's WebSocket connection to a loopback bridge with measured bench data, the RPM and speed gauges populated, and revocation blanked the gauges. This was a local bench integration, not a vehicle or remote TLS test.

`tests/endurance_v10.py` wrote 2,160 explicitly synthetic offline snapshots spanning six hours of **virtual timestamps** at one snapshot per ten virtual seconds. SQLite integrity returned `ok`, maximum process RSS was 15,656 KiB, and no simulated values were counted as measurements. The run completed in 5.666 seconds when run alone and 46.678 seconds while the full suite competed for the host. This is an accelerated storage/recovery check, not a six-hour wall-clock or Pi endurance result.

Hardware tests skipped because equipment was unavailable: live FK8 OBD, isolated CAN bus, USB GPS, Cobra RAD 480i, FlashPro, Raspberry Pi 4/5, ignition controller, tablet, and factory radio harness. Full TLS certificate provisioning, BLE sensor pairing, kiosk operation and high-rate CAN load remain untested or unimplemented as listed in [the feature matrix](V10_FEATURE_MATRIX.md).
