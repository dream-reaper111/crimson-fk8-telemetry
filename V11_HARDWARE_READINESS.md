# V11 hardware readiness — development host

`python3 scripts/hardware_readiness.py --minimum-free-gb 2` ran on Pop!_OS x86_64 on 2026-12-22. Results are local-host checks, not Pi or vehicle validation.

| Check | Status | Evidence |
|---|---|---|
| Raspberry Pi identification | UNSUPPORTED | No Pi model identifier |
| Raspberry Pi OS compatibility | UNSUPPORTED | Pop!_OS x86_64 host |
| Storage capacity | PASS | 261.03 GiB free, 2 GiB threshold |
| 1 MiB sync write | PASS | 108.50 MiB/s on development storage |
| CPU temperature | PASS | 27.8 °C host sensor |
| Pi undervoltage | NOT TESTED | `vcgencmd` unavailable |
| USB inventory | NOT CONNECTED | `lsusb` unavailable or no listed devices |
| OBD adapter | NOT CONNECTED | No path supplied |
| Passive CAN adapter | NOT CONNECTED | No interface supplied |
| GPS receiver | NOT CONNECTED | No path supplied |
| BLE adapter directory | PASS | Linux adapter directory present; pairing untested |
| Wireless enrollment database | NOT TESTED | No database supplied to readiness run |
| Target display performance | NOT TESTED | Host Chromium test is separate |
| Recording integrity | NOT TESTED | No production session database supplied |
| Ignition shutdown recovery | NOT TESTED | Protected controller absent |
| Watchdog | NOT CONNECTED | No watchdog action taken |

Summary: **4 PASS, 0 FAIL, 5 NOT CONNECTED, 5 NOT TESTED, 2 UNSUPPORTED**. Run the same command on the actual Pi with explicit device paths and retain its JSON report. A PASS for a device path means recognition only, not automotive electrical suitability.
