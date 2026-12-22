# Crimson FK8 · Night Run

An offline telemetry dashboard built around a red Honda Civic Type R FK8. Night Run puts speed, RPM and gear beside the car. Switch to Overview for the photo, X-ray and 3D views, or open Data Lab to record and compare sessions.

![Night Run dashboard with simulated gauges and a red FK8 against the neon skyline](docs/night-run.png)

## Technical dossier · 2017 Civic Type R FK8

**Keep the factory head unit in place.** Start with the diagnostic port and an auxiliary screen. The existing bridge can request supported readings without disturbing the radio. An optional T-harness can provide a reversible branch for a separate CAN receiver **only after the exact connector and circuit have been verified**.

| Path | What travels over it | Release status |
|---|---|---|
| Diagnostic connector → USB OBD-II → Linux | Standard Mode 01 requests and ECU replies. The adapter transmits queries even though the software only reads values. | Implemented in `server.py`. Actual PID support depends on the vehicle and adapter. |
| Factory loom → inline T-harness → original radio | Factory conductors continue to the original radio. An approved branch could expose a compatible network. | Proposed. No matching harness or CAN pair has been confirmed for this car. |
| Silent CAN receiver → SocketCAN | Counts received classical CAN data frames and reports the observed rate. | Separate Linux utility. No Honda payload decoding or connection to gauges. |
| Host → screen | Local browser or tablet over a private tunnel. | Existing dashboard. The factory display does not receive video from the CAN branch. |

### Wiring and signal paths

![System diagram showing the factory radio pass-through, separate diagnostic connection, optional silent CAN branch and protected power supply](docs/canbus.png)

[Open the schematic](docs/canbus.png) · [Editable Graphviz source](docs/canbus.dot)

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

### How the head-unit piggyback works

1. **Identify the equipment first.** The year and factory radio are known. Confirm sales market, head-unit label and part number, navigation and amplifier options, connector keys and actual cavity population. Keep the VIN out of the repository. Use the matching Honda electrical troubleshooting manual and connector views. Verify whether each view shows the terminal face or wire side.
2. **Check the network.** Confirm whether this connector has a suitable CAN pair at all. Record its network name, physical layer, bit rate and permitted branch topology. A radio-side network can be separated from powertrain traffic by a gateway. A speaker breakout can omit data conductors. If the pair or permissible branch is undocumented, **leave the radio connection stock** and use OBD.
3. **Fit the pass-through on the bench.** J1 mates with the original vehicle plug. J2 mates with the head unit. Match each factory circuit to its intended destination, including any shields, grounds, option circuits and unused cavities. Check continuity and isolation on the detached harness against the approved drawing. Keep separate coax, USB and other factory connectors in their original paths. No vehicle wires need to be cut.
4. **Add only the documented parallel branch.** Preserve the factory pair twist and polarity, keep the branch within the network designer's length budget, and leave the original bus termination intact. Do not insert a new terminator at the branch. Verify any isolated bus-side reference or shield connections from the specific interface manual. Do not use CAN-L as ground. Do not connect a generic high-speed transceiver to an unidentified network.
5. **Keep the radio independent.** The host never sits in series with the radio. With the auxiliary equipment unplugged or unpowered, factory continuity must remain intact. The branch supplies no tablet power, touchscreen input, video or CarPlay integration. Reverting to stock means removing the interposer and remating the original plug.
6. **Commission while parked.** Have a qualified installer follow the matching Honda power-down, SRS and trim procedures. Keep wiring away from restraint paths, pedals, moving controls and sharp edges. Do not probe restraint circuits or perform resistance tests on powered wiring.

### Hardware list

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

### Auxiliary tablet options · Android and Kali NetHunter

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

### CAN activity check · Linux only

Use a dedicated, verified silent receiver independently of the OBD adapter. Set up the device on an isolated bench using its manufacturer's instructions. Select silent operation **before** attaching it to a live network. The utility cannot enforce electrical silence or prevent another program from transmitting. It never changes link settings, selects a bitrate or opens a dashboard port.

```bash
ip -details link show dev can0
python3 can_activity.py --interface can0 --seconds 10
```

Requires Python 3.10+, Linux SocketCAN and iproute2. Substitute the actual interface. The tool accepts an active virtual CAN interface for bench testing or an UP classical CAN interface reporting only `LISTEN-ONLY` and `ERROR-ACTIVE`. It checks the interface before and after observation and refuses unknown output formats. The report includes the interface, mode, elapsed time, frame count and observed frames per second. Remote requests and error frames are excluded. No arbitration IDs or payloads are written to disk. A zero count cannot establish the cause of missing data. A nonzero count cannot establish which signals are present.

