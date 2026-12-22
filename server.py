#!/usr/bin/env python3
"""Local FK8 telemetry bridge. No ECU writes, custom CAN frames, or DTC clearing."""
import argparse
import json
import math
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from receiver import Receiver
from hondata import HondataFeed
from telemetry_channels import UNITS, normalize

ROOT = Path(__file__).resolve().parent
VERSION = "10.0.0-dev"
# Standard current-data OBD-II (Mode 01) services only.
# (python-obd symbol, UI key, target Pint unit or None, freshness seconds)
PIDS = (
    ("RPM", "rpm", "rpm", 3),
    ("SPEED", "speed", "mph", 3),
    ("THROTTLE_POS", "throttle", "percent", 3),
    ("ENGINE_LOAD", "load", "percent", 5),
    ("INTAKE_PRESSURE", "map", "kilopascal", 5),
    ("BAROMETRIC_PRESSURE", "baro", "kilopascal", 10),
    ("COOLANT_TEMP", "coolant", "degF", 10),
    ("INTAKE_TEMP", "iat", "degF", 10),
    ("OIL_TEMP", "oil", "degF", 10),
    ("TIMING_ADVANCE", "timing", "degree", 10),
    ("FUEL_LEVEL", "fuel", "percent", 10),
    ("CONTROL_MODULE_VOLTAGE", "voltage", "volt", 10),
    ("FUEL_RATE", "fuelRate", "gallon/hour", 10),
    ("SHORT_FUEL_TRIM_1", "stft", "percent", 10),
    ("LONG_FUEL_TRIM_1", "ltft", "percent", 10),
)
# Symbols may be unavailable in a particular python-obd version; skip them.
FAST = PIDS[:5]
SLOW = PIDS[5:]


def numeric(value):
    try:
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError, OverflowError):
        return None


class Telemetry:
    def __init__(self, port=None):
        self.port = port
        self.lock = threading.Lock()
        self.values = {}
        self.supported = set()
        self.state = "CONNECTING" if port else "NOT_CONFIGURED"
        self.stop = threading.Event()

    def snapshot(self, now=None):
        now = time.time() if now is None else now
        with self.lock:
            fields = {}
            quality = {}
            ages = {}
            for _, key, _, ttl in PIDS:
                sample = self.values.get(key)
                if self.state != "CONNECTED":
                    fields[key] = None
                    quality[key] = "OFFLINE"
                elif key not in self.supported:
                    fields[key] = None
                    quality[key] = "UNSUPPORTED"
                elif not sample or now - sample[1] > ttl:
                    fields[key] = None
                    quality[key] = "STALE"
                else:
                    fields[key] = sample[0]
                    quality[key] = "MEASURED"
                    ages[key] = max(0.0, now - sample[1])
            if fields["map"] is not None and fields["baro"] is not None:
                fields["boost"] = (fields["map"] - fields["baro"]) * 0.1450377377
                quality["boost"] = "DERIVED"
                ages["boost"] = max(ages["map"], ages["baro"])
            else:
                fields["boost"] = None
                quality["boost"] = "UNAVAILABLE"
            snapshot = {"schema": 1, "source": "OBD", "status": self.state,
                    "timestamp": now, "fields": fields, "quality": quality, "ages": ages}
            snapshot["channels"] = normalize(snapshot)
            return snapshot

    def _set(self, state, clear=False):
        with self.lock:
            self.state = state
            if clear:
                self.values.clear()
                self.supported.clear()

    def run(self):
        try:
            import obd
        except ImportError:
            self._set("DEPENDENCY_MISSING", True)
            return
        while not self.stop.is_set():
            connection = None
            try:
                self._set("CONNECTING", True)
                connection = obd.OBD(portstr=self.port, fast=False, timeout=1)
                if not connection.is_connected():
                    raise RuntimeError("No ECU connection")
                commands = {}
                for symbol, key, unit, _ in PIDS:
                    cmd = getattr(obd.commands, symbol, None)
                    # Never force a query or allow non-Mode-01 access.
                    if cmd is not None and connection.supports(cmd):
                        raw = cmd.command
                        if isinstance(raw, str):
                            raw = raw.encode("ascii")
                        if raw.startswith(b"01") and len(raw) == 4:
                            commands[key] = (cmd, unit)
                with self.lock:
                    self.supported = set(commands)
                    self.state = "CONNECTED"
                if not commands:
                    raise RuntimeError("No supported Mode 01 PIDs")
                fast = [p[1] for p in FAST if p[1] in commands]
                slow = [p[1] for p in SLOW if p[1] in commands]
                cycle, missed = 0, 0
                while not self.stop.is_set() and connection.is_connected():
                    # One request at a time, <= 5 per second. Prioritize speed/RPM.
                    keys = fast + ([slow[cycle % len(slow)]] if slow else [])
                    for key in keys:
                        if self.stop.is_set():
                            break
                        cmd, unit = commands[key]
                        try:
                            response = connection.query(cmd, force=False)
                            value = None if response.is_null() else numeric(response.value.to(unit).magnitude)
                        except Exception:
                            value = None
                        with self.lock:
                            if value is None:
                                self.values.pop(key, None)
                            else:
                                self.values[key] = (value, time.time())
                        missed = missed + 1 if value is None else 0
                        if missed >= max(5, len(commands)):
                            raise RuntimeError("ECU no longer responding")
                        self.stop.wait(0.2)
                    cycle += 1
                if not self.stop.is_set():
                    raise RuntimeError("Disconnected")
            except Exception as exc:
                self._set("OFFLINE", True)
                print("OBD bridge:", type(exc).__name__, str(exc), flush=True)
            finally:
                if connection:
                    try:
                        connection.close()
                    except Exception:
                        pass
            self.stop.wait(5)


