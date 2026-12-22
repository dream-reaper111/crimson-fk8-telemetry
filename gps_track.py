"""Local GPS route analysis and export for explicitly closed-course sessions."""
import json
import math
import socket
import time
import xml.etree.ElementTree as ET
import datetime

EARTH_M = 6371008.8


def distance_m(a, b):
    p1, p2 = math.radians(a["lat"]), math.radians(b["lat"])
    dp = p2 - p1
    dl = math.radians(b["lon"] - a["lon"])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * EARTH_M * math.asin(min(1, math.sqrt(h)))


def nmea_coord(value, hemi):
    degrees_len = 2 if hemi in {"N", "S"} else 3
    degrees = int(value[:degrees_len])
    minutes = float(value[degrees_len:])
    if not 0 <= minutes < 60:
        raise ValueError("Invalid NMEA coordinate")
    return (degrees + minutes / 60) * (-1 if hemi in {"S", "W"} else 1)


def parse_nmea(line, timestamp=None):
    """RMC/GGA reader. Returns measured GPS fields or None for invalid fixes."""
    line = line.strip()
    if not line.startswith("$") or "*" not in line:
        raise ValueError("Invalid NMEA sentence")
    body, check = line[1:].split("*", 1)
    checksum = 0
    for char in body:
        checksum ^= ord(char)
    if int(check[:2], 16) != checksum:
        raise ValueError("NMEA checksum mismatch")
    parts = body.split(",")
    kind = parts[0][-3:]
    if kind == "RMC":
        if len(parts) < 10 or parts[2] != "A":
            return None
        lat, lon = nmea_coord(parts[3], parts[4]), nmea_coord(parts[5], parts[6])
        speed = float(parts[7] or 0) * 0.514444
        altitude = None
        if timestamp is None and parts[1] and parts[9]:
            clock = parts[1].split(".")
            date = parts[9]
            year = int(date[4:6])
            year += 2000 if year < 80 else 1900
            moment = datetime.datetime(year, int(date[2:4]), int(date[:2]),
                                       int(clock[0][:2]), int(clock[0][2:4]), int(clock[0][4:6]),
                                       int(float("0."+clock[1])*1_000_000) if len(clock)>1 else 0,
                                       tzinfo=datetime.timezone.utc)
            timestamp = moment.timestamp()
    elif kind == "GGA":
        if len(parts) < 10 or int(parts[6] or 0) < 1:
            return None
        lat, lon = nmea_coord(parts[2], parts[3]), nmea_coord(parts[4], parts[5])
        speed = None
        altitude = float(parts[9]) if parts[9] else None
    else:
        return None
    if not -90 <= lat <= 90 or not -180 <= lon <= 180:
        raise ValueError("GPS coordinate out of range")
    return {"lat": lat, "lon": lon, "altitude_m": altitude, "speed_mps": speed,
            "accuracy_m": None, "timestamp": time.time() if timestamp is None else timestamp,
            "source": "NMEA_MEASURED"}


def gpsd_snapshot(host="127.0.0.1", port=2947, timeout=2):
    """Read one TPV report from a local gpsd, never sending a vehicle command."""
    if host not in {"127.0.0.1", "::1", "localhost"}:
        raise ValueError("gpsd host must be loopback")
    with socket.create_connection((host, port), timeout=timeout) as conn:
        conn.settimeout(timeout)
        conn.sendall(b'?WATCH={"enable":true,"json":true};\n')
        stream = conn.makefile("r", encoding="utf-8")
        for _ in range(30):
            report = json.loads(stream.readline())
            if report.get("class") == "TPV":
                if report.get("mode", 0) < 2:
                    return None
                gps_time = report.get("time")
                if gps_time:
                    try:
                        observed_at = datetime.datetime.fromisoformat(gps_time.replace("Z", "+00:00")).timestamp()
                    except (TypeError, ValueError):
                        observed_at = time.time()
                else:
                    observed_at = time.time()
                return {"lat": report.get("lat"), "lon": report.get("lon"),
                        "altitude_m": report.get("altHAE", report.get("alt")),
                        "speed_mps": report.get("speed"), "accuracy_m": report.get("eph"),
                        "timestamp": observed_at, "source": "GPSD_MEASURED"}
    return None


class Route:
    def __init__(self, closed_course=False, start=None, radius_m=15, min_lap_seconds=10):
        self.closed_course = closed_course
        self.start = start
        self.radius_m = radius_m
        self.min_lap_seconds = min_lap_seconds
        self.points = []
        self.laps = []
        self._inside = False
        self._lap_start = None

    def add(self, point):
        lat, lon, stamp = point.get("lat"), point.get("lon"), point.get("timestamp")
        if (not all(type(x) in (int, float) and math.isfinite(x) for x in (lat, lon, stamp))
                or not -90 <= lat <= 90 or not -180 <= lon <= 180
                or self.points and stamp <= self.points[-1]["timestamp"]):
            raise ValueError("Invalid or unordered GPS point")
        accuracy = point.get("accuracy_m")
        if accuracy is not None and (not math.isfinite(accuracy) or accuracy < 0 or accuracy > 50):
            return False
        for key in ("altitude_m", "speed_mps"):
            value = point.get(key)
            if value is not None and (type(value) not in (int, float) or not math.isfinite(value)):
                raise ValueError("Invalid GPS measurement")
        item = {k: point.get(k) for k in ("lat", "lon", "altitude_m", "speed_mps", "accuracy_m", "timestamp", "source")}
        self.points.append(item)
        if self.closed_course and self.start and (accuracy is None or accuracy <= self.radius_m):
            inside = distance_m(item, self.start) <= self.radius_m
            if inside and not self._inside:
                if self._lap_start is not None and stamp - self._lap_start >= self.min_lap_seconds:
                    self.laps.append({"start": self._lap_start, "end": stamp,
                                      "seconds": stamp - self._lap_start})
                self._lap_start = stamp
            self._inside = inside
        return True

    def summary(self):
        return {"points": len(self.points),
                "distance_m": sum(distance_m(a, b) for a, b in zip(self.points, self.points[1:])),
                "laps": self.laps.copy(), "closed_course": self.closed_course}

    def geojson(self):
        return {"type": "FeatureCollection", "features": [{"type": "Feature",
            "properties": {"source": "local GPS history", "closed_course": self.closed_course,
                           "timestamps": [p["timestamp"] for p in self.points],
                           "accuracy_m": [p["accuracy_m"] for p in self.points]},
            "geometry": {"type": "LineString", "coordinates": [
                [p["lon"], p["lat"], p["altitude_m"]] if p["altitude_m"] is not None
                else [p["lon"], p["lat"]] for p in self.points]}}]}

    def gpx(self):
        root = ET.Element("gpx", version="1.1", creator="Crimson FK8", xmlns="http://www.topografix.com/GPX/1/1")
        track = ET.SubElement(root, "trk")
        segment = ET.SubElement(track, "trkseg")
        for point in self.points:
            node = ET.SubElement(segment, "trkpt", lat=str(point["lat"]), lon=str(point["lon"]))
            if point["altitude_m"] is not None:
                ET.SubElement(node, "ele").text = str(point["altitude_m"])
            ET.SubElement(node, "time").text = datetime.datetime.fromtimestamp(
                point["timestamp"], datetime.timezone.utc).isoformat().replace("+00:00", "Z")
        return ET.tostring(root, encoding="unicode")
