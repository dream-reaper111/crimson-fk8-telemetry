"""Explainable observations over recorded measurements, never fault diagnoses."""
import math
import statistics

DEFAULT_RANGES = {
    "coolant": (150, 240), "oil": (120, 280), "iat": (0, 180),
    "voltage": (11.5, 15.5), "stft": (-25, 25), "ltft": (-25, 25),
}


def measured_points(rows, key):
    """Deduplicate bridge polling using the original sensor timestamp."""
    points = {}
    for row in rows:
        vehicle = row.get("vehicle", {})
        value = vehicle.get("fields", {}).get(key)
        age = vehicle.get("ages", {}).get(key)
        timestamp = vehicle.get("timestamp")
        quality = vehicle.get("quality", {}).get(key)
        if (quality not in {"MEASURED", "DERIVED"} or type(value) not in (int, float)
                or not math.isfinite(value) or type(age) not in (int, float)
                or type(timestamp) not in (int, float) or not 0 <= age <= 60):
            continue
        points[round(timestamp - age, 3)] = (value, quality)
    return sorted((t, *x) for t, x in points.items())


def learn_baseline(sessions, keys=("coolant", "oil", "iat", "voltage", "stft", "ltft", "boost")):
    """Use independent measured observations from prior sessions only."""
    baseline = {}
    for key in keys:
        values = [v for rows in sessions for _, v, _ in measured_points(rows, key)]
        if len(values) < 20:
            continue
        ordered = sorted(values)
        baseline[key] = {"low": ordered[int(.05 * (len(values) - 1))],
                         "high": ordered[int(.95 * (len(values) - 1))],
                         "median": statistics.median(values), "count": len(values)}
    return baseline


def evaluate(rows, baseline=None, ranges=None, min_duration=5):
    """Return inspection prompts with the supporting measurement and rule."""
    baseline = baseline or {}
    ranges = ranges or DEFAULT_RANGES
    warnings = []
    for key in set(ranges) | set(baseline):
        points = measured_points(rows, key)
        if not points:
            continue
        if key in baseline:
            lo, hi = baseline[key]["low"], baseline[key]["high"]
            # A narrow learned range should not imply a mechanical fault.
            margin = max(abs(hi - lo) * .25, 0.5)
            lo, hi = lo - margin, hi + margin
            expected = "historical baseline"
        else:
            lo, hi = ranges[key]
            expected = "configured screening range"
        run = []
        for t, value, quality in points + [(float("inf"), 0, "END")]:
            outside = value < lo or value > hi if math.isfinite(t) else False
            if outside:
                if run and t - run[-1][0] > 3:
                    run = []
                run.append((t, value, quality))
            elif run:
                duration = run[-1][0] - run[0][0]
                if duration >= min_duration:
                    warnings.append({"signal": key, "observed": run[-1][1],
                                     "expected_low": lo, "expected_high": hi,
                                     "expected_source": expected,
                                     "duration_seconds": duration,
                                     "confidence": "MEDIUM" if all(x[2] == "MEASURED" for x in run) else "LOW",
                                     "recommendation": "Review sensor history and inspect with an independent reference; this is not a fault diagnosis."})
                run = []
    return sorted(warnings, key=lambda x: x["signal"])


def dropouts(rows, keys=("rpm", "speed", "coolant", "voltage")):
    return {key: sum(1 for row in rows if row.get("vehicle", {}).get("quality", {}).get(key)
                     in {"STALE", "OFFLINE", "UNAVAILABLE"}) for key in keys}
