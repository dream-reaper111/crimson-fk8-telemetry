"""Passive receiver data ingress. No radio access, transmission, or detector control."""
import json
import math
import os
import stat
import time
from pathlib import Path

PROFILES = {"cobra480i", "uniden", "escort", "v1", "generic"}
BANDS = {"X", "K", "KA", "LASER"}
DIRECTIONS = {"UNKNOWN", "AHEAD", "BEHIND", "SIDE", "LEFT", "RIGHT"}
MAX_AGE = 3.0
MAX_BYTES = 65536


def is_number(x):
    return type(x) in (int, float) and math.isfinite(x)


def decode_snapshot(data, now):
    """Strictly normalize a read-only adapter snapshot. Never infer RF location/range."""
    if not isinstance(data, dict) or data.get("schema") != 1:
        raise ValueError("schema")
    profile = data.get("profile")
    source = data.get("source")
    timestamp = data.get("timestamp")
    reports = data.get("reports")
    if profile not in PROFILES or source not in {"EXTERNAL", "TEST"}:
        raise ValueError("profile/source")
    if not is_number(timestamp):
        raise ValueError("timestamp")
    if timestamp > now + 0.5 or now - timestamp > MAX_AGE:
        raise TimeoutError("stale/future feed")
    if not isinstance(reports, list) or len(reports) > 16:
        raise ValueError("reports")
    checked = []
    for r in reports:
        if not isinstance(r, dict) or r.get("band") not in BANDS:
            raise ValueError("band")
        strength, direction = r.get("strength"), r.get("direction", "UNKNOWN")
        if strength is not None and (not is_number(strength) or not 0 <= strength <= 1):
            raise ValueError("strength")
        if direction not in DIRECTIONS:
            raise ValueError("direction")
        # Explicitly ignore distance, coordinates, identity, and free-form extra input.
        checked.append({"band": r["band"], "strength": strength, "direction": direction})
    return {"profile": profile, "source": source, "timestamp": timestamp, "reports": checked}


class Receiver:
    def __init__(self, path=None):
        self.path = Path(path) if path else None

    def snapshot(self, now=None):
        now = time.time() if now is None else now
        def unavailable(status):
            return {"schema": 1, "status": status, "source": None, "profile": None,
                    "timestamp": None, "reports": []}
        if self.path is None:
            return unavailable("NOT_CONFIGURED")
        try:
            # Use bounded, nonblocking, regular-file reads only; never a socket, FIFO or device.
            fd = os.open(self.path, os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_NOFOLLOW", 0))
            with os.fdopen(fd, "rb") as f:
                info = os.fstat(f.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_BYTES:
                    return unavailable("INVALID_FEED")
                raw = f.read(MAX_BYTES + 1)
                if len(raw) > MAX_BYTES:
                    return unavailable("INVALID_FEED")
            data = decode_snapshot(json.loads(raw), now)
            label = "TEST_FEED" if data["source"] == "TEST" else "EXTERNAL_FEED"
            return {"schema": 1, "status": label, **data}
        except FileNotFoundError:
            return unavailable("NO_FEED")
        except TimeoutError:
            return unavailable("STALE")
        except (OSError, ValueError, TypeError, OverflowError):
            return unavailable("INVALID_FEED")
