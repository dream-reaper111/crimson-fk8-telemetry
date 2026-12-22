#!/usr/bin/env python3
"""Preview or apply local recording retention to closed sessions only."""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from session_store import SessionStore


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("database", type=Path)
    p.add_argument("--days", type=int, required=True)
    p.add_argument("--apply", action="store_true")
    args = p.parse_args()
    if not args.database.is_file() or not 1 <= args.days <= 3650:
        p.error("existing database and retention of 1–3650 days required")
    store = SessionStore(args.database)
    try:
        cutoff = time.time() - args.days * 86400
        eligible = [row for row in store.sessions() if row["ended_at"] is not None and row["ended_at"] < cutoff]
        if args.apply:
            print(f"Removed {store.prune(cutoff)} closed sessions")
        else:
            print(f"Dry run: {len(eligible)} closed sessions eligible; pass --apply to remove")
    finally:
        store.close()


if __name__ == "__main__":
    main()
