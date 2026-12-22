"""Local SQLite recording for bridge snapshots. No vehicle commands are issued here."""
import json
import math
import sqlite3
import time
import uuid
from pathlib import Path


class SessionStore:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path, timeout=10)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY, started_at REAL NOT NULL, ended_at REAL,
                source TEXT NOT NULL, target_hz REAL NOT NULL,
                note TEXT NOT NULL DEFAULT '', tags TEXT NOT NULL DEFAULT '[]');
            CREATE TABLE IF NOT EXISTS samples (
                id INTEGER PRIMARY KEY, session_id TEXT NOT NULL REFERENCES sessions(id),
                captured_at REAL NOT NULL, vehicle_timestamp REAL,
                payload TEXT NOT NULL);
            CREATE INDEX IF NOT EXISTS samples_session_time
                ON samples(session_id,captured_at);
            CREATE TABLE IF NOT EXISTS bookmarks (
                id INTEGER PRIMARY KEY, session_id TEXT NOT NULL REFERENCES sessions(id),
                created_at REAL NOT NULL, note TEXT NOT NULL);
        """)
        self.db.commit()

    def close(self):
        self.db.close()

    def start(self, source="OBD", target_hz=1):
        if source != "OBD" or not 0 < target_hz <= 5:
            raise ValueError("Only the OBD bridge at 0–5 Hz is accepted")
        session_id = uuid.uuid4().hex
        with self.db:
            self.db.execute("INSERT INTO sessions(id,started_at,source,target_hz) VALUES(?,?,?,?)",
                            (session_id, time.time(), source, target_hz))
        return session_id

    def append(self, session_id, vehicle, receiver=None, hondata=None, captured_at=None):
        if vehicle.get("source") != "OBD" or vehicle.get("schema") != 1:
            raise ValueError("Expected a normalized OBD bridge snapshot")
        payload = {"vehicle": vehicle, "receiver": receiver, "hondata": hondata}
        row = json.dumps(payload, allow_nan=False, separators=(",", ":"))
        with self.db:
            self.db.execute("INSERT INTO samples(session_id,captured_at,vehicle_timestamp,payload) VALUES(?,?,?,?)",
                            (session_id, time.time() if captured_at is None else captured_at,
                             vehicle.get("timestamp"), row))

    def bookmark(self, session_id, note):
        with self.db:
            self.db.execute("INSERT INTO bookmarks(session_id,created_at,note) VALUES(?,?,?)",
                            (session_id, time.time(), str(note)[:500]))

    def finish(self, session_id):
        with self.db:
            self.db.execute("UPDATE sessions SET ended_at=? WHERE id=?", (time.time(), session_id))

    def sessions(self):
        return [dict(zip(("id", "started_at", "ended_at", "source", "target_hz", "samples"), row))
                for row in self.db.execute("""SELECT s.id,s.started_at,s.ended_at,s.source,s.target_hz,
                    COUNT(p.id) FROM sessions s LEFT JOIN samples p ON p.session_id=s.id
                    GROUP BY s.id ORDER BY s.started_at DESC""")]

    def samples(self, session_id):
        for captured_at, payload in self.db.execute(
                "SELECT captured_at,payload FROM samples WHERE session_id=? ORDER BY id", (session_id,)):
            yield {"captured_at": captured_at, **json.loads(payload)}

    def stats(self, session_id):
        series = {}
        count = 0
        for row in self.samples(session_id):
            count += 1
            vehicle = row["vehicle"]
            for key, value in vehicle.get("fields", {}).items():
                if (vehicle.get("quality", {}).get(key) not in {"MEASURED", "DERIVED"}
                        or not isinstance(value, (int, float)) or not math.isfinite(value)):
                    continue
                # Only independent sensor timestamps contribute to a summary.
                age = vehicle.get("ages", {}).get(key)
                observed = vehicle.get("timestamp")
                if age is None or observed is None:
                    continue
                identity = round(observed - age, 3)
                item = series.setdefault(key, {})
                item[identity] = value
        return {"snapshots": count, "channels": {key: {
            "measurements": len(values), "min": min(values.values()),
            "max": max(values.values()), "average": sum(values.values()) / len(values)
        } for key, values in series.items() if values}}

    def integrity(self):
        return self.db.execute("PRAGMA integrity_check").fetchone()[0]

    def prune(self, before):
        """Delete only closed sessions older than a caller-supplied cutoff."""
        with self.db:
            ids = [row[0] for row in self.db.execute(
                "SELECT id FROM sessions WHERE ended_at IS NOT NULL AND ended_at<?", (before,))]
            for session_id in ids:
                self.db.execute("DELETE FROM bookmarks WHERE session_id=?", (session_id,))
                self.db.execute("DELETE FROM samples WHERE session_id=?", (session_id,))
                self.db.execute("DELETE FROM sessions WHERE id=?", (session_id,))
        return len(ids)
