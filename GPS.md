# Local GPS and closed-course review

`gps_track.py` accepts validated NMEA RMC/GGA sentences or a local gpsd TPV report. Routes keep latitude, longitude, altitude, speed, accuracy, source and timestamp in memory until the owner explicitly exports them. GPX and GeoJSON export are local. The existing dashboard browser GPS path remains separate; backend synchronization and persistent GPS sessions are not yet implemented.

Lap timing is enabled only when a caller creates `Route(closed_course=True, start=...)`. The start radius and minimum lap time are configurable. Points with poor reported accuracy are rejected. This is a simple proximity gate, not certified motorsport timing; test on a closed course with independent timing before relying on it. No route leaves the device without export.
