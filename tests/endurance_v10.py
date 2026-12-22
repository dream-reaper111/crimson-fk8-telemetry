#!/usr/bin/env python3
"""Accelerated six-hour timeline stress test; no real ECU or elapsed six-hour run."""
import json
import resource
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from session_store import SessionStore


def main():
    with tempfile.TemporaryDirectory() as temp:
        store = SessionStore(Path(temp) / "endurance.sqlite")
        session = store.start(target_hz=1)
        started = time.perf_counter()
        base = time.time()
        for i in range(2160):  # one explicitly synthetic offline snapshot / 10 virtual seconds
            stamp = base + 10 * i
            store.append(session, {"schema": 1, "source": "OBD", "status": "BENCH_OFFLINE",
                "timestamp": stamp, "fields": {"rpm": None, "speed": None},
                "quality": {"rpm": "OFFLINE", "speed": "OFFLINE"}, "ages": {}}, captured_at=stamp)
        store.finish(session)
        result = {"virtual_hours": 6, "snapshots": store.stats(session)["snapshots"],
                  "elapsed_seconds": round(time.perf_counter() - started, 3),
                  "integrity": store.integrity(), "max_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                  "simulated_measurements": 0}
        store.close()
        print(json.dumps(result))


if __name__ == "__main__":
    main()
