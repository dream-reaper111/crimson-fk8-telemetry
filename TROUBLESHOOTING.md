# Troubleshooting

- **Dashboard says NOT CONFIGURED:** the default server has no OBD adapter. Confirm the explicit serial path and adapter permissions while parked.
- **Stale readings:** confirm ignition, adapter connection and source timestamps. Repeated browser refreshes are not new ECU samples.
- **No CAN frames:** check the chosen interface's UP and LISTEN-ONLY state, physical layer and verified network documentation. Do not change bus settings on a vehicle to make a counter move.
- **Wireless stream closes:** check token expiration, revocation and whether the first JSON message arrived within three seconds. Non-loopback service requires TLS.
- **SQLite report fails:** install `requirements-report.txt`, verify the session ID, available storage and `PRAGMA integrity_check` through `scripts/session_tool.py` or a SQLite tool.
- **Pi service fails:** inspect `systemctl --user status crimson-fk8.service` and `journalctl --user -u crimson-fk8.service`. Confirm the configured serial path exists and the virtual environment was installed.
