#!/usr/bin/env python3
"""Read-only background JSONL logger for the local FK8 bridge (no vehicle commands)."""
import argparse
import json
import time
from pathlib import Path
from urllib.request import urlopen, ProxyHandler, build_opener
from session_store import SessionStore

MAX_PAYLOAD = 256 * 1024
OPENER = build_opener(ProxyHandler({}))


def database_bytes(path):
    """Include WAL and shared-memory files when enforcing a recording budget."""
    return sum(p.stat().st_size for p in (path, Path(str(path) + "-wal"),
                                          Path(str(path) + "-shm")) if p.exists())


def snapshot(port, endpoint, kind):
    """Only query fixed loopback read-only endpoints; record explicit errors."""
    try:
        with OPENER.open(f"http://127.0.0.1:{port}/api/{endpoint}", timeout=2) as response:
            payload = response.read(MAX_PAYLOAD + 1)
        if len(payload) > MAX_PAYLOAD:
            raise ValueError("oversized snapshot")
        item = json.loads(payload)
        if not isinstance(item, dict) or item.get("schema") != 1:
            raise ValueError("invalid schema")
        if kind == "vehicle" and item.get("source") != "OBD":
            raise ValueError("not OBD source")
        if kind == "hondata" and item.get("status") not in {"EXTERNAL_FEED","TEST_FEED","NOT_CONFIGURED","NO_FEED","STALE","INVALID"}:
            raise ValueError("unknown Hondata status")
        if kind == "receiver" and item.get("status") not in {
            "EXTERNAL_FEED", "TEST_FEED", "NOT_CONFIGURED", "NO_FEED", "STALE", "INVALID_FEED"
        }:
            raise ValueError("unknown receiver status")
        # Preserve exactly what the local server reports; not an authenticity claim.
        return item
    except (OSError, ValueError, TypeError) as exc:
        return {"schema": 1, "status": "LOGGER_UNAVAILABLE", "error": type(exc).__name__}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    destination = parser.add_mutually_exclusive_group(required=True)
    destination.add_argument("--output", type=Path, help="New legacy .jsonl file; never overwritten")
    destination.add_argument("--database", type=Path, help="Persistent SQLite database")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--rate", type=int, choices=(1, 2, 5), default=1)
    parser.add_argument("--seconds", type=int, help="Duration; omit for continuous SQLite recording")
    parser.add_argument("--max-mib", type=int, default=1024, help="Stop SQLite recording at this database size")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535 or (args.seconds is not None and args.seconds < 1):
        parser.error("port 1–65535, duration at least 1 second")
    if args.output and (args.seconds or 1800) > 1800:
        parser.error("legacy JSONL duration is at most 1800 seconds")
    if args.output and args.output.suffix.lower() != ".jsonl":
        parser.error("choose a .jsonl output")
    if args.database:
        if args.database.suffix.lower() not in {".sqlite", ".db"} or not 16 <= args.max_mib <= 1048576:
            parser.error("choose a .sqlite/.db path and a 16–1048576 MiB limit")
        store = SessionStore(args.database)
        session_id = store.start(target_hz=args.rate)
        origin = time.monotonic()
        count = 0
        print(f"SQLite session {session_id}; Ctrl+C to stop.", flush=True)
        try:
            while args.seconds is None or time.monotonic() - origin < args.seconds:
                start = time.monotonic()
                vehicle = snapshot(args.port, "telemetry", "vehicle")
                receiver = snapshot(args.port, "receiver", "receiver")
                hondata = snapshot(args.port, "hondata", "hondata")
                if vehicle.get("source") == "OBD":
                    store.append(session_id, vehicle, receiver, hondata)
                    count += 1
                if count and count % 50 == 0 and database_bytes(args.database) >= args.max_mib * 1048576:
                    print("Configured database size limit reached.", flush=True)
                    break
                time.sleep(max(0, 1 / args.rate - (time.monotonic() - start)))
        except KeyboardInterrupt:
            pass
        finally:
            store.finish(session_id)
            store.close()
        print(f"Saved {count} bridge snapshots to {args.database}", flush=True)
        return
    try:
        with args.output.open("x", encoding="utf-8") as log:
            origin = time.monotonic()
            log.write(json.dumps({"schema":"fk8-bridge-log-v1","type":"header","created_at":time.time(),"target_hz":args.rate})+"\n")
            log.flush()
            print("Read-only background logger started; Ctrl+C to stop.", flush=True)
            count = 0
            try:
                while time.monotonic() - origin < (args.seconds or 1800) and count < 9000:
                    start = time.monotonic()
                    vehicle = snapshot(args.port, "telemetry", "vehicle")
                    receiver = snapshot(args.port, "receiver", "receiver")
                    hondata = snapshot(args.port, "hondata", "hondata")
                    row = {"type":"snapshot","elapsed_seconds":start-origin,"captured_at":time.time(),
                           "vehicle":vehicle,"receiver":receiver,"hondata":hondata}
                    log.write(json.dumps(row, allow_nan=False)+"\n")
                    log.flush()
                    count += 1
                    time.sleep(max(0, min(1 / args.rate - (time.monotonic()-start), (args.seconds or 1800)-(time.monotonic()-origin))))
            except KeyboardInterrupt:
                pass
            print(f"Saved {count} snapshots to {args.output}", flush=True)
    except FileExistsError:
        parser.exit(1, "Output already exists; choose a new filename.\n")

if __name__ == "__main__":
    main()
