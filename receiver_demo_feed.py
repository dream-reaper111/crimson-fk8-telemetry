#!/usr/bin/env python3
"""Bench-test the local receiver bridge. Generates TEST data only; no RF sensing."""
import argparse
import json
import os
import tempfile
import time
from pathlib import Path
from receiver import PROFILES

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--path", required=True, type=Path)
    parser.add_argument("--profile", choices=sorted(PROFILES), default="cobra480i")
    args = parser.parse_args()
    if not args.path.parent.is_dir():
        parser.error("parent directory must exist")
    start = time.monotonic()
    print("TEST feed only. Stop with Ctrl+C.", flush=True)
    try:
        while True:
            phase = (time.monotonic() - start) % 20
            reports = []
            if 2 <= phase < 6:
                reports = [{"band":"K","strength":0.45,"direction":"UNKNOWN"}]
            elif 8 <= phase < 12:
                reports = [{"band":"KA","strength":0.8,"direction":"UNKNOWN"}]
            elif 15 <= phase < 17:
                reports = [{"band":"LASER","strength":None,"direction":"UNKNOWN"}]
            item = {"schema":1,"profile":args.profile,"source":"TEST","timestamp":time.time(),"reports":reports}
            with tempfile.NamedTemporaryFile(mode="w", dir=args.path.parent, delete=False) as f:
                json.dump(item,f)
                name=f.name
            os.replace(name,args.path)
            time.sleep(.5)
    except KeyboardInterrupt:
        print("Test stopped. File expires after three seconds.", flush=True)

if __name__ == "__main__":
    main()
