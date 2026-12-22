#!/usr/bin/env python3
"""Inspect only this application and its own Linux host; no network probing."""
import argparse
import hashlib
import importlib.metadata
import json
import os
import subprocess
from pathlib import Path


def verify_checksums(root):
    results = {}
    for line in (root / "SHA256SUMS").read_text().splitlines():
        if "  " not in line:
            continue
        expected, name = line.split("  ", 1)
        target = (root / name).resolve()
        if not target.is_relative_to(root.resolve()) or not target.is_file():
            results[name] = "MISSING_OR_INVALID"
        else:
            actual = hashlib.sha256(target.read_bytes()).hexdigest()
            results[name] = "OK" if actual == expected else "CHANGED"
    return results


def command(*args):
    try:
        return subprocess.check_output(args, text=True, stderr=subprocess.DEVNULL, timeout=3).splitlines()
    except (OSError, subprocess.SubprocessError):
        return None


def snapshot(root, access_db=None):
    root = Path(root)
    files = verify_checksums(root)
    dependencies = {}
    for name in ("websockets", "matplotlib", "obd", "bleak"):
        try:
            dependencies[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            dependencies[name] = None
    access = None
    if access_db and Path(access_db).is_file():
        import sqlite3
        with sqlite3.connect(Path(access_db).resolve().as_uri() + "?mode=ro", uri=True) as db:
            access = {"approved_clients": db.execute("SELECT COUNT(*) FROM clients WHERE revoked=0").fetchone()[0],
                      "failed_auth_events": db.execute("SELECT COUNT(*) FROM events WHERE kind='AUTH_FAILED'").fetchone()[0],
                      "file_mode": oct(os.stat(access_db).st_mode & 0o777)}
    return {"checksum_status": {"ok": sum(v == "OK" for v in files.values()),
                                "changed": [name for name, state in files.items() if state != "OK"]},
            "dependencies": dependencies, "listening_tcp_sockets": command("ss", "-ltn"),
            "application_services": command("systemctl", "--user", "--no-pager", "--plain",
                                            "list-units", "crimson-fk8*.service"),
            "wireless_access": access}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--access-db", type=Path)
    args = parser.parse_args()
    print(json.dumps(snapshot(args.root, args.access_db), indent=2))
