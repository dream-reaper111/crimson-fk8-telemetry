#!/usr/bin/env python3
"""Inspect and export local SQLite sessions without a web listener."""
import argparse
import csv
import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from session_store import SessionStore


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("database", type=Path)
    p.add_argument("--session", help="Session ID; omit to list sessions")
    p.add_argument("--format", choices=("json", "jsonl", "csv", "sqlite"), default="jsonl")
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    if not args.database.is_file():
        p.error("database does not exist")
    store = SessionStore(args.database)
    try:
        if not args.session:
            print(json.dumps(store.sessions(), indent=2))
            return
        if args.session not in {s["id"] for s in store.sessions()}:
            p.error("unknown session ID")
        if args.output is None:
            p.error("--output is required with --session")
        with args.output.open("x", encoding="utf-8", newline="") as out:
            if args.format == "sqlite":
                out.close()
                with sqlite3.connect(args.output) as dest:
                    store.db.backup(dest)
            elif args.format == "json":
                json.dump({"session": args.session, "samples": list(store.samples(args.session)),
                           "stats": store.stats(args.session)}, out, allow_nan=False)
            elif args.format == "jsonl":
                for row in store.samples(args.session):
                    out.write(json.dumps(row, allow_nan=False) + "\n")
            else:
                writer = csv.writer(out)
                writer.writerow(("captured_at", "vehicle_timestamp", "status", "channel", "value", "quality", "age_seconds"))
                for row in store.samples(args.session):
                    v = row["vehicle"]
                    for key, value in v.get("fields", {}).items():
                        writer.writerow((row["captured_at"], v.get("timestamp"), v.get("status"),
                                         key, value, v.get("quality", {}).get(key), v.get("ages", {}).get(key)))
    finally:
        store.close()


if __name__ == "__main__":
    main()
