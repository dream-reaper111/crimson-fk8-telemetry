#!/usr/bin/env python3
"""Persist a local gpsd stream or an offline NMEA fixture in SQLite."""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gps_store import GPSStore
from gps_track import gpsd_snapshot, parse_nmea


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("--vehicle", default="fk8-2017-2019")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--nmea-file", type=Path)
    source.add_argument("--gpsd", action="store_true")
    parser.add_argument("--seconds", type=int, default=60)
    args = parser.parse_args()
    if not 1 <= args.seconds <= 86400:
        parser.error("seconds must be 1–86400")
    store = GPSStore(args.database)
    try:
        identifier = store.start(args.vehicle, label="gpsd" if args.gpsd else "Imported NMEA")
        accepted = 0
        if args.nmea_file:
            base = time.time()
            for index, line in enumerate(args.nmea_file.read_text(encoding="ascii").splitlines()):
                fix = parse_nmea(line, timestamp=base+index)
                if fix:
                    fix["source"] = "IMPORTED"
                    accepted += bool(store.append(identifier, fix))
        else:
            end = time.monotonic()+args.seconds
            while time.monotonic() < end:
                fix = gpsd_snapshot()
                if fix:
                    accepted += bool(store.append(identifier, fix))
                time.sleep(1)
        print(json.dumps({"route_id": identifier, "accepted_points": accepted,
                          "source": "GPSD_MEASURED" if args.gpsd else "IMPORTED"}))
    finally:
        store.close()


if __name__ == "__main__":
    main()
