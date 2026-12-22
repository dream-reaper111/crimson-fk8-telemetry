# V9 architecture

```mermaid
flowchart LR
  A[ELM327 Mode 01] --> B[server.py OBD worker]
  B --> C[loopback HTTP /api/telemetry]
  C --> D[Standalone HTML dashboard]
  C --> E[datalog.py]
  E --> F[(SQLite WAL)]
  G[Documented external receiver file] --> C
  H[Documented Hondata adapter file] --> C
  I[Silent SocketCAN interface] --> J[can_activity.py frame count]
  J -. no decoded vehicle channels .-> C
  K[Tablet SSH tunnel] --> D
```

The HTML remains self-contained for offline simulation. The bridge exposes only fixed GET routes and binds to loopback. Mode 01 diagnostic reads are active queries. `can_activity.py` is a separate passive counter and refuses a non-listen-only physical interface. Its count is never promoted to a vehicle measurement.

`telemetry_channels.py` defines 53 canonical channel names, units, and an unavailable state. The bridge supplies 15 negotiated Mode 01 PIDs plus derived boost when both pressures are fresh. Browser simulation, Hondata file ingestion, and receiver file ingestion have separate provenance. Unsupported proprietary channels stay null.

The SQLite recorder writes one transaction per bridge snapshot and uses WAL mode. It retains incomplete sessions after interruption. It stores the source snapshot and its reported timestamp so repeated polling is distinguishable from new sensor updates. The legacy JSONL recorder and browser V1/V2 import paths remain available.
