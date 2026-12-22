#!/usr/bin/env python3
"""Read-only bench readiness report; missing equipment is never a pass."""
import argparse
import json
import os
import platform
import shutil
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from can_activity import inspect
from scripts.system_health import read, snapshot

STATES = {"PASS", "FAIL", "NOT CONNECTED", "UNSUPPORTED", "NOT TESTED"}


def item(status, detail):
    if status not in STATES:
        raise ValueError(status)
    return {"status": status, "detail": detail}


def run(args):
    host = snapshot()
    report = {"generated_at": time.time(), "host": platform.node(), "checks": {}}
    checks = report["checks"]
    model = read("/proc/device-tree/model")
    checks["raspberry_pi"] = item("PASS" if model and "Raspberry Pi" in model else "UNSUPPORTED",
                                   model or "No Raspberry Pi model identifier on this host")
    os_release = read("/etc/os-release") or ""
    compatible = "Debian" in os_release or "Raspberry Pi OS" in os_release
    checks["operating_system"] = item("PASS" if compatible else "UNSUPPORTED",
                                       platform.platform())
    free = host["storage_free_bytes"]
    checks["storage_capacity"] = item("PASS" if free >= args.minimum_free_gb*1024**3 else "FAIL",
                                       f"{free/1024**3:.2f} GiB free; threshold {args.minimum_free_gb:.2f} GiB")
    try:
        with tempfile.NamedTemporaryFile(dir=args.storage_path, prefix=".fk8-bench-", delete=True) as tmp:
            data = os.urandom(1024*1024)
            begin = time.monotonic();tmp.write(data);tmp.flush();os.fsync(tmp.fileno())
            rate = 1/(time.monotonic()-begin)
        checks["storage_write"] = item("PASS" if rate >= 1 else "FAIL", f"1 MiB sync write: {rate:.2f} MiB/s")
    except OSError as exc:
        checks["storage_write"] = item("FAIL", str(exc))
    temp = host["cpu_temperature_c"]
    checks["cpu_temperature"] = item("NOT TESTED" if temp is None else "PASS" if temp < 80 else "FAIL",
                                      "Sensor unavailable" if temp is None else f"{temp:.1f} °C")
    flags = host["pi_throttle_flags"]
    checks["power_warnings"] = item("NOT TESTED" if flags is None else
                                     "FAIL" if flags["undervoltage_now"] or flags["throttled_now"] else "PASS",
                                     "vcgencmd unavailable" if flags is None else json.dumps(flags))
    checks["usb"] = item("NOT CONNECTED" if not host["usb_devices"] else "PASS",
                          "lsusb unavailable or no devices" if not host["usb_devices"] else f"{len(host['usb_devices'])} listed devices")
    checks["obd"] = item("NOT CONNECTED" if not args.obd_device else
                          "PASS" if Path(args.obd_device).exists() else "NOT CONNECTED",
                          args.obd_device or "No OBD adapter path supplied")
    if not args.can_interface:
        checks["can"] = item("NOT CONNECTED", "No passive CAN interface supplied")
    else:
        try:
            kind = inspect(args.can_interface)
            checks["can"] = item("PASS", f"{args.can_interface}: {kind}; passive inspection only")
        except (OSError, ValueError) as exc:
            checks["can"] = item("FAIL", str(exc))
    checks["gps"] = item("NOT CONNECTED" if not args.gps_device else
                          "PASS" if Path(args.gps_device).exists() else "NOT CONNECTED",
                          args.gps_device or "No GPS device path supplied")
    checks["ble"] = item("NOT CONNECTED" if not Path("/sys/class/bluetooth").exists() else "PASS",
                          "BlueZ adapter directory present" if Path("/sys/class/bluetooth").exists() else "No Bluetooth adapter")
    checks["wireless_auth"] = item("NOT TESTED" if not args.access_database else
                                    "PASS" if Path(args.access_database).exists() else "NOT CONNECTED",
                                    args.access_database or "No access database supplied")
    checks["display_performance"] = item("NOT TESTED", "Run tests/browser_v11.py on the target display")
    if args.recording_database:
        try:
            db = sqlite3.connect(f"file:{Path(args.recording_database).resolve()}?mode=ro", uri=True)
            integrity = db.execute("PRAGMA integrity_check").fetchone()[0];db.close()
            checks["recording_integrity"] = item("PASS" if integrity == "ok" else "FAIL", integrity)
        except sqlite3.Error as exc:
            checks["recording_integrity"] = item("FAIL", str(exc))
    else:
        checks["recording_integrity"] = item("NOT TESTED", "No recording database supplied")
    checks["shutdown_recovery"] = item("NOT TESTED", "Requires protected ignition controller and power-cycle bench test")
    checks["hardware_watchdog"] = item("NOT TESTED" if Path("/dev/watchdog").exists() else "NOT CONNECTED",
                                        "No watchdog action was taken")
    report["summary"] = {state: sum(x["status"] == state for x in checks.values()) for state in sorted(STATES)}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--storage-path", type=Path, default=Path.cwd())
    parser.add_argument("--minimum-free-gb", type=float, default=2)
    parser.add_argument("--obd-device")
    parser.add_argument("--can-interface")
    parser.add_argument("--gps-device")
    parser.add_argument("--access-database")
    parser.add_argument("--recording-database")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = run(args)
    body = json.dumps(result, indent=2)
    if args.output:
        if args.output.exists():parser.error("Output already exists")
        args.output.write_text(body+"\n")
    print(body)


if __name__ == "__main__":
    main()
