# Security

The bridge binds to `127.0.0.1` and exposes only fixed GET routes. Use an authenticated SSH tunnel from a tablet; do not publish the bridge port. Private logs, GPS tracks, credentials, certificates, and local configuration belong outside Git. The HTTP bridge has no own authentication layer. A public or shared wireless listener is therefore not supported.

OBD queries are restricted to supported Mode 01 current-data commands. The CAN counter opens a raw receive socket only after checking a virtual or listen-only interface; verify hardware silence separately. There is no ECU write, DTC clear, CAN transmission, or receiver control endpoint.

Report security issues privately to the repository owner. Do not attach vehicle logs or credentials to public issues.
