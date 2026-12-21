#!/usr/bin/env python3
"""Read-only background JSONL logger for the local FK8 bridge (no vehicle commands)."""
import argparse
import json
import time
from pathlib import Path
from urllib.request import urlopen, ProxyHandler, build_opener

MAX_PAYLOAD = 256 * 1024
OPENER = build_opener(ProxyHandler({}))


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
    parser.add_argument("--output", type=Path, required=True, help="New .jsonl file; never overwritten")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--rate", type=int, choices=(1, 2, 5), default=1)
    parser.add_argument("--seconds", type=int, default=1800)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535 or not 1 <= args.seconds <= 1800:
        parser.error("port 1–65535, duration 1–1800 seconds")
    if args.output.suffix.lower() != ".jsonl":
        parser.error("choose a .jsonl output")
    try:
        with args.output.open("x", encoding="utf-8") as log:
            origin = time.monotonic()
            log.write(json.dumps({"schema":"fk8-bridge-log-v1","type":"header","created_at":time.time(),"target_hz":args.rate})+"\n")
            log.flush()
            print("Read-only background logger started; Ctrl+C to stop.", flush=True)
            count = 0
            try:
                while time.monotonic() - origin < args.seconds and count < 9000:
                    start = time.monotonic()
                    vehicle = snapshot(args.port, "telemetry", "vehicle")
                    receiver = snapshot(args.port, "receiver", "receiver")
                    hondata = snapshot(args.port, "hondata", "hondata")
                    row = {"type":"snapshot","elapsed_seconds":start-origin,"captured_at":time.time(),
                           "vehicle":vehicle,"receiver":receiver,"hondata":hondata}
                    log.write(json.dumps(row, allow_nan=False)+"\n")
                    log.flush()
                    count += 1
                    time.sleep(max(0, min(1 / args.rate - (time.monotonic()-start), args.seconds-(time.monotonic()-origin))))
            except KeyboardInterrupt:
                pass
            print(f"Saved {count} snapshots to {args.output}", flush=True)
    except FileExistsError:
        parser.exit(1, "Output already exists; choose a new filename.\n")

if __name__ == "__main__":
    main()
