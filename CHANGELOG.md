# Changelog

## V10 development branch

- Added bounded offline classic CAN replay and a validated subset of DBC decoding, with live interpretation gated by verified IDs.
- Added local GPS parsing/route export, multi-vehicle maintenance storage, measured-only health observations and PDF session review.
- Added opt-in authenticated WebSocket telemetry with expiring/revocable tokens and a TLS gate for non-loopback binding.
- Connected the dashboard Links page to that stream with in-memory tokens, reconnect handling, and fail-closed gauges; verified in real Chromium against a loopback bridge.
- Added backup, dry-run retention, optional Pi recorder service, display brightness, auto theme, low-power rendering and warning thresholds.
- Preserved the standalone simulator, owner photo, V1/V2 browser sessions, V9 SQLite and legacy JSONL recordings.

## V9 development branch

- Added 53-channel availability and provenance registry to the read-only bridge.
- Added SQLite WAL background recording without a fixed time limit, plus session inspection and CSV/JSON/JSONL/SQLite export.
- Added Raspberry Pi 5 user-service installer, uninstaller, and read-only host health utility.
- Kept the standalone HTML simulator, legacy JSONL logger, existing radio research, and owner photograph.

See [implementation report](docs/V9_IMPLEMENTATION_REPORT.md) for verification limits.
# V11 — vehicle integration and digital twin

- Embedded a conceptual WebGL FK8 twin in the offline HTML dashboard, retaining the owner photo, Canvas schematic, X-ray and 2D fallback. Added rotation, zoom, explode, transparent and component layers, quality-tagged telemetry labels and a six-profile preview.
- Added offline DBC multiplex/CAN FD/extended-ID decoding, persistent GPS routes and imports, per-vehicle measured historical baselines, receiver alert history and idempotent browser-journal migration.
- Added authenticated HTTPS dashboard service, private certificate provisioning, hardware readiness report and ignition shutdown state machine. Fixed SQLite access-store thread safety found in TLS tests.
- Added a six-page multi-source owner PDF dossier and an opt-in, reversible Chromium kiosk service for Raspberry Pi OS desktop.
- Added offline local GPX/GeoJSON route playback, spatial comparison and elevation rendering to the GPS page; imported traces are labelled separately from live GPS.
- Preserved the V10 read-only vehicle paths. No radio wiring, Pi power hardware, Cobra direct alerts or new vehicle definitions were validated.
