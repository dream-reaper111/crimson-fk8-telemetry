# Architecture

The [owner's FK8 dashboard](FK8_R_Telemetry.html) is one offline-capable HTML file. It keeps its simulator and V1/V2 session import. The optional Python bridge binds to loopback and makes only supported read-only Mode 01 diagnostic requests. The SQLite recorder reads that bridge independently of any tablet. See the [dataflow diagram](docs/diagrams/v10-system.mmd).

V10 adds `can_monitor.py` for passive SocketCAN and offline candump analysis, `gps_track.py` for local route processing, `maintenance_store.py` for multi-vehicle service history, `vehicle_health.py` for measured-only screening, and `wireless.py` for an opt-in authenticated WebSocket stream. None of these modules transmits CAN frames or controls the car. Read the [feature matrix](docs/V10_FEATURE_MATRIX.md) for tested limits.
# V11 addition

The [V11 dataflow diagram](docs/diagrams/v11-dataflow.mmd) shows the new SQLite route, receiver and per-vehicle baseline stores beside the existing session store. `can_dbc.py` decodes user-supplied definitions only for offline bench logs; the live SocketCAN gate remains separate. The WebGL twin is embedded into the standalone HTML by `scripts/embed_digital_twin.py`, which also embeds the profile preview data. `secure_dashboard.py` serves only that HTML with owner-issued expiring tokens and optional TLS; `wireless.py` transports read-only snapshots. No tablet process owns a physical vehicle interface.
