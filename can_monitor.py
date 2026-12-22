"""Passive SocketCAN observer and bounded offline candump/DBC analysis.

No CAN transmit socket operation, replay onto an interface, or link configuration.
DBC decoding here supports plain, non-multiplexed classic CAN signals only.
"""
import argparse
import json
import math
import re
import socket
import struct
import time
from collections import Counter, deque
from pathlib import Path

from can_activity import inspect

FRAME = struct.Struct("=IB3x8s")
BO = re.compile(r'^BO_\s+(\d+)\s+([^:]+):\s+(\d+)\s+\S+')
SG = re.compile(r'^\s*SG_\s+([A-Za-z_][A-Za-z_0-9]*)\s*:\s*(\d+)\|(\d+)@([01])([+-])\s*\(([-+\d.eE]+),([-+\d.eE]+)\)\s*\[([^]]+)\]\s*"([^"]*)"')
CANDUMP = re.compile(r'^\((\d+(?:\.\d+)?)\)\s+([A-Za-z0-9_.-]{1,15})\s+([0-9A-Fa-f]{3}|[0-9A-Fa-f]{8})#([0-9A-Fa-f]{0,16})$')


def parse_dbc(text):
    """Validate and load an explicitly limited DBC subset for bench decoding."""
    if not isinstance(text, str) or len(text) > 2_000_000:
        raise ValueError("DBC too large")
    messages = {}
    current = None
    for line in text.splitlines():
        match = BO.match(line)
        if match:
            can_id, name, length = int(match[1]), match[2].strip(), int(match[3])
            if can_id > 0x1FFFFFFF or not 1 <= length <= 8 or can_id in messages:
                raise ValueError("Invalid or duplicate classic CAN message")
            current = {"name": name, "length": length, "signals": {}}
            messages[can_id] = current
            continue
        if line.lstrip().startswith("SG_"):
            if current is None or not (match := SG.match(line)):
                raise ValueError("Unsupported DBC signal syntax")
            name, start, width, order, sign, factor, offset, limits, unit = match.groups()
            start, width = int(start), int(width)
            factor, offset = float(factor), float(offset)
            if (name in current["signals"] or width < 1 or width > 64
                    or not all(map(math.isfinite, (factor, offset))) or factor == 0):
                raise ValueError("Invalid DBC signal")
            if order == "1":
                bits = list(range(start, start + width))
            else:
                bit = start
                bits = []
                for _ in range(width):
                    bits.append(bit)
                    bit = bit + 15 if bit % 8 == 0 else bit - 1
            if any(bit < 0 or bit >= current["length"] * 8 for bit in bits):
                raise ValueError("DBC signal exceeds message length")
            occupied = {bit for signal in current["signals"].values() for bit in signal[0]}
            if occupied.intersection(bits):
                raise ValueError("Overlapping DBC signals are unsupported")
            current["signals"][name] = (bits, order, sign, factor, offset, unit)
    if not messages or not any(x["signals"] for x in messages.values()):
        raise ValueError("DBC has no supported signals")
    return messages


