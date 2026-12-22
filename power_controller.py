"""Ignition-aware shutdown decisions, with all physical actions opt-in.

The state machine makes no GPIO writes and never runs `shutdown`. An external
automotive power controller may supply validated ON/OFF inputs and consume the
SHUTDOWN_READY decision after storage is flushed.
"""
import time


class ShutdownController:
    def __init__(self, *, protected_hardware=False, delay_seconds=30, flush=None):
        if not 5 <= delay_seconds <= 600:
            raise ValueError("Shutdown delay must be 5–600 seconds")
        self.protected_hardware = protected_hardware
        self.delay_seconds = delay_seconds
        self.flush = flush or (lambda: None)
        self.state = "DISABLED" if not protected_hardware else "WAITING_FOR_IGNITION"
        self.off_since = None
        self.events = []

    def update(self, ignition="UNKNOWN", *, now=None, storage_free_bytes=None):
        if ignition not in {"ON", "OFF", "UNKNOWN"}:
            raise ValueError("Invalid ignition input")
        now = time.monotonic() if now is None else now
        if not self.protected_hardware:
            self.state = "DISABLED"
        elif ignition == "UNKNOWN":
            self.state = "WAITING_FOR_IGNITION"
            self.off_since = None
        elif ignition == "ON":
            self.state = "RUNNING"
            self.off_since = None
        else:
            if self.off_since is None:
                self.off_since = now
                self.state = "SHUTDOWN_PENDING"
            elif now-self.off_since >= self.delay_seconds and self.state != "SHUTDOWN_READY":
                self.flush()
                self.state = "SHUTDOWN_READY"
        if storage_free_bytes is not None and storage_free_bytes < 512*1024*1024:
            self.events.append({"at": now, "kind": "LOW_STORAGE", "free_bytes": storage_free_bytes})
        return {"state": self.state, "ignition": ignition,
                "physical_shutdown_authorized": self.protected_hardware and self.state == "SHUTDOWN_READY",
                "storage_guard": storage_free_bytes is not None and storage_free_bytes < 512*1024*1024}
