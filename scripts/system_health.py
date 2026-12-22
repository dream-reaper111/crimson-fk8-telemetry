#!/usr/bin/env python3
"""Read-only health snapshot of the local Linux host."""
import json
import os
import shutil
import subprocess
import time
from pathlib import Path


def read(path):
    try:
        return Path(path).read_text().strip()
    except OSError:
        return None


def command(*args):
    try:
        return subprocess.check_output(args, text=True, stderr=subprocess.DEVNULL, timeout=2).strip()
    except (OSError, subprocess.SubprocessError):
        return None


def snapshot():
    disk = shutil.disk_usage(Path.home())
    mem = read("/proc/meminfo") or ""
    meminfo = {}
    for line in mem.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0].endswith(":"):
            meminfo[parts[0][:-1]] = int(parts[1]) * 1024
    temp = read("/sys/class/thermal/thermal_zone0/temp")
    throttle = command("vcgencmd", "get_throttled")
    usb = command("lsusb")
    wifi = command("nmcli", "-t", "-f", "GENERAL.STATE,GENERAL.CONNECTION", "device", "show", "wlan0")
    return {
        "timestamp": time.time(), "hostname": os.uname().nodename,
        "cpu_load_1m": os.getloadavg()[0], "cpu_count": os.cpu_count(),
        "cpu_temperature_c": round(int(temp) / 1000, 2) if temp and temp.isdigit() else None,
        "memory_total_bytes": meminfo.get("MemTotal"),
        "memory_available_bytes": meminfo.get("MemAvailable"),
        "storage_total_bytes": disk.total, "storage_free_bytes": disk.free,
        "pi_throttle_raw": throttle,
        "bluetooth_state": command("bluetoothctl", "show"),
        "wifi_state": wifi,
        "usb_devices": usb.splitlines() if usb else None,
    }


if __name__ == "__main__":
    print(json.dumps(snapshot(), indent=2))
