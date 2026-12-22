# Roadmap

## V11 priorities

1. Bench-test Pi 4/5 power, storage, thermal behavior, ignition shutdown and a full six-hour wall-clock recording with the tablet disconnected.
2. Integrate the authenticated WebSocket client into the dashboard with certificate provisioning, secure enrollment UI and reconnection indicators.
3. Add a chart-ready persistent GPS/event schema, route import and synchronized historical playback; verify GPS timing on a closed course.
4. Add a full DBC library for multiplexed and CAN FD definitions only after a reviewed compatibility and validation design. Obtain authorized FK8 signal evidence before enabling live decode.
5. Verify radio part number, market and Honda connector views, then build and test a pass-through harness on the bench.

1. Bench-test the Pi 5, protected supply, shutdown controller, USB OBD adapter, and wireless tablet while recording through disconnects.
2. Obtain the exact 2017 FK8 market, radio part number, amplifier configuration, Honda connector views, and harness drawings. Validate continuity before any optional branch.
3. Acquire authorized CAN and receiver signal definitions, then test freshness and source labels against independent references.
4. Extend the persistent database to maintenance, GPS, receiver events, and chart-ready analysis with measured data.

Feature status is tracked in [V9_UNIMPLEMENTED_FEATURES.md](docs/V9_UNIMPLEMENTED_FEATURES.md).
