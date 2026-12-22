# Security

V10 adds an opt-in read-only WebSocket service. It defaults to loopback, requires a random expiring enrollment token, stores only the token hash, supports revocation and records failed authentication locally. Non-loopback binding requires an owner-supplied TLS certificate and key. The existing HTTP dashboard remains loopback-only and has no application login; reach it from a tablet through SSH forwarding. The dashboard's Links page can use the authenticated stream; it keeps the token in memory only and clears live gauges on disconnect.

`python3 scripts/security_health.py` checks release file hashes, local listening TCP sockets, the project's user services, dependency versions and optional wireless access events. It does not scan other hosts. Keep `configuration/wireless.sqlite`, certificates, private logs and backups out of Git.

The bridge binds to `127.0.0.1` and exposes only fixed GET routes. Use an authenticated SSH tunnel from a tablet; do not publish the bridge port. Private logs, GPS tracks, credentials, certificates, and local configuration belong outside Git. The HTTP bridge has no own authentication layer. A public or shared wireless listener is therefore not supported.

OBD queries are restricted to supported Mode 01 current-data commands. The CAN counter opens a raw receive socket only after checking a virtual or listen-only interface; verify hardware silence separately. There is no ECU write, DTC clear, CAN transmission, or receiver control endpoint.

Report security issues privately to the repository owner. Do not attach vehicle logs or credentials to public issues.
