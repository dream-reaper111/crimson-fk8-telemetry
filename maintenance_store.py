"""Local multi-vehicle maintenance records; no automatic fault diagnosis."""
import sqlite3
import time
import datetime
import hashlib
import json
from pathlib import Path

SERVICE_TYPES = {"engine_oil", "transmission_fluid", "brake_fluid", "coolant",
                 "spark_plugs", "tires", "brake_pads", "brake_rotors", "clutch",
                 "battery", "air_filter", "turbo_inspection", "other"}


class MaintenanceStore:
    def __init__(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, timeout=10)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS vehicles (
                id TEXT PRIMARY KEY, description TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS service_intervals (
                vehicle_id TEXT NOT NULL REFERENCES vehicles(id), kind TEXT NOT NULL,
                miles INTEGER, days INTEGER, PRIMARY KEY(vehicle_id,kind));
            CREATE TABLE IF NOT EXISTS services (
                id INTEGER PRIMARY KEY, vehicle_id TEXT NOT NULL REFERENCES vehicles(id),
                kind TEXT NOT NULL, serviced_at REAL NOT NULL, odometer_mi INTEGER,
                cost_cents INTEGER NOT NULL DEFAULT 0, notes TEXT NOT NULL DEFAULT '',
                part TEXT NOT NULL DEFAULT '');
            CREATE INDEX IF NOT EXISTS service_vehicle_date ON services(vehicle_id,serviced_at);
            CREATE TABLE IF NOT EXISTS receipts (
                id INTEGER PRIMARY KEY, service_id INTEGER NOT NULL REFERENCES services(id),
                name TEXT NOT NULL, mime TEXT NOT NULL, content BLOB NOT NULL);
            CREATE TABLE IF NOT EXISTS modifications (
                id INTEGER PRIMARY KEY, vehicle_id TEXT NOT NULL REFERENCES vehicles(id),
                installed_at REAL NOT NULL, description TEXT NOT NULL, part TEXT NOT NULL DEFAULT '');
            CREATE TABLE IF NOT EXISTS browser_imports (
                fingerprint TEXT PRIMARY KEY, vehicle_id TEXT NOT NULL REFERENCES vehicles(id),
                service_id INTEGER NOT NULL REFERENCES services(id), imported_at REAL NOT NULL);
        """)
        self.db.commit()

    def close(self):
        self.db.close()

    def vehicle(self, identifier, description):
        if not identifier or len(identifier) > 64 or not description or len(description) > 200:
            raise ValueError("Invalid vehicle")
        with self.db:
            self.db.execute("INSERT INTO vehicles(id,description) VALUES(?,?)", (identifier, description))

    def interval(self, vehicle_id, kind, miles=None, days=None):
        if kind not in SERVICE_TYPES or (miles is None and days is None) or (miles is not None and miles <= 0) or (days is not None and days <= 0):
            raise ValueError("Invalid service interval")
        with self.db:
            self.db.execute("INSERT INTO service_intervals(vehicle_id,kind,miles,days) VALUES(?,?,?,?) "
                            "ON CONFLICT(vehicle_id,kind) DO UPDATE SET miles=excluded.miles,days=excluded.days",
                            (vehicle_id, kind, miles, days))

    def service(self, vehicle_id, kind, serviced_at, odometer_mi=None, cost_cents=0, notes="", part=""):
        if (kind not in SERVICE_TYPES or not 0 < serviced_at <= time.time() + 86400
                or odometer_mi is not None and not 0 <= odometer_mi <= 10_000_000
                or not 0 <= cost_cents <= 100_000_000):
            raise ValueError("Invalid service record")
        with self.db:
            cur = self.db.execute("INSERT INTO services(vehicle_id,kind,serviced_at,odometer_mi,cost_cents,notes,part) "
                                  "VALUES(?,?,?,?,?,?,?)", (vehicle_id, kind, serviced_at,
                                  odometer_mi, cost_cents, str(notes)[:2000], str(part)[:200]))
        return cur.lastrowid

    def receipt(self, service_id, name, mime, content):
        if (not isinstance(content, bytes) or len(content) > 10_000_000 or not content
                or mime not in {"application/pdf", "image/jpeg", "image/png", "image/webp"}):
            raise ValueError("Unsupported receipt")
        safe_name = Path(name).name[:120]
        with self.db:
            self.db.execute("INSERT INTO receipts(service_id,name,mime,content) VALUES(?,?,?,?)",
                            (service_id, safe_name, mime, content))

    def modification(self, vehicle_id, installed_at, description, part=""):
        if not description or not 0 < installed_at <= time.time() + 86400:
            raise ValueError("Invalid modification")
        with self.db:
            self.db.execute("INSERT INTO modifications(vehicle_id,installed_at,description,part) VALUES(?,?,?,?)",
                            (vehicle_id, installed_at, description[:500], part[:200]))

    def history(self, vehicle_id):
        return [dict(zip(("id", "kind", "serviced_at", "odometer_mi", "cost_cents", "notes", "part"), row))
                for row in self.db.execute("SELECT id,kind,serviced_at,odometer_mi,cost_cents,notes,part "
                                           "FROM services WHERE vehicle_id=? ORDER BY serviced_at DESC,id DESC", (vehicle_id,))]

    def reminders(self, vehicle_id, current_miles=None, now=None):
        now = time.time() if now is None else now
        result = []
        for kind, miles, days in self.db.execute("SELECT kind,miles,days FROM service_intervals WHERE vehicle_id=?", (vehicle_id,)):
            last = self.db.execute("SELECT serviced_at,odometer_mi FROM services WHERE vehicle_id=? AND kind=? "
                                   "ORDER BY serviced_at DESC,id DESC LIMIT 1", (vehicle_id, kind)).fetchone()
            if last is None:
                result.append({"kind": kind, "status": "NO_HISTORY", "due_miles": None, "due_at": None})
                continue
            due_miles = last[1] + miles if miles is not None and last[1] is not None else None
            due_at = last[0] + days * 86400 if days is not None else None
            due = ((due_miles is not None and current_miles is not None and current_miles >= due_miles)
                   or (due_at is not None and now >= due_at))
            result.append({"kind": kind, "status": "DUE" if due else "SCHEDULED",
                           "due_miles": due_miles, "due_at": due_at})
        return result

    def integrity(self):
        return self.db.execute("PRAGMA integrity_check").fetchone()[0]

    def import_browser_journal(self, vehicle_id, content):
        """Import V7 browser export without altering the original JSON file."""
        document = json.loads(content)
        if document.get("schema") != "fk8-service-v1" or not isinstance(document.get("entries"), list):
            raise ValueError("Expected fk8-service-v1 export")
        if len(document["entries"]) > 200:
            raise ValueError("Journal exceeds V7 limit")
        entries = []
        for row in document["entries"]:
            if not isinstance(row, dict) or not isinstance(row.get("note"), str) or not row["note"].strip():
                raise ValueError("Invalid journal note")
            date = datetime.date.fromisoformat(row["date"])
            miles = row["mi"]
            due = row.get("due")
            if (type(miles) not in (int, float) or not 0 <= miles <= 1_000_000
                    or due is not None and (type(due) not in (int, float) or not miles <= due <= 1_000_000)):
                raise ValueError("Invalid journal mileage")
            stamp = datetime.datetime.combine(date, datetime.time(), datetime.timezone.utc).timestamp()
            note = row["note"].strip()[:120]
            canonical = json.dumps([vehicle_id, date.isoformat(), miles, note, due], separators=(",", ":"))
            fingerprint = hashlib.sha256(canonical.encode()).hexdigest()
            entries.append((fingerprint, stamp, round(miles), note, due))
        inserted = 0
        with self.db:
            if not self.db.execute("SELECT 1 FROM vehicles WHERE id=?", (vehicle_id,)).fetchone():
                raise ValueError("Vehicle must exist before import")
            for fingerprint, stamp, miles, note, due in entries:
                if self.db.execute("SELECT 1 FROM browser_imports WHERE fingerprint=?", (fingerprint,)).fetchone():
                    continue
                detail = f"Browser journal: {note}" + (f"; original due at {due:g} mi" if due is not None else "")
                cur = self.db.execute("INSERT INTO services(vehicle_id,kind,serviced_at,odometer_mi,notes) VALUES(?,?,?,?,?)",
                                      (vehicle_id, "other", stamp, miles, detail))
                self.db.execute("INSERT INTO browser_imports VALUES(?,?,?,?)",
                                (fingerprint, vehicle_id, cur.lastrowid, time.time()))
                inserted += 1
        return {"inserted": inserted, "duplicates": len(entries)-inserted}
