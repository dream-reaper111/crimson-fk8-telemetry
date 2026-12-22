"""Per-vehicle historical screening models from independent OBD measurements."""
import hashlib
import json
import math
import sqlite3
import statistics
import time
from pathlib import Path

MODEL_VERSION = "v11-statistical-1"
CHANNELS = ("coolant", "oil", "iat", "voltage", "stft", "ltft", "rpm", "boost")


def observations(rows, channel):
    """Return unique sensor timestamps; exclude derived, stale and simulated data."""
    values = {}
    for row in rows:
        vehicle = row.get("vehicle", {})
        if vehicle.get("source") != "OBD" or vehicle.get("state") not in (None, "CONNECTED"):
            continue
        if vehicle.get("quality", {}).get(channel) != "MEASURED":
            continue
        value = vehicle.get("fields", {}).get(channel)
        age = vehicle.get("ages", {}).get(channel)
        stamp = vehicle.get("timestamp")
        if (type(value) not in (int, float) or type(age) not in (int, float)
                or type(stamp) not in (int, float) or not all(map(math.isfinite, (value, age, stamp)))
                or not 0 <= age <= 5):
            continue
        values[round(stamp-age, 3)] = value
    return sorted(values.items())


def distribution(points):
    vals = sorted(x for _, x in points)
    if len(vals) < 20:
        return None
    def q(fraction):
        return vals[round(fraction * (len(vals) - 1))]
    return {"count": len(vals), "p05": q(.05), "p50": q(.5), "p95": q(.95),
            "mean": statistics.fmean(vals), "stdev": statistics.pstdev(vals),
            "first": points[0][0], "last": points[-1][0]}


class IntelligenceStore:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path, timeout=10)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS models(vehicle_id TEXT NOT NULL, version TEXT NOT NULL,
                trained_at REAL NOT NULL, session_ids TEXT NOT NULL, provenance_sha256 TEXT NOT NULL,
                channel TEXT NOT NULL, distribution TEXT NOT NULL,
                PRIMARY KEY(vehicle_id,version,channel));
        """)
        self.db.commit()

    def close(self):
        self.db.close()

    def train(self, vehicle_id, session_store, session_ids, channels=CHANNELS):
        if not vehicle_id or len(vehicle_id) > 64 or not session_ids:
            raise ValueError("Vehicle and source sessions required")
        available = {x["id"]: x for x in session_store.sessions()}
        if any(s not in available or available[s]["source"] != "OBD" for s in session_ids):
            raise ValueError("Only recorded OBD sessions may train a model")
        rows = [row for identifier in session_ids for row in session_store.samples(identifier)]
        learned = {channel: dist for channel in channels
                   if (dist := distribution(observations(rows, channel))) is not None}
        if not learned:
            raise ValueError("No channel has 20 independent measured observations")
        manifest = json.dumps({"vehicle": vehicle_id, "sessions": sorted(set(session_ids)),
                               "version": MODEL_VERSION}, sort_keys=True)
        digest = hashlib.sha256(manifest.encode()).hexdigest()
        with self.db:
            for channel, dist in learned.items():
                self.db.execute("INSERT OR REPLACE INTO models VALUES(?,?,?,?,?,?,?)",
                                (vehicle_id, MODEL_VERSION, time.time(), json.dumps(sorted(set(session_ids))),
                                 digest, channel, json.dumps(dist, allow_nan=False)))
        return learned

    def models(self, vehicle_id):
        return {channel: {**json.loads(dist), "model_version": version, "trained_at": trained,
                          "session_ids": json.loads(sessions), "provenance_sha256": digest}
                for channel, dist, version, trained, sessions, digest in self.db.execute(
                    "SELECT channel,distribution,version,trained_at,session_ids,provenance_sha256 "
                    "FROM models WHERE vehicle_id=? AND version=?", (vehicle_id, MODEL_VERSION))}

    def compare(self, vehicle_id, rows, *, min_duration=5):
        warnings = []
        for channel, baseline in self.models(vehicle_id).items():
            points = observations(rows, channel)
            if not points:
                continue
            spread = max(baseline["p95"]-baseline["p05"], baseline["stdev"]*2, .5)
            low, high = baseline["p05"]-.25*spread, baseline["p95"]+.25*spread
            run = []
            for stamp, value in points + [(float("inf"), None)]:
                outside = value is not None and (value < low or value > high)
                if outside:
                    if run and stamp-run[-1][0] > 3: run = []
                    run.append((stamp, value))
                elif run:
                    duration = run[-1][0]-run[0][0]
                    if duration >= min_duration:
                        warnings.append({"vehicle_id": vehicle_id, "signal": channel,
                                         "observed": run[-1][1], "expected_low": low, "expected_high": high,
                                         "duration_seconds": duration, "confidence": "MEDIUM" if baseline["count"] >= 100 else "LOW",
                                         "model_version": MODEL_VERSION, "provenance_sha256": baseline["provenance_sha256"],
                                         "recommendation": "Inspect the recorded trend and confirm with an independent measurement; this is not a mechanical diagnosis."})
                    run=[]
        return warnings

    def integrity(self):
        return self.db.execute("PRAGMA integrity_check").fetchone()[0]
