#!/usr/bin/env python3
"""Real wall-clock synthetic recorder soak; never a vehicle hardware test."""
import argparse
import json
import os
import resource
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from server import Telemetry
from session_store import SessionStore


def run(hours, interval, database, log):
    if hours <= 0 or interval <= 0:
        raise ValueError("Positive duration and interval required")
    store = SessionStore(database)
    sid = store.start(target_hz=min(5,1/interval))
    telemetry = Telemetry("mock")
    telemetry.state = "CONNECTED"
    telemetry.supported = {"rpm", "coolant", "voltage"}
    start_wall = time.time();start_mono = time.monotonic();start_cpu = time.process_time()
    target = start_mono+hours*3600
    count = dropped = 0
    next_sample = start_mono
    next_report = start_mono
    try:
        with open(log, "x", encoding="utf-8") as out:
            while time.monotonic() < target:
                now = time.monotonic()
                if now < next_sample:
                    time.sleep(min(.2,next_sample-now))
                    continue
                if now-next_sample > interval:
                    dropped += int((now-next_sample)/interval)
                stamp = time.time()
                telemetry.values = {"rpm": (3000+int(count%200),stamp),
                                    "coolant": (190+int(count%4),stamp),
                                    "voltage": (14.0,stamp)}
                store.append(sid,telemetry.snapshot(stamp),captured_at=stamp)
                count += 1
                next_sample += interval
                if now >= next_report:
                    elapsed = max(.001,now-start_mono)
                    report={"wall_time":stamp,"elapsed_seconds":elapsed,"samples":count,"dropped_slots":dropped,
                            "cpu_percent_one_core":100*(time.process_time()-start_cpu)/elapsed,
                            "max_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                            "database_bytes":os.path.getsize(database),"integrity":store.integrity(),
                            "source":"SYNTHETIC_TEST"}
                    out.write(json.dumps(report)+"\n");out.flush()
                    next_report=now+60
            store.finish(sid)
            out.write(json.dumps({"finished":True,"wall_elapsed_seconds":time.time()-start_wall,
                                  "samples":count,"dropped_slots":dropped,"integrity":store.integrity(),
                                  "source":"SYNTHETIC_TEST"})+"\n")
    finally:
        store.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hours",type=float,default=6)
    parser.add_argument("--interval",type=float,default=1)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--log",type=Path,required=True)
    args=parser.parse_args()
    if args.database.exists() or args.log.exists():parser.error("Use new database and log paths")
    run(args.hours,args.interval,args.database,args.log)


if __name__=="__main__":main()
