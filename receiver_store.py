"""Timestamped local history for authorized external receiver reports."""
import sqlite3
import time
import math
from pathlib import Path

from receiver import BANDS, DIRECTIONS


class ReceiverStore:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path, timeout=10)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS alerts(id INTEGER PRIMARY KEY, timestamp REAL NOT NULL,
                profile TEXT NOT NULL, source TEXT NOT NULL, band TEXT NOT NULL,
                strength REAL, direction TEXT NOT NULL,
                UNIQUE(timestamp,profile,source,band,direction));
            CREATE INDEX IF NOT EXISTS alert_time ON alerts(timestamp);
        """)
        self.db.commit()

    def close(self): self.db.close()

    def capture(self, snapshot):
        status = snapshot.get("status")
        if status not in {"EXTERNAL_FEED", "TEST_FEED"}:
            return 0
        if snapshot.get("source") not in {"EXTERNAL", "TEST"}:
            raise ValueError("Invalid receiver provenance")
        stamp = snapshot.get("timestamp")
        if type(stamp) not in (int, float) or stamp > time.time()+1:
            raise ValueError("Invalid receiver timestamp")
        rows = []
        for report in snapshot.get("reports", []):
            if report.get("band") not in BANDS or report.get("direction") not in DIRECTIONS:
                raise ValueError("Invalid receiver event")
            strength = report.get("strength")
            if strength is not None and (type(strength) not in (int,float) or not math.isfinite(strength) or not 0 <= strength <= 1):
                raise ValueError("Invalid receiver strength")
            rows.append((stamp, snapshot.get("profile"), snapshot["source"],
                         report["band"], strength, report["direction"]))
        before = self.db.total_changes
        with self.db:
            self.db.executemany("INSERT OR IGNORE INTO alerts(timestamp,profile,source,band,strength,direction) VALUES(?,?,?,?,?,?)", rows)
        return self.db.total_changes-before

    def events(self, *, since=0, limit=1000):
        if not 1 <= limit <= 10000: raise ValueError("Invalid event limit")
        return [dict(zip(("timestamp", "profile", "source", "band", "strength", "direction"), row))
                for row in self.db.execute("SELECT timestamp,profile,source,band,strength,direction FROM alerts "
                                           "WHERE timestamp>=? ORDER BY timestamp LIMIT ?", (since, limit))]

    def integrity(self): return self.db.execute("PRAGMA integrity_check").fetchone()[0]
