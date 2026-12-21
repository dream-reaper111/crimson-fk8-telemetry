"""Read-only normalized Hondata/importer snapshot ingress, not a FlashPro driver."""
import json
import math
import os
import stat
import time
from pathlib import Path

LIMITS = {"afr": (0.1, 40), "lambda": (0.1, 5), "knock": (0, 1e9)}
MAX_BYTES = 32768

def normalize(x, now):
    if not isinstance(x, dict) or x.get("schema") != 1 or x.get("profile") != "hondata":
        raise ValueError("schema/profile")
    if x.get("source") not in ("EXTERNAL", "TEST"):
        raise ValueError("source")
    t = x.get("timestamp")
    if type(t) not in (float, int) or not math.isfinite(t) or not -0.5 <= now-t <= 3:
        raise TimeoutError("stale")
    if not isinstance(x.get("fields"), dict):
        raise ValueError("fields")
    fields = {}
    for key, (lo, hi) in LIMITS.items():
        v = x["fields"].get(key)
        if v is not None and (type(v) not in (float, int) or not math.isfinite(v) or not lo <= v <= hi):
            raise ValueError(key)
        fields[key] = v
    return {"schema": 1, "status": x["source"]+"_FEED", "source": x["source"], "timestamp": t, "fields": fields}

class HondataFeed:
    def __init__(self, path=None): self.path = Path(path) if path else None
    def snapshot(self, now=None):
        now = time.time() if now is None else now
        def empty(status): return {"schema":1,"status":status,"source":None,"timestamp":None,"fields":{}}
        if not self.path: return empty("NOT_CONFIGURED")
        try:
            fd = os.open(self.path, os.O_RDONLY | os.O_NONBLOCK | getattr(os,"O_NOFOLLOW",0))
            with os.fdopen(fd,"rb") as f:
                info = os.fstat(f.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_BYTES:
                    return empty("INVALID")
                raw = f.read(MAX_BYTES+1)
                if len(raw) > MAX_BYTES: return empty("INVALID")
            return normalize(json.loads(raw), now)
        except FileNotFoundError: return empty("NO_FEED")
        except TimeoutError: return empty("STALE")
        except (ValueError, TypeError, OSError, OverflowError): return empty("INVALID")
