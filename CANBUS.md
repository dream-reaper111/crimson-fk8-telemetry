# Passive CAN and DBC

`can_activity.py` retains the V9 frame counter. `can_monitor.py` adds a live observer and offline timestamped candump replay. Physical interfaces must already be UP, classic CAN, and LISTEN-ONLY; `vcan` is accepted for bench work. The program never changes interface mode or calls `send`.

```bash
python3 can_monitor.py --replay bench.candump --dbc authorized.dbc
python3 can_monitor.py --interface can0 --seconds 10
python3 can_monitor.py --interface can0 --seconds 10 --record sessions/parked.candump --bitrate 500000
```

The DBC reader is intentionally limited to plain, non-overlapping classic CAN signals. It handles Intel/Motorola bit order, signedness, factor, offset and units. Multiplexing, CAN FD and unsupported signal syntax fail closed. Offline output is `BENCH_DECODE`. Live decoding requires IDs independently listed as verified by the caller; the CLI provides no switch to promote a user-supplied DBC into live vehicle signals. The optional bitrate produces an approximate load based on a classic-frame bit budget; it is not a controller measurement. `dropped_frames` counts malformed packet lengths observed by this process, not controller-level receive errors. Captures stay local, use a new file and are never transmitted onto a bus. [Linux SocketCAN documentation](https://docs.kernel.org/networking/can.html) describes the underlying interface.
