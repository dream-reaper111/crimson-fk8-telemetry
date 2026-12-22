# Architecture

The [owner's FK8 dashboard](FK8_R_Telemetry.html) is one offline-capable HTML file. It keeps its simulator and V1/V2 session import. The optional Python bridge binds to loopback and makes only supported read-only Mode 01 diagnostic requests. The SQLite recorder reads that bridge independently of any tablet. See the [dataflow diagram](docs/diagrams/v10-system.mmd).

V10 adds `can_monitor.py` for passive SocketCAN and offline candump analysis, `gps_track.py` for local route processing, `maintenance_store.py` for multi-vehicle service history, `vehicle_health.py` for measured-only screening, and `wireless.py` for an opt-in authenticated WebSocket stream. None of these modules transmits CAN frames or controls the car. Read the [feature matrix](docs/V10_FEATURE_MATRIX.md) for tested limits.
