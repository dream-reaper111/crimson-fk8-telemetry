# Passive CAN and DBC

`can_activity.py` retains the V9 frame counter. `can_monitor.py` adds a live observer and offline timestamped candump replay. Physical interfaces must already be UP, classic CAN, and LISTEN-ONLY; `vcan` is accepted for bench work. The program never changes interface mode or calls `send`.

```bash
python3 can_monitor.py --replay bench.candump --dbc authorized.dbc
python3 can_monitor.py --interface can0 --seconds 10
python3 can_monitor.py --interface can0 --seconds 10 --record sessions/parked.candump --bitrate 500000
```

The DBC reader is intentionally limited to plain, non-overlapping classic CAN signals. It handles Intel/Motorola bit order, signedness, factor, offset and units. Multiplexing, CAN FD and unsupported signal syntax fail closed. Offline output is `BENCH_DECODE`. Live decoding requires IDs independently listed as verified by the caller; the CLI provides no switch to promote a user-supplied DBC into live vehicle signals. The optional bitrate produces an approximate load based on a classic-frame bit budget; it is not a controller measurement. `dropped_frames` counts malformed packet lengths observed by this process, not controller-level receive errors. Captures stay local, use a new file and are never transmitted onto a bus. [Linux SocketCAN documentation](https://docs.kernel.org/networking/can.html) describes the underlying interface.
# V11 offline DBC and CAN FD extension

`python3 can_dbc.py definitions/authorized.dbc bench.candump --output /tmp/can-events.json` decodes a local log only. The V11 decoder supports DBC multiplex selectors, Intel and Motorola byte order, signed and unsigned values, scale and offset, extended identifiers encoded with the DBC high bit, and up to 64-byte CAN FD payloads. A `##` candump record is treated as CAN FD. Output events include the imported definition SHA-256 hash and `BENCH_DECODE` provenance. Invalid lengths and overlapping simultaneously active bits are rejected. Complex DBC extensions outside this documented subset remain unsupported.

The existing live `can_monitor.py` observer still accepts classic frames only and requires a verified listen-only interface and independently verified identifier definitions. No DBC file alone can turn a bench signal into a live FK8 measurement. Neither decoder sends frames.
