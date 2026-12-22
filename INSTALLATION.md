# Installation

## Pop!_OS or other Linux bench host

```bash
bash launch.sh
python3 datalog.py --database sessions/fk8.sqlite --rate 2
```

The first command serves the simulator on loopback. The second keeps a persistent record of bridge snapshots; with no OBD adapter configured, values remain unavailable. To enable standard diagnostic reads, restart the bridge with `bash launch.sh --obd-port /dev/serial/by-id/YOUR_ADAPTER` while parked. Install `requirements-obd.txt` in a virtual environment first.

## Raspberry Pi OS 64-bit

```bash
bash scripts/install_raspberry_pi.sh
python3 scripts/system_health.py
systemctl --user status crimson-fk8.service
```

The installed service starts with OBD disabled. Edit the generated user service `ExecStart` to add a verified serial path, then run `systemctl --user daemon-reload` and `systemctl --user restart crimson-fk8.service`. Run `bash scripts/uninstall_raspberry_pi.sh` to remove the service. The uninstaller retains databases and project files.

For a tablet, forward loopback port 8765 over SSH as shown in the README. The application has no authenticated direct network listener.
