"""Count classic CAN data frames locally. No send, link configuration or payload logging."""
import argparse
import json
import re
import socket
import struct
import subprocess
import time


def check_link(name, details):
    if not re.fullmatch(r'[a-zA-Z0-9_.-]{1,15}', name) or name.startswith('-'):
        raise ValueError("Invalid interface")
    first = details.splitlines()[0] if details.strip() else ""
    match = re.match(r"^\d+: (\S+): <([^>]+)>", first)
    if not match or match[1] != name or 'UP' not in match[2].split(','):
        raise ValueError("Interface absent or down")
    if not re.search(r'\blink/can\b', details):
        raise ValueError("Expected CAN link")
    if re.search(r'^\s*vcan(?:\s|$)', details, re.M):
        return 'virtual'
    mode = re.search(r'^\s*can\s+<([^>]*)>\s+state\s+ERROR-ACTIVE\b', details, re.M)
    if not mode or set(mode[1].split(',')) != {'LISTEN-ONLY'}:
        raise ValueError("Requires a verified UP classical CAN interface in LISTEN-ONLY mode only")
    return 'listen-only'


def inspect(name):
    info = subprocess.check_output(['ip', '-details', 'link', 'show', 'dev', name],
                                   text=True, timeout=3)
    return check_link(name, info)


def data_frame(packet):
    if len(packet) != 16:
        return False
    can_id, length = struct.unpack_from('=IB', packet)
    return length <= 8 and not (can_id & 0x60000000)


def measure(name, seconds):
    kind = inspect(name)
    count = 0
    with socket.socket(socket.AF_CAN, socket.SOCK_RAW, socket.CAN_RAW) as bus:
        bus.bind((name,))
        start = time.monotonic()
        end = start + seconds
        while (remaining := end - time.monotonic()) > 0:
            bus.settimeout(min(remaining, 0.5))
            try:
                count += int(data_frame(bus.recv(72)))
            except socket.timeout:
                continue
        elapsed = time.monotonic() - start
    if inspect(name) != kind:
        raise ValueError('Interface mode changed')
    return dict(interface=name, mode=kind, observed_frames=count,
                seconds=round(elapsed, 3), frames_per_second=round(count/elapsed, 2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--interface', required=True, type=lambda s: s.strip())
    parser.add_argument('--seconds', type=int, default=10)
    args = parser.parse_args()
    if not 1 <= args.seconds <= 60:
        parser.error("Duration must be 1–60 seconds")
    try:
        print(json.dumps(measure(args.interface, args.seconds)))
    except (OSError, ValueError, subprocess.SubprocessError, AttributeError) as error:
        parser.exit(1, f"CAN activity unavailable: {error}\n")
