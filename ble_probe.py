#!/usr/bin/env python3
"""Optional BLE advertisement discovery (no pairing, GATT reads, or alert decoding)."""
import argparse
import asyncio
import json

async def discover(args):
    try:
        from bleak import BleakScanner
    except ImportError:
        raise SystemExit("Install requirements-ble.txt in a virtual environment first.")
    try:
        devices = await BleakScanner.discover(timeout=args.seconds, return_adv=True)
    except Exception as exc:
        raise SystemExit(f"BLE scan unavailable: {exc}")
    matches = []
    for device, advertisement in devices.values():
        name = advertisement.local_name or device.name or ""
        if not any(term.casefold() in name.casefold() for term in args.match):
            continue
        matches.append({"name": name, "service_uuids": list(advertisement.service_uuids)})
    print(json.dumps(matches, indent=2))
    print("Advertisement names/services only. No matches do not prove incompatibility. No alerts decoded.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--match", action="append", required=True, help="Device name substring (repeatable)")
    parser.add_argument("--seconds", type=float, default=10)
    args = parser.parse_args()
    if not 1 <= args.seconds <= 30 or any(not s.strip() for s in args.match):
        parser.error("Choose 1–30 seconds and nonempty device name filters.")
    asyncio.run(discover(args))