def make_handler(telemetry, receiver=None, hondata=None):
    hondata = hondata or HondataFeed()
    receiver = receiver or Receiver()
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/api/telemetry":
                payload = json.dumps(telemetry.snapshot(), allow_nan=False).encode()
                mime = "application/json"
            elif self.path == "/api/hondata":
                payload = json.dumps(hondata.snapshot(), allow_nan=False).encode()
                mime = "application/json"
            elif self.path == "/api/receiver":
                payload = json.dumps(receiver.snapshot(), allow_nan=False).encode()
                mime = "application/json"
            elif self.path == "/api/version":
                payload = json.dumps({"version": VERSION, "channels_registered": len(UNITS),
                                      "source": "local bridge"}).encode()
                mime = "application/json"
            elif self.path in ("/", "/index.html", "/FK8_R_Telemetry.html"):
                payload = (ROOT / "FK8_R_Telemetry.html").read_bytes()
                mime = "text/html; charset=utf-8"
            elif self.path == "/favicon.ico":
                self.send_error(404)
                return
            else:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.end_headers()
            self.wfile.write(payload)

        def do_POST(self):
            self.send_error(405, "Read-only bridge")

        def log_message(self, fmt, *args):
            if not self.path.startswith("/api/"):
                super().log_message(fmt, *args)
    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--obd-port", help="Explicit ELM327 serial adapter device (e.g. /dev/ttyUSB0)")
    parser.add_argument("--receiver-file", help="Explicit local JSON snapshot file from an external passive receiver adapter")
    parser.add_argument("--hondata-file", help="Optional local normalized Hondata adapter snapshot; not a FlashPro driver")
    args = parser.parse_args()
    t = Telemetry(args.obd_port)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(t, Receiver(args.receiver_file), HondataFeed(args.hondata_file)))
    worker = None
    if args.obd_port:
        worker = threading.Thread(target=t.run, daemon=True)
        worker.start()
    print(f"FK8 R Telemetry: http://127.0.0.1:{args.port}/", flush=True)
    print("Receiver source:", "local snapshot feed (not direct pairing)" if args.receiver_file else "not configured; browser demo available")
    print("Vehicle source:", "enabled, read-only Mode 01" if args.obd_port else "not configured; simulator available")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        t.stop.set()
        server.server_close()
        if worker:
            worker.join(timeout=3)


if __name__ == "__main__":
    main()