**Gauge data policy.** Continue to use supported OBD PIDs for the dashboard. For future raw CAN integration, document the authorized signal definition, network, identifier format, length, endianness, signedness, scaling, offset, units, validity flags and expiry. Compare against an independent reference across operating conditions before displaying a decoded signal. Keep unverified or stale values unavailable.

### Fitment record and handover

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

### Engineering references

- [Honda ServiceExpress](https://techinfo.honda.com/rjanisis/logon.aspx) and [independent repair guide](https://techinfo.honda.com/rjanisis/pubs/Web/SvcExp_QS.pdf) — US service information. Select equivalent market-specific service data for other vehicles.
- [Texas Instruments isolated CAN design notes](https://www.ti.com/lit/an/slla486c/slla486c.pdf) — bus branches, isolation and termination. [Automotive battery input protection](https://www.ti.com/tool/TIDA-01167) covers supply transients.
- [Linux SocketCAN](https://docs.kernel.org/networking/can.html) and [PEAK listen-only behavior](https://www.peak-system.com/documentation/API/PCAN-Basic.Net/html/3e5e1a2d-b990-4cc6-9908-001585cd3871.htm) — driver and controller behavior. Verify the specific interface independently.
- [Kali NetHunter editions](https://www.kali.org/docs/nethunter/), [Rootless](https://www.kali.org/docs/nethunter/nethunter-rootless/), [device kernel matrix](https://nethunter.kali.org/kernels.html) and [Samsung tablet dimensions and specifications](https://news.samsung.com/global/samsung-galaxy-tab-a9-and-galaxy-tab-a9-entertainment-and-productivity-engineered-for-everyone).

## Start the dashboard

Open **FK8_R_Telemetry.html** directly for the simulator. For the local bridge, run the following from the project directory with Python 3.10 or newer.

```bash
bash launch.sh
```

Open [the local dashboard](http://127.0.0.1:8765). Stop the server with Ctrl+C. The simulator needs no hardware or Python packages.

## Update an existing V8 checkout

If you already published the original V8 ZIP, use the accompanying patch from a clean checkout. Check the origin and branch before publishing. The patch updates only the README, diagram, CAN utility, tests and release manifest.

```bash
git status --short
git remote -v
git apply --check ~/Downloads/FK8_CANbus.patch &&
git apply --index ~/Downloads/FK8_CANbus.patch &&
sha256sum --check --quiet SHA256SUMS &&
python3 -m unittest discover -s tests -v &&
git diff --cached --stat
```

Review the staged changes. If they match the intended update, run `git commit -m "Document 2017 FK8 harness and add passive CAN activity check" && git push`. If the patch check fails, preserve local edits and compare against the full ZIP.

## Publish a new repository on Pop!_OS

The release ZIP includes the owner's vehicle photo in both the HTML and preview. The publisher creates a **private** repository under the active GitHub.com account. It tests the project, commits only listed release files, pushes main and checks the remote commit ID. If GitHub CLI needs authentication, follow its browser sign-in instructions. Use the intended GitHub account.

```bash
cd ~/Downloads
mkdir -p fk8-can-release && cd fk8-can-release
unzip -n ../Crimson_FK8_CANbus.zip
cd crimson-fk8-telemetry
bash publish.sh
```

Install missing prerequisites with `sudo apt install git gh unzip python3 coreutils`. Node.js is optional for the UI smoke test. For a name collision, use `bash publish.sh crimson-fk8-v8` from the extracted directory. If a push fails after repository creation, rerun with the same name to resume. The publisher is for the original ZIP, not subsequent edits or GitHub clones.

## Record a session

1. Select **Idle**, **Road** or **Track** in the simulator.
2. Open **Data Lab**, choose 1, 2 or 5 snapshots per second, then start recording.
3. Stop the recording and export JSON for replay or CSV for analysis. The limit is 30 minutes or 9,000 snapshots. Sensor updates may be slower.
4. Open **Compare** to overlay two exported sessions by elapsed time.

## Hardware and privacy

Configure while parked and keep factory instruments available. The initial readings are simulated. The optional OBD-II bridge polls supported standard signals. The separate parked diagnostic reader requests stored codes without clearing them. The thermal view is illustrative. GPS lap timing is approximate and intended for closed courses.

Cobra RAD 480i and Hondata live data require external adapters. Direct proprietary Bluetooth and FlashPro drivers are unavailable. Hondata CSV import and simulated receiver feeds are included. See the [hardware, logging and testing guide](docs/guide.md) for configuration.

Keep exported logs, location data and service records private. The release excludes generated logs and credentials. Inspect staged files before any future push. Embedded font licenses are in [licenses](licenses/).

## Tests

```bash
python3 -m unittest discover -s tests -v
node tests/test_ui.cjs
```

The JavaScript suite uses a simulated DOM and canvas. Physical devices and browser compatibility require separate checks.
