# Telemetry and provenance

The registry contains 58 channel names. Fifteen direct Mode 01 PIDs may populate only when supported by the vehicle and adapter; boost is derived from fresh manifold and barometric pressure. Other registry names remain unavailable until a separately verified source exists. The V10 additions are charge temperature, GPS speed and altitude, brake status, and turbo efficiency. They are declarations only, not measurements.

Each bridge channel includes value, unit, timestamp, source, quality, age, availability and nullable confidence. `MEASURED`, `DERIVED`, `SIMULATED`, `BENCH_DECODE`, `UNSUPPORTED`, `STALE` and `OFFLINE` have different meanings. The health engine and PDF report use only measured or derived observations with distinct source timestamps. See `telemetry_channels.py` for canonical units and [V10 feature matrix](docs/V10_FEATURE_MATRIX.md) for support boundaries.
# V11 provenance rule

The 58-channel registry is unchanged. `intelligence_store.py` trains only from independent `MEASURED` OBD values with fresh source timestamps; `DERIVED`, `SIMULATED`, stale and invalid values are excluded. The WebGL twin displays available RPM, boost, coolant and voltage with their quality labels; its geometry and component positions are conceptual. A tire temperature does not imply brake temperature, so the brake overlay remains unavailable without an independent signal.
