"""Validated, user supplied DBC decoding for offline CAN and CAN FD logs.

Definitions are bench data until an independent vehicle validation grants a
specific identifier to the live observer. This module never opens a CAN socket.
"""
import hashlib
import math
import re

BO = re.compile(r"^BO_\s+(\d+)\s+([^:]+):\s+(\d+)\s+\S+")
SG = re.compile(r'^\s*SG_\s+(\w+)\s*(M|m\d+)?\s*:\s*(\d+)\|(\d+)@([01])([+-])\s*\(([-+\d.eE]+),([-+\d.eE]+)\)\s*\[([^]]+)\]\s*"([^"]*)"')
FRAME = re.compile(r"^\((\d+(?:\.\d+)?)\)\s+([A-Za-z0-9_.-]{1,15})\s+([0-9a-fA-F]{3}|[0-9a-fA-F]{8})#(#([0-9a-fA-F])([0-9a-fA-F]{0,128})|([0-9a-fA-F]{0,16}))$")


def _bits(start, width, order):
    if order == "1":
        return tuple(range(start, start + width))
    result = []
    for _ in range(width):
        result.append(start)
        start = start + 15 if start % 8 == 0 else start - 1
    return tuple(result)


def load_dbc(text, *, source="USER_SUPPLIED"):
    if not isinstance(text, str) or len(text) > 2_000_000:
        raise ValueError("DBC size invalid")
    messages = {}
    current = None
    for line in text.splitlines():
        match = BO.match(line)
        if match:
            raw_id, name, size = int(match[1]), match[2].strip(), int(match[3])
            extended = bool(raw_id & 0x80000000)
            can_id = raw_id & 0x1FFFFFFF if extended else raw_id
            if (raw_id & 0x60000000 or can_id > (0x1FFFFFFF if extended else 0x7FF)
                    or not 1 <= size <= 64 or (can_id, extended) in messages):
                raise ValueError("Invalid or duplicate DBC message")
            current = {"id": can_id, "extended": extended, "name": name,
                       "length": size, "signals": {}, "source": source,
                       "sha256": hashlib.sha256(text.encode()).hexdigest()}
            messages[(can_id, extended)] = current
            continue
        if line.lstrip().startswith("SG_"):
            match = SG.match(line)
            if not current or not match:
                raise ValueError("Unsupported DBC signal syntax")
            name, mux, start, width, order, sign, factor, offset, _, unit = match.groups()
            start, width, factor, offset = int(start), int(width), float(factor), float(offset)
            if (name in current["signals"] or not 1 <= width <= 64
                    or not all(map(math.isfinite, (factor, offset))) or factor == 0):
                raise ValueError("Invalid DBC signal")
            bits = _bits(start, width, order)
            if any(bit < 0 or bit >= current["length"] * 8 for bit in bits):
                raise ValueError("DBC signal exceeds payload")
            if mux == "M" and any(s["mux"] == "M" for s in current["signals"].values()):
                raise ValueError("Multiple multiplexers unsupported")
            for other in current["signals"].values():
                # Two branches may occupy the same bits; active signals may not.
                branches_exclusive = mux and other["mux"] and mux != "M" and other["mux"] != "M" and mux != other["mux"]
                if not branches_exclusive and set(bits).intersection(other["bits"]):
                    raise ValueError("Overlapping active DBC signals")
            current["signals"][name] = {"bits": bits, "order": order, "sign": sign,
                                         "factor": factor, "offset": offset, "unit": unit,
                                         "mux": mux}
    if not messages or not any(m["signals"] for m in messages.values()):
        raise ValueError("DBC contains no supported signals")
    for message in messages.values():
        if any(s["mux"] and s["mux"] != "M" for s in message["signals"].values()) and not any(
                s["mux"] == "M" for s in message["signals"].values()):
            raise ValueError("Multiplex branch without selector")
    return messages


def _raw(payload, signal):
    bits = signal["bits"]
    raw = 0
    if signal["order"] == "1":
        for shift, bit in enumerate(bits):
            raw |= ((payload[bit // 8] >> (bit % 8)) & 1) << shift
    else:
        for bit in bits:
            raw = raw << 1 | ((payload[bit // 8] >> (bit % 8)) & 1)
    if signal["sign"] == "-" and raw & (1 << (len(bits) - 1)):
        raw -= 1 << len(bits)
    return raw


def decode(message, payload):
    if len(payload) != message["length"]:
        raise ValueError("CAN payload length mismatch")
    selector = next((s for s in message["signals"].values() if s["mux"] == "M"), None)
    branch = _raw(payload, selector) if selector else None
    result = {}
    for name, signal in message["signals"].items():
        if signal["mux"] not in (None, "M", f"m{branch}"):
            continue
        result[name] = {"value": _raw(payload, signal) * signal["factor"] + signal["offset"],
                        "unit": signal["unit"]}
    return result


def parse_log_line(line):
    """Return timestamp, interface, ID, payload, FD flag, extended flag."""
    match = FRAME.fullmatch(line.strip())
    if not match:
        raise ValueError("Invalid timestamped candump record")
    stamp, interface, identifier, _, fd_flags, fd_data, classic_data = match.groups()
    is_fd = fd_flags is not None
    data = fd_data if is_fd else classic_data
    if len(data) % 2:
        raise ValueError("Odd CAN payload length")
    return float(stamp), interface, int(identifier, 16), bytes.fromhex(data), is_fd, len(identifier) == 8


def replay(path, definitions, *, max_frames=1_000_000):
    """Decode a local log into timestamped bench events, with provenance."""
    events = []
    total = 0
    with open(path, encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            total += 1
            if total > max_frames:
                raise ValueError("CAN log limit exceeded")
            stamp, iface, identifier, data, is_fd, extended = parse_log_line(line)
            message = definitions.get((identifier, extended))
            if message and len(data) == message["length"]:
                events.append({"timestamp": stamp, "interface": iface, "id": identifier,
                               "fd": is_fd, "source": "BENCH_DECODE", "definition_sha256": message["sha256"],
                               "signals": decode(message, data)})
    return {"frames": total, "decoded_events": events}


def main():
    import argparse
    import json
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dbc", type=Path)
    parser.add_argument("candump", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.output and args.output.exists():
        parser.error("Output must be a new file")
    definitions = load_dbc(args.dbc.read_text(encoding="utf-8"), source=str(args.dbc))
    result = replay(args.candump, definitions)
    output = json.dumps(result, indent=2)
    if args.output:
        args.output.write_text(output + "\n", encoding="utf-8")
    else:
        print(output)


if __name__ == "__main__":
    main()
