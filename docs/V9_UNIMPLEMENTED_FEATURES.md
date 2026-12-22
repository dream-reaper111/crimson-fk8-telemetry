# V9 feature ledger

| Feature | Classification | Evidence or blocker |
| --- | --- | --- |
| Offline simulator, 16 dashboard pages, graphical vehicle scenes | IMPLEMENTED AND VERIFIED | Existing Node mock-browser smoke test; visual device verification pending |
| Read-only OBD bridge | IMPLEMENTED — HARDWARE UNTESTED | Mode 01 unit and HTTP tests; no vehicle adapter |
| SQLite recording and recovery | IMPLEMENTED AND VERIFIED | Storage tests, integrity check; no extended Pi endurance run |
| 53 channel metadata states | IMPLEMENTED AND VERIFIED | Registry test; only standard negotiated PIDs can populate from OBD |
| SocketCAN frame count | IMPLEMENTED — HARDWARE UNTESTED | Parser tests; no physical CAN interface |
| Passive DBC decoding and CAN dashboard | NOT IMPLEMENTED | Requires authorized definitions and UI work |
| Factory T-harness | BLOCKED | Exact radio, market, amplifier and Honda connector drawing absent |
| Pi service and host health | IMPLEMENTED — HARDWARE UNTESTED | Script syntax checks; no Pi 5 |
| Authenticated wireless dashboard, private AP, BLE pairing | NOT IMPLEMENTED | SSH tunnel remains the supported private path |
| Android browser and Kali NetHunter tablet | PARTIAL | Responsive HTML and SSH instructions; no device test |
| Cobra RAD 480i direct alerts | BLOCKED | No authorized alert interface documented or tested |
| Hondata historical CSV import | IMPLEMENTED AND VERIFIED | Existing mock-browser import tests; direct FlashPro streaming unimplemented |
| GPS route, lap and sectors | SIMULATION ONLY | No GPS driver or real route data |
| Maintenance journal | PARTIAL | Existing browser-local journal, no SQLite maintenance tables |
| Security inspection dashboard | NOT IMPLEMENTED | Loopback-only bridge retained |
| Live proprietary Honda signals | BLOCKED | No validated authorized signal definitions |
| PDF report and database rotation | NOT IMPLEMENTED | CSV, JSON, JSONL and SQLite exports available |
