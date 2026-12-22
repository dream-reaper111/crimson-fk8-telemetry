#!/usr/bin/env python3
"""Record only fresh reports from a configured authorized external feed."""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from receiver import Receiver
from receiver_store import ReceiverStore


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feed", type=Path)
    parser.add_argument("database", type=Path)
    parser.add_argument("--seconds", type=int, default=60)
    args = parser.parse_args()
    if not 1 <= args.seconds <= 86400: parser.error("seconds must be 1–86400")
    receiver, store = Receiver(args.feed), ReceiverStore(args.database)
    accepted = 0
    try:
        end = time.monotonic()+args.seconds
        while time.monotonic() < end:
            accepted += store.capture(receiver.snapshot())
            time.sleep(1)
        print(json.dumps({"recorded_events": accepted, "integrity": store.integrity()}))
    finally:
        store.close()


if __name__ == "__main__":
    main()
