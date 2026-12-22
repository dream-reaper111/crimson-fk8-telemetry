import unittest
import xml.etree.ElementTree as ET

from gps_track import Route, distance_m, parse_nmea


class GPSTests(unittest.TestCase):
    def test_nmea_and_exports(self):
        point = parse_nmea("$GPRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W*6A", 100)
        self.assertAlmostEqual(point["lat"], 48.1173)
        self.assertEqual(point["source"], "NMEA_MEASURED")
        route = Route()
        route.add(point)
        route.add({**point, "lon": point["lon"] + .001, "timestamp": 101})
        self.assertGreater(route.summary()["distance_m"], 50)
        self.assertEqual(route.geojson()["features"][0]["geometry"]["type"], "LineString")
        ET.fromstring(route.gpx())
        with self.assertRaises(ValueError):
            parse_nmea("$GPRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W*00")

    def test_closed_course_gate_and_accuracy(self):
        start = {"lat": 0, "lon": 0}
        route = Route(True, start, radius_m=15, min_lap_seconds=10)
        for t, lon in ((0, 0), (5, .001), (20, 0), (25, .001), (40, 0)):
            route.add({"lat": 0, "lon": lon, "timestamp": t, "accuracy_m": 5, "source": "BENCH"})
        self.assertEqual(len(route.laps), 2)
        self.assertFalse(route.add({"lat": 0, "lon": 0, "timestamp": 41, "accuracy_m": 100}))
        public = Route(False, start)
        public.add({"lat": 0, "lon": 0, "timestamp": 0})
        self.assertEqual(public.laps, [])
