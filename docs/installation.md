# 2017 FK8 installation notes

[Back to the README](../README.md) · [2017–2019 diagnostic socket](fk8-dlc.png)

The diagram below is a proposed radio interposer. The separate diagnostic socket drawing follows [AiM section 2.1](https://www.aim-sportline.com/download/ecu/stock/honda/Honda_Civic_Type_R_FK8_2017-2021_100_eng.pdf#page=2). Do not use those cavity numbers at the radio. Leave the unused 12-pin Display Audio service cavity empty per [Honda A16040B](https://static.nhtsa.gov/odi/tsbs/2020/MC-10171735-0001.pdf).

## Raspberry Pi and Kali NetHunter installation

![Pi host, wireless NetHunter tablet and conditional radio branch](piggyback.png)

| Location | Design | Parked acceptance check |
| --- | --- | --- |
| Behind the radio | Removable matched interposer at the occupied connector. Original radio circuits stay continuous. | Verify detached harness continuity and isolation. Confirm audio, dimming, camera and steering controls work with the Pi disconnected. |
| Pi enclosure | Separate protected supply, ventilation, secured USB cables, USB OBD adapter. Optional silent CAN receiver only after fitment approval. | Start with OBD alone. Check the source label and compare supported values with a reference. Disconnect the proposed branch if factory behavior changes. |
| Tablet mount | Removable Android tablet with NetHunter terminal, private Wi-Fi, SSH client and separately rated charging. | Verify the host key, open the forwarded dashboard and remove the tablet during a Pi-side log. Check that the local log continues. |

Only the **Pi-side isolated interface** would connect to the proposed data branch. Keep the tablet off the wiring loom. Do not source either device’s charging power from the radio signal connector. This build has no validated radio-side pin assignments.

## Wiring and signal paths

![System diagram showing the factory radio pass-through, separate diagnostic connection, optional silent CAN branch and protected power supply](canbus.png)

[Open the schematic](canbus.png) · [Editable Graphviz source](canbus.dot)

The diagram shows functional connections. The following detail shows how the piggyback would sit physically. Each row represents a conductor and the dots indicate parallel takeoffs. H and L are signal names only. No terminal numbers, wire colors or connector orientation are implied.

```text
 Vehicle loom       J1   Removable T-harness   J2        Factory radio
 Other circuits     o===========================o        Original circuits
 Verified CAN-H     o=========+=================o        CAN-H
                              |   Verified twisted branch
 Verified CAN-L     o=========|===+=============o        CAN-L
                              |   |
                              H   L
                         [isolated receiver] ---- USB ---- Linux monitor
                          hardware silent
                          termination OFF

 Approved supply ---- source fuse ---- protected converter ---- host / tablet
 Approved return --------------------- converter return
```

## How the head-unit piggyback works

1. **Identify the equipment first.** The year and factory radio are known. Confirm sales market, head-unit label and part number, navigation and amplifier options, connector keys and actual cavity population. Keep the VIN out of the repository. Use the matching Honda electrical troubleshooting manual and connector views. Verify whether each view shows the terminal face or wire side.
2. **Check the network.** Confirm whether this connector has a suitable CAN pair at all. Record its network name, physical layer, bit rate and permitted branch topology. A radio-side network can be separated from powertrain traffic by a gateway. A speaker breakout can omit data conductors. If the pair or permissible branch is undocumented, **leave the radio connection stock** and use OBD.
3. **Fit the pass-through on the bench.** J1 mates with the original vehicle plug. J2 mates with the head unit. Match each factory circuit to its intended destination, including any shields, grounds, option circuits and unused cavities. Check continuity and isolation on the detached harness against the approved drawing. Keep separate coax, USB and other factory connectors in their original paths. No vehicle wires need to be cut.
4. **Add only the documented parallel branch.** Preserve the factory pair twist and polarity, keep the branch within the network designer's length budget, and leave the original bus termination intact. Do not insert a new terminator at the branch. Verify any isolated bus-side reference or shield connections from the specific interface manual. Do not use CAN-L as ground. Do not connect a generic high-speed transceiver to an unidentified network.
5. **Keep the radio independent.** The host never sits in series with the radio. With the auxiliary equipment unplugged or unpowered, factory continuity must remain intact. The branch supplies no tablet power, touchscreen input, video or CarPlay integration. Reverting to stock means removing the interposer and remating the original plug.
6. **Commission while parked.** Have a qualified installer follow the matching Honda power-down, SRS and trim procedures. Keep wiring away from restraint paths, pedals, moving controls and sharp edges. Do not probe restraint circuits or perform resistance tests on powered wiring.

## Hardware list

This is a specification for selecting parts. Quantities assume one host and one auxiliary display. Items marked optional are alternatives or additions.

| Qty | Component | Selection and acceptance criteria |
|---:|---|---|
| 1 | Linux host | Existing Pop!_OS laptop for bench work, or secured Linux mini PC with suitable USB ports, cooling and orderly shutdown. |
| 1 | Diagnostic interface | USB serial ELM327-compatible adapter supported by python-OBD. Verify Mode 01 support and the actual serial device path. |
| 1 | Display | Local HDMI/USB touchscreen **or** Android tablet. Verify mount, glare, charging, visibility and clearance of the OEM display, vents, controls and airbags. |
| 1 set | Power system for permanent installation | Approved accessory source, source-side fuse and holder, vehicle-rated wire, protected automotive DC/DC supply, and shutdown or low-voltage management. Use a rated USB-C PD output if required by the tablet. |
| 1 set | Mechanical protection | Locking connectors, correct terminals and crimp tooling, strain relief, abrasion sleeve, insulated enclosure and secured cable routing. |
| 1 optional | T-harness | Matched mating connectors, populated one-to-one pass-through and vendor pin schedule for the exact radio, market and amplifier configuration. |
| 1 optional | CAN receiver | Galvanically isolated USB CAN interface with verified hardware silent operation, compatible physical layer, Linux SocketCAN support and switchable or absent termination. Verify it remains silent during boot, disconnect and power loss. |
| 1 optional | CAN branch | Vehicle-compatible twisted pair and matching crimp terminals. Length, reference and shielding follow the engineering drawing. |
| 1 optional | Private tablet link | Local trusted network and SSH client with port forwarding. A separate network is unnecessary for a directly attached display. |
| 1 set | Commissioning tools | Matching Honda electrical manual, detached-harness breakout board, multimeter, suitable isolated differential measurement equipment and diagnostic reader. |

**Power sizing.** Add the maximum simultaneous host, screen, adapter and accessory loads. Estimate input current as total output watts divided by minimum design input volts and converter efficiency. Include inrush, crank behavior, temperature derating, reverse polarity, jump-start and load-dump protection. The installer must select protection from the wire ampacity, source limits and converter specification. No generic fuse value is assigned. Do not draw tablet or computer power from radio signal pins. Check shutdown and key-off current after factory modules enter sleep.

## Auxiliary tablet options · Android and Kali NetHunter

Retain the factory stereo and mount the tablet independently. A current Android browser is sufficient for the dashboard. NetHunter is optional for a local terminal. Keep the USB adapters and telemetry process on the Linux host to avoid depending on Android USB permissions, CAN drivers or simultaneous host-mode charging.

| Candidate | Intended role | Compatibility boundary |
|---|---|---|
| Samsung Galaxy Tab A9, 8.7 inches | Compact browser display where space is tight | Measure the actual enclosure and mount first. NetHunter Rootless is a possible separate terminal environment, untested here. No full NetHunter kernel claim. |
| Samsung Galaxy Tab A9+, 11 inches | Larger parked Data Lab and session comparison view | Check clearance, OS support and charging under load. Browser-first configuration. |
| Galaxy Tab S4 Wi-Fi `gts4lwifi` or LTE `gts4llte` | Existing hardware for isolated bench evaluation | Kali lists legacy Oreo / Android 8.1 kernels for these exact variants. Treat them as legacy lab options. A listing does not establish USB CAN support or current security updates. |

**Tablet connection.** The server listens on the host loopback address. On the Linux host, start `bash launch.sh` and confirm the dashboard loads locally. If the host already has an SSH server configured on a trusted private network, run the following from a compatible tablet terminal with OpenSSH. Replace the example account and hostname, verify the host key, and leave the tunnel open.

```bash
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:18765:127.0.0.1:8765 user@fk8-host.local
```

Open [the forwarded dashboard](http://127.0.0.1:18765/) in the tablet browser. An SSH client with local port forwarding can use the same addresses. Confirm the session shows **SIMULATED** first, then verify the OBD source while parked. Closing the SSH session stops forwarding. Do not expose the unauthenticated bridge to the public internet. The stock radio remains the audio and camera interface. Direct factory-screen projection and steering-wheel integration have not been implemented.

## CAN activity check · Linux only

Use a dedicated, verified silent receiver independently of the OBD adapter. Set up the device on an isolated bench using its manufacturer's instructions. Select silent operation **before** attaching it to a live network. The utility cannot enforce electrical silence or prevent another program from transmitting. It never changes link settings, selects a bitrate or opens a dashboard port.

```bash
ip -details link show dev can0
python3 can_activity.py --interface can0 --seconds 10
```

Requires Python 3.10+, Linux SocketCAN and iproute2. Substitute the actual interface. The tool accepts an active virtual CAN interface for bench testing or an UP classical CAN interface reporting only `LISTEN-ONLY` and `ERROR-ACTIVE`. It checks the interface before and after observation and refuses unknown output formats. The report includes the interface, mode, elapsed time, frame count and observed frames per second. Remote requests and error frames are excluded. No arbitration IDs or payloads are written to disk. A zero count cannot establish the cause of missing data. A nonzero count cannot establish which signals are present.

**Gauge data policy.** Continue to use supported OBD PIDs for the dashboard. For future raw CAN integration, document the authorized signal definition, network, identifier format, length, endianness, signedness, scaling, offset, units, validity flags and expiry. Compare against an independent reference across operating conditions before displaying a decoded signal. Keep unverified or stale values unavailable.

## Fitment record and handover

| Required evidence | Current status |
|---|---|
| Vehicle and radio | 2017 Civic Type R FK8, factory head unit, owner confirmed |
| Market, audio options, head-unit part number | Pending vehicle inspection |
| Honda drawing number, revision, connector IDs and face orientation | Pending matching service data |
| CAN-H / CAN-L cavities, network type, speed, permitted branch | Unverified. Do not populate branch terminals yet. |
| Harness supplier, part number, pass-through and isolation test | Pending bench inspection |
| DC/DC rating, fuse, wire size, sleep current and return location | Pending measured electrical design |
| Direct CAN decode and OEM display output | Outside this release |

Before installation, record baseline audio, camera, steering-wheel controls, warning lamps and stored DTCs. Repeat with the pass-through alone, then with the auxiliary system powered, then with its power removed. Verify startup, shutdown, network sleep, absence of new faults and normal factory behavior at each stage. If any baseline changes, stop, restore the original connectors using Honda procedures and investigate before further use.

## Engineering references

- [Honda ServiceExpress](https://techinfo.honda.com/rjanisis/logon.aspx) and [independent repair guide](https://techinfo.honda.com/rjanisis/pubs/Web/SvcExp_QS.pdf) — US service information. Select equivalent market-specific service data for other vehicles.
- [Texas Instruments isolated CAN design notes](https://www.ti.com/lit/an/slla486c/slla486c.pdf) — bus branches, isolation and termination. [Automotive battery input protection](https://www.ti.com/tool/TIDA-01167) covers supply transients.
- [Linux SocketCAN](https://docs.kernel.org/networking/can.html) and [PEAK listen-only behavior](https://www.peak-system.com/documentation/API/PCAN-Basic.Net/html/3e5e1a2d-b990-4cc6-9908-001585cd3871.htm) — driver and controller behavior. Verify the specific interface independently.
- [Kali NetHunter editions](https://www.kali.org/docs/nethunter/), [Rootless](https://www.kali.org/docs/nethunter/nethunter-rootless/), [device kernel matrix](https://nethunter.kali.org/kernels.html) and [Samsung tablet dimensions and specifications](https://news.samsung.com/global/samsung-galaxy-tab-a9-and-galaxy-tab-a9-entertainment-and-productivity-engineered-for-everyone).

