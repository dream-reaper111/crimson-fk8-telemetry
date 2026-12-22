"""Private SQLite GPS history. No network upload or map service."""
import json
import sqlite3
import time
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

from gps_track import Route


class GPSStore:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path, timeout=10)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS routes(id TEXT PRIMARY KEY, vehicle_id TEXT NOT NULL,
                started_at REAL NOT NULL, closed_course INTEGER NOT NULL, label TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS gps_points(route_id TEXT NOT NULL REFERENCES routes(id),
                timestamp REAL NOT NULL, lat REAL NOT NULL, lon REAL NOT NULL,
                altitude_m REAL, speed_mps REAL, accuracy_m REAL, source TEXT NOT NULL,
                PRIMARY KEY(route_id,timestamp));
            CREATE INDEX IF NOT EXISTS gps_route_time ON gps_points(route_id,timestamp);
        """)
        self.db.commit()

    def close(self):
        self.db.close()

    def start(self, vehicle_id, *, closed_course=False, label=""):
        if not vehicle_id or len(vehicle_id) > 64:
            raise ValueError("Invalid vehicle")
        identifier = uuid.uuid4().hex
        with self.db:
            self.db.execute("INSERT INTO routes VALUES(?,?,?,?,?)",
                            (identifier, vehicle_id, time.time(), int(closed_course), str(label)[:120]))
        return identifier

    def append(self, route_id, point):
        # Route.add validates coordinates, accuracy, chronology and finite time.
        last = self.db.execute("SELECT timestamp FROM gps_points WHERE route_id=? ORDER BY timestamp DESC LIMIT 1",
                               (route_id,)).fetchone()
        validator = Route()
        if last:
            validator.points.append({"timestamp": last[0]})
        if not validator.add(point):
            return False
        item = validator.points[-1]
        if item["source"] not in {"NMEA_MEASURED", "GPSD_MEASURED", "BROWSER_MEASURED", "IMPORTED", "SYNTHETIC_TEST"}:
            raise ValueError("GPS source must declare provenance")
        with self.db:
            self.db.execute("INSERT INTO gps_points VALUES(?,?,?,?,?,?,?,?)",
                            (route_id, item["timestamp"], item["lat"], item["lon"],
                             item["altitude_m"], item["speed_mps"], item["accuracy_m"], item["source"]))
        return True

    def route(self, route_id):
        row = self.db.execute("SELECT vehicle_id,closed_course,label FROM routes WHERE id=?", (route_id,)).fetchone()
        if row is None:
            raise KeyError(route_id)
        result = Route(closed_course=bool(row[1]))
        for values in self.db.execute("SELECT timestamp,lat,lon,altitude_m,speed_mps,accuracy_m,source "
                                      "FROM gps_points WHERE route_id=? ORDER BY timestamp", (route_id,)):
            result.add(dict(zip(("timestamp", "lat", "lon", "altitude_m", "speed_mps", "accuracy_m", "source"), values)))
        return result

    def list_routes(self, vehicle_id=None):
        query = "SELECT r.id,r.vehicle_id,r.started_at,r.closed_course,r.label,COUNT(p.timestamp) FROM routes r LEFT JOIN gps_points p ON p.route_id=r.id"
        args = ()
        if vehicle_id:
            query += " WHERE r.vehicle_id=?"
            args = (vehicle_id,)
        query += " GROUP BY r.id ORDER BY r.started_at DESC"
        return [dict(zip(("id", "vehicle_id", "started_at", "closed_course", "label", "points"), row))
                for row in self.db.execute(query, args)]

    def import_geojson(self, vehicle_id, content):
        if len(content) > 20_000_000:
            raise ValueError("GeoJSON too large")
        document = json.loads(content)
        if document.get("type") != "FeatureCollection" or len(document.get("features", [])) != 1:
            raise ValueError("Expected one GeoJSON route")
        geometry = document["features"][0].get("geometry", {})
        properties = document["features"][0].get("properties", {})
        coords = geometry.get("coordinates", [])
        if geometry.get("type") != "LineString" or not 1 <= len(coords) <= 100_000:
            raise ValueError("Invalid GeoJSON track")
        points = []
        stamps = properties.get("timestamps")
        accuracy = properties.get("accuracy_m")
        if stamps is not None and len(stamps) != len(coords):
            raise ValueError("GeoJSON timestamp count mismatch")
        if accuracy is not None and len(accuracy) != len(coords):
            raise ValueError("GeoJSON accuracy count mismatch")
        for index, item in enumerate(coords):
            if len(item) not in (2, 3):
                raise ValueError("Invalid GeoJSON coordinate")
            points.append({"lon": item[0], "lat": item[1],
                           "altitude_m": item[2] if len(item) == 3 else None,
                           "speed_mps": None, "accuracy_m": accuracy[index] if accuracy else None,
                           "timestamp": stamps[index] if stamps else float(index), "source": "IMPORTED"})
        return self._save_import(vehicle_id, "Imported GeoJSON", points)

    def import_gpx(self, vehicle_id, content):
        if len(content) > 20_000_000:
            raise ValueError("GPX too large")
        root = ET.fromstring(content)
        points = root.findall(".//{*}trkpt")
        if not 1 <= len(points) <= 100_000:
            raise ValueError("Invalid GPX track")
        imported = []
        for index, node in enumerate(points):
            elevation = node.find("{*}ele")
            when = node.find("{*}time")
            if when is not None:
                import datetime
                stamp = datetime.datetime.fromisoformat(when.text.replace("Z", "+00:00")).timestamp()
            else:
                stamp = float(index)
            imported.append({"lat": float(node.attrib["lat"]), "lon": float(node.attrib["lon"]),
                             "altitude_m": float(elevation.text) if elevation is not None else None,
                             "speed_mps": None, "accuracy_m": None,
                             "timestamp": stamp, "source": "IMPORTED"})
        return self._save_import(vehicle_id, "Imported GPX", imported)

    def _save_import(self, vehicle_id, label, points):
        validator = Route()
        for point in points:
            validator.add(point)
        route_id = uuid.uuid4().hex
        with self.db:
            self.db.execute("INSERT INTO routes VALUES(?,?,?,?,?)", (route_id, vehicle_id, time.time(), 0, label))
            self.db.executemany("INSERT INTO gps_points VALUES(?,?,?,?,?,?,?,?)",
                                [(route_id, p["timestamp"], p["lat"], p["lon"], p["altitude_m"],
                                  p["speed_mps"], p["accuracy_m"], p["source"]) for p in validator.points])
        return route_id

    def integrity(self):
        return self.db.execute("PRAGMA integrity_check").fetchone()[0]