def decode(message, payload):
    if len(payload) != message["length"]:
        raise ValueError("CAN payload length mismatch")
    values = {}
    for name, (bits, order, sign, factor, offset, unit) in message["signals"].items():
        raw = 0
        if order == "1":
            for shift, bit in enumerate(bits):
                raw |= ((payload[bit // 8] >> (bit % 8)) & 1) << shift
        else:
            for bit in bits:
                raw = (raw << 1) | ((payload[bit // 8] >> (bit % 8)) & 1)
        if sign == "-" and raw & (1 << (len(bits) - 1)):
            raw -= 1 << len(bits)
        values[name] = {"value": raw * factor + offset, "unit": unit}
    return values


def parse_candump(line):
    match = CANDUMP.fullmatch(line.strip())
    if not match:
        raise ValueError("Expected timestamped classic candump frame")
    timestamp, interface, can_id, data = match.groups()
    if len(data) % 2:
        raise ValueError("Odd CAN payload length")
    return float(timestamp), interface, int(can_id, 16), bytes.fromhex(data)


class Activity:
    def __init__(self, dbc=None, verified_ids=(), window=5, bitrate=None):
        self.dbc = dbc or {}
        self.verified_ids = set(verified_ids)
        self.window = window
        self.bitrate = bitrate
        self.frames = deque()
        self.counts = Counter()
        self.total = 0
        self.dropped = 0
        self.last = {}
        self.decoded = {}

    def accept(self, timestamp, can_id, data, source="REPLAY"):
        if not math.isfinite(timestamp) or not 0 <= can_id <= 0x1FFFFFFF or len(data) > 8:
            raise ValueError("Invalid classic CAN frame")
        self.total += 1
        self.counts[can_id] += 1
        self.last[can_id] = timestamp
        self.frames.append((timestamp, len(data)))
        while self.frames and timestamp - self.frames[0][0] > self.window:
            self.frames.popleft()
        if can_id in self.dbc and (source != "LIVE" or can_id in self.verified_ids):
            decoded = decode(self.dbc[can_id], data)
            label = "VERIFIED_CAN" if source == "LIVE" and can_id in self.verified_ids else "BENCH_DECODE"
            self.decoded[can_id] = {"timestamp": timestamp, "source": label, "signals": decoded}

    def report(self, now=None):
        now = time.time() if now is None else now
        active = [x for x in self.frames if 0 <= now - x[0] <= self.window]
        duration = max(self.window, 0.001)
        return {"status": "OBSERVING" if active else "NO_RECENT_FRAMES",
                "total_frames": self.total, "frames_per_second": len(active) / duration,
                "estimated_bus_load_percent": min(100, sum((47 + 8 * size) * 1.2 for _, size in active) / duration / self.bitrate * 100) if self.bitrate else None,
                "counts_by_id": {f"{key:X}": value for key, value in self.counts.items()},
                "dropped_frames": self.dropped, "last_timestamp_by_id": {f"{key:X}": value for key, value in self.last.items()},
                "decoded": {f"{key:X}": value for key, value in self.decoded.items()}}


def replay(path, dbc=None, max_frames=1_000_000):
    observer = Activity(dbc)
    with Path(path).open(encoding="utf-8") as stream:
        for index, line in enumerate(stream):
            if index >= max_frames:
                raise ValueError("CAN log frame limit exceeded")
            if not line.strip():
                continue
            timestamp, _, can_id, data = parse_candump(line)
            observer.accept(timestamp, can_id, data)
    return observer.report(observer.frames[-1][0] if observer.frames else 0)


def format_candump(timestamp, interface, can_id, data):
    return f"({timestamp:.6f}) {interface} {can_id:03X}#{data.hex().upper()}\n"


def observe(interface, seconds=10, dbc=None, verified_ids=(), record_path=None, bitrate=None):
    """Read classical CAN frames after checking vcan or physical listen-only mode."""
    kind = inspect(interface)
    observer = Activity(dbc, verified_ids, bitrate=bitrate)
    log = Path(record_path).open("x", encoding="utf-8") if record_path else None
    try:
        with socket.socket(socket.AF_CAN, socket.SOCK_RAW, socket.CAN_RAW) as bus:
            bus.bind((interface,))
            end = time.monotonic() + seconds
            while time.monotonic() < end:
                bus.settimeout(min(0.5, end - time.monotonic()))
                try:
                    packet = bus.recv(72)
                except socket.timeout:
                    continue
                if len(packet) != 16:
                    observer.dropped += 1
                    continue
                can_id, length, payload = FRAME.unpack(packet)
                if can_id & 0x60000000 or length > 8:
                    continue
                stamp = time.time()
                observer.accept(stamp, can_id & 0x1FFFFFFF, payload[:length], "LIVE")
                if log:
                    log.write(format_candump(stamp, interface, can_id & 0x1FFFFFFF, payload[:length]))
    finally:
        if log:
            log.close()
    if inspect(interface) != kind:
        raise ValueError("CAN interface mode changed")
    return {"interface": interface, "mode": kind, **observer.report()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--replay", type=Path)
    target.add_argument("--interface")
    parser.add_argument("--dbc", type=Path, help="User-supplied DBC for bench decode only")
    parser.add_argument("--seconds", type=int, default=10)
    parser.add_argument("--record", type=Path, help="New local .candump file for passive live capture")
    parser.add_argument("--bitrate", type=int, help="Independently verified interface bitrate for approximate load")
    args = parser.parse_args()
    if not 1 <= args.seconds <= 60:
        parser.error("seconds must be 1–60")
    if args.record and (not args.interface or args.record.suffix != ".candump"):
        parser.error("--record requires a live interface and new .candump path")
    if args.bitrate is not None and not 10000 <= args.bitrate <= 1000000:
        parser.error("bitrate must be 10000–1000000 bits/s")
    dbc = parse_dbc(args.dbc.read_text(encoding="utf-8")) if args.dbc else None
    print(json.dumps(replay(args.replay, dbc) if args.replay else observe(args.interface, args.seconds, dbc,
                    record_path=args.record, bitrate=args.bitrate), indent=2))


if __name__ == "__main__":
    main()
