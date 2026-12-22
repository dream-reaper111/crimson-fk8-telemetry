#!/usr/bin/env python3
"""Verified SQLite backup or restore to a new destination; never overwrite."""
import argparse
import sqlite3
from pathlib import Path


def backup(source, destination):
    source, destination = Path(source), Path(destination)
    if not source.is_file() or destination.exists():
        raise ValueError("Source must exist and destination must be new")
    with sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True) as origin:
        if origin.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ValueError("Source database integrity check failed")
        with destination.open("xb"):
            pass
        try:
            with sqlite3.connect(destination) as target:
                origin.backup(target)
                if target.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                    raise ValueError("Backup integrity check failed")
        except Exception:
            destination.unlink(missing_ok=True)
            raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("backup", "restore"))
    p.add_argument("source", type=Path)
    p.add_argument("destination", type=Path)
    args = p.parse_args()
    backup(args.source, args.destination)
    print(f"Verified {args.action}: {args.destination}")


if __name__ == "__main__":
    main()
