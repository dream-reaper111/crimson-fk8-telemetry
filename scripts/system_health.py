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


def cpu_counters():
    line = (read("/proc/stat") or "").splitlines()
    if not line or not line[0].startswith("cpu "):
        return None
    values = [int(x) for x in line[0].split()[1:]]
    return sum(values), values[3] + values[4]


def cpu_utilization(delay=0.1):
    first = cpu_counters()
    time.sleep(delay)
    second = cpu_counters()
    if not first or not second or second[0] <= first[0]:
        return None
    return round(100 * (1 - (second[1] - first[1]) / (second[0] - first[0])), 1)


def throttle_flags(raw):
    try:
        value = int(raw.split("=", 1)[1], 16)
    except (AttributeError, IndexError, ValueError):
        return None
    return {"undervoltage_now": bool(value & 1), "frequency_capped_now": bool(value & 2),
            "throttled_now": bool(value & 4), "undervoltage_occurred": bool(value & (1 << 16)),
            "throttled_occurred": bool(value & (1 << 18))}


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
        "cpu_utilization_percent": cpu_utilization(),
        "cpu_temperature_c": round(int(temp) / 1000, 2) if temp and temp.isdigit() else None,
        "memory_total_bytes": meminfo.get("MemTotal"),
        "memory_available_bytes": meminfo.get("MemAvailable"),
        "storage_total_bytes": disk.total, "storage_free_bytes": disk.free,
        "pi_throttle_raw": throttle,
        "pi_throttle_flags": throttle_flags(throttle),
        "bluetooth_state": command("bluetoothctl", "show"),
        "wifi_state": wifi,
        "usb_devices": usb.splitlines() if usb else None,
    }


if __name__ == "__main__":
    print(json.dumps(snapshot(), indent=2))
