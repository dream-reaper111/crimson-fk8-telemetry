"""V9 channel registry. Presence in this registry never implies vehicle support."""

# Canonical values use the units already used by the standalone dashboard.
UNITS = {
    "speed": "mph", "rpm": "rpm", "gear": "gear", "throttle": "%",
    "brake": "%", "boost": "psi", "oil": "degF", "coolant": "degF",
    "iat": "degF", "load": "%", "fuel": "%", "fuelRate": "gal/h",
    "latG": "g", "longG": "g", "steer": "deg", "voltage": "V",
    "clutch": "%", "timing": "deg", "map": "kPa", "baro": "kPa",
    "stft": "%", "ltft": "%", "oilPressure": "psi", "lap": "s",
    "distance": "mi", "grip": "%", "slip": "%", "power": "hp",
    "afr": ":1", "lambda": "ratio", "knock": "count",
    "pedal": "%", "knockCorrection": "deg", "fuelPressure": "kPa",
    "requestedBoost": "psi", "wastegate": "%", "transTemp": "degF",
    "clutchSlip": "rpm", "wheelFL": "mph", "wheelFR": "mph",
    "wheelRL": "mph", "wheelRR": "mph", "yaw": "deg/s",
    "brakePressure": "kPa", "tirePressureFL": "kPa",
    "tirePressureFR": "kPa", "tirePressureRL": "kPa",
    "tirePressureRR": "kPa", "tireTempFL": "degF",
    "tireTempFR": "degF", "tireTempRL": "degF",
    "tireTempRR": "degF", "tractionControl": "state",
    "chargeTemp": "degF", "gpsSpeed": "mph", "gpsAltitude": "m",
    "brakeStatus": "state", "turboEfficiency": "ratio",
}

OBD_KEYS = frozenset({"rpm", "speed", "throttle", "load", "map", "baro",
    "coolant", "iat", "oil", "timing", "fuel", "voltage", "fuelRate",
    "stft", "ltft", "boost"})


def normalize(snapshot):
    """Build a per-channel state without promoting unavailable values to measurements."""
    fields = snapshot.get("fields", {})
    quality = snapshot.get("quality", {})
    ages = snapshot.get("ages", {})
    now = snapshot.get("timestamp")
    result = {}
    for key, unit in UNITS.items():
        value = fields.get(key)
        state = quality.get(key, "UNSUPPORTED" if key not in OBD_KEYS else "UNAVAILABLE")
        age = ages.get(key) if value is not None else None
        result[key] = {
            "value": value, "unit": unit,
            "timestamp": now - age if age is not None and now is not None else None,
            "source": "OBD" if key in OBD_KEYS else None,
            "quality": state, "age_seconds": age,
            "available": value is not None,
            "confidence": None,
        }
    return result
