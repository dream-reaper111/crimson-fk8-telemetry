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
