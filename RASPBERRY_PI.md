# Raspberry Pi 4/5 host

Use 64-bit Raspberry Pi OS, a protected vehicle-rated supply, cooling, and storage appropriate for repeated writes. [Pi 5 specifications](https://www.raspberrypi.com/products/raspberry-pi-5/) call for 5 V / 5 A USB-C power; [Pi 4 product brief](https://pip-assets.raspberrypi.com/categories/545-raspberry-pi-4-model-b/documents/RP-008344-DS-7-raspberry-pi-4-product-brief.pdf) lists 5 V / 3 A input. Do not infer a vehicle fuse size from either board specification.

```bash
bash scripts/install_raspberry_pi.sh --obd-port /dev/serial/by-id/YOUR_ADAPTER --record
python3 scripts/system_health.py
systemctl --user status crimson-fk8.service crimson-fk8-recorder.service
bash scripts/uninstall_raspberry_pi.sh
```

The installer defaults to loopback bridge access and no OBD/recording unless requested. The recorder service continues without a tablet. The uninstaller retains project files and databases. Ignition sensing, hardware watchdog, power controller and kiosk startup require selected hardware and are not installed by these scripts. Test shutdown after crank, low voltage and key-off before vehicle mounting.
# V11 power and bench checks

`power_controller.py` is a pure state machine for ON, OFF and UNKNOWN ignition inputs. It defaults to `DISABLED`, performs no GPIO writes and runs no shutdown command. The `SHUTDOWN_READY` decision requires an explicitly configured protected controller and an elapsed grace period. `scripts/install_raspberry_pi.sh --kiosk` optionally installs a reversible Chromium fullscreen user service for a Raspberry Pi OS desktop; it does not install a browser or change the host network. `scripts/hardware_readiness.py` reports each Pi, storage, power, USB, OBD, CAN, GPS, BLE, wireless, display, recording and shutdown check as PASS, FAIL, NOT CONNECTED, UNSUPPORTED or NOT TESTED. A missing device is never a pass. The [Raspberry Pi watchdog documentation](https://www.raspberrypi.com/documentation/computers/config_txt.html) notes that Raspberry Pi OS Bookworm needs `RuntimeWatchdogSec` configured before firmware watchdog handoff; this release does not change that system setting automatically.
