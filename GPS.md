# Local GPS and closed-course review

`gps_track.py` accepts validated NMEA RMC/GGA sentences or a local gpsd TPV report. Routes keep latitude, longitude, altitude, speed, accuracy, source and timestamp in memory until the owner explicitly exports them. GPX and GeoJSON export are local. The existing dashboard browser GPS path remains separate; backend synchronization and persistent GPS sessions are not yet implemented.

Lap timing is enabled only when a caller creates `Route(closed_course=True, start=...)`. The start radius and minimum lap time are configurable. Points with poor reported accuracy are rejected. This is a simple proximity gate, not certified motorsport timing; test on a closed course with independent timing before relying on it. No route leaves the device without export.
# V11 private route storage

`gps_store.py` persists routes and measured or imported fixes in SQLite WAL. `scripts/gps_record.py` accepts a local NMEA file or loopback gpsd and writes a route. `Route.gpx()` and `Route.geojson()` export local data; the store can import either format after validation. GeoJSON includes timestamps and accuracy arrays from local history. The GPS page can import either local format, scrub or play its points, compare a second route and draw an elevation trace. Imported points carry `IMPORTED` provenance; synthetic fixtures carry `SYNTHETIC_TEST`. No location upload occurs. The browser does not directly read SQLite, and no licensed map tiles are bundled. Closed-course lap calculations remain opt-in.
