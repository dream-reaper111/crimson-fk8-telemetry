# Crimson FK8

![Owner's red 2017 Civic Type R FK8](docs/owner-fk8.webp)

## V9 development branch

This branch keeps the standalone dashboard and simulator while adding a local SQLite recorder for the read-only bridge. The car photo above is extracted without alteration from the original HTML. The vehicle installation, radio harness, Cobra alert protocol, and tablet hardware are still unverified. See [the V9 implementation report](docs/V9_IMPLEMENTATION_REPORT.md) and [unimplemented features](docs/V9_UNIMPLEMENTED_FEATURES.md) before selecting hardware.

Run the original dashboard with `bash launch.sh`. For a persistent local recording, start the bridge in one terminal and run `python3 datalog.py --database sessions/fk8.sqlite --rate 2` in another. Stop with Ctrl+C. Run `python3 scripts/session_tool.py sessions/fk8.sqlite` to list session IDs and `python3 scripts/session_tool.py sessions/fk8.sqlite --session ID --format csv --output /tmp/fk8.csv` to export one. These are bridge snapshots: slower PIDs may repeat across rows. The session statistics count a repeated source timestamp once.

On a Raspberry Pi 5 running 64-bit Raspberry Pi OS, `bash scripts/install_raspberry_pi.sh` creates a private loopback systemd user service. It starts without an OBD adapter until one is configured. `python3 scripts/system_health.py` reports local host resources. `bash scripts/uninstall_raspberry_pi.sh` removes the service while retaining recordings. The scripts have passed syntax and software checks but have not been run on a Pi.

The V9 [architecture](docs/V9_ARCHITECTURE.md), [hardware validation](docs/V9_HARDWARE_VALIDATION.md), and [test results](docs/V9_TEST_RESULTS.md) record the implementation boundary. [Browser screenshots at 1280×720](docs/v9-browser-1280.png), [800×480](docs/v9-browser-800.png), and [portrait 600×1024](docs/v9-browser-portrait.png) show the default simulator view.

I’m building this for my 2017 Civic Type R. I want to keep the factory radio, see what the car is doing on a second screen, and take a log home without leaving a laptop in the passenger seat.

![Night Run running on simulated data](docs/night-run.png)

## How I want it mounted

I want the Honda radio to work even when the Pi is unplugged and the tablet is at home. The plan is a Raspberry Pi 5 tucked behind the dash with a removable Android tablet running Kali NetHunter. The tablet opens the gauges in a browser and gives me a terminal for checking the Pi while parked.

![Factory radio, removable T-harness, Raspberry Pi 5 and Kali NetHunter tablet](docs/piggyback.png)

**The dashed amber line is the part I still need to verify.** A matching T-harness would sit between the factory loom and the occupied radio socket. All the original connections would pass through. If Honda’s wiring diagram confirms a suitable network there, a short branch could feed an isolated, silent USB CAN receiver on the Pi. The current CAN utility only counts frames.

The gauges get their data from the USB OBD-II adapter. The tablet connects to the Pi over private Wi-Fi, so it can come out without disturbing a single radio wire. The Pi and tablet have their own protected power feeds. Nothing in this setup puts video on the factory screen.

[Installer notes](docs/installation.md) · [Full-size diagram](docs/piggyback.png) · [Diagram source](docs/piggyback.dot)

## Try it

Open **FK8_R_Telemetry.html** in a browser. It starts in the simulator. Pick **Road**, open **Data Lab**, record a few seconds and export the JSON. **Compare** can overlay two runs on the same time axis.

For the local server, run `bash launch.sh` from the project folder and open [localhost](http://127.0.0.1:8765). Python 3.10 or newer is enough for the simulator.

## The hardware I’d use

The Pi stays with the car and the tablet comes out. A USB lead handles the vehicle data. Wi-Fi carries the dashboard. That leaves Bluetooth free for testing accessories.

| Part | Job |
| --- | --- |
| Raspberry Pi 5, 4 GB | Run the Python server and background logger. The board has dual-band 802.11ac Wi-Fi, Bluetooth 5.0 and BLE. |
| High-endurance microSD, 64 GB | Raspberry Pi OS Lite 64-bit and local logs. Copy important runs off the card. |
| Vented enclosure and active cooler | Keep the Pi secured and check temperatures under load before mounting it in the car. |
| USB serial OBD-II adapter supported by python-OBD | Read standard PIDs from the diagnostic socket. RPM, speed and coolant temperature are the first channels I’d check. |
| Android tablet with Kali NetHunter and removable mount | The Galaxy Tab A9 and A9+ are browser candidates. Check the exact Android build before choosing a NetHunter edition. Check clearance around the vents, controls and airbags before choosing a size. |
| Protected vehicle supply and shutdown controller | For a permanent Pi 5 installation, budget for a regulated 5 V / 5 A USB-C supply with compatible power negotiation and cable. Size the tablet charger separately. |
| Matched radio T-harness, pending fitment | Verify the occupied connector, head-unit part number, market and amplifier option before ordering. Keep the accessory branch unpopulated until verified. |
| Optional isolated USB CAN interface | Count frames on a verified silent interface. This is a separate experiment from OBD logging. |

The Pi is a proposed build. The software tests run on Linux. I haven’t verified the Pi, the tablet or an in-car installation together.

## Where the wires go

For the 2017 car I’d start under the steering column and leave the radio plugged in. [AiM’s FK8 connection sheet, section 2.1](https://www.aim-sportline.com/download/ecu/stock/honda/Honda_Civic_Type_R_FK8_2017-2021_100_eng.pdf#page=2) shows the diagnostic connector for the 2017–2019 Type R. Here’s my redraw of the socket face.

![Looking into the FK8 vehicle socket with the wide edge up. Pin 6 is CAN high and pin 14 is CAN low.](docs/fk8-dlc.png)

| Vehicle socket | Signal | Connection |
| --- | --- | --- |
| 6 | CAN-H | High side of the pair inside the keyed adapter |
| 14 | CAN-L | Low side of the same pair |

Use a complete plug-in adapter. The Pi connects to the USB end. **Never connect these lines or vehicle battery voltage directly to Pi GPIO.** The numbers above apply only to the diagnostic socket. AiM’s cable colors belong to its own cable.

```text
2017 FK8 diagnostic socket ── USB OBD-II adapter ── Pi 5
                                                    ├── local log files
                                                    ├── Wi-Fi + SSH ── tablet browser
                                                    └── BLE scan ── advertised names and services

Factory wiring loom ────────────────────────────── Honda radio
Separate fused supply ── protected converter ───── Pi USB-C
```

### Behind the factory radio

**Leave the empty 12-pin service cavity alone.** Honda [ServiceNews A16040B, version 3](https://static.nhtsa.gov/odi/tsbs/2020/MC-10171735-0001.pdf) covers 2016–2020 Civics with Display Audio. A plug that fits there can damage the gauge module’s dimming circuit.

A future T-harness would go **between the existing occupied plug and its matching radio socket**. Factory circuits pass straight through. The accessory branch stays unpopulated until the market, radio part number, amplifier option and Honda connector drawing agree. I haven’t confirmed a suitable CAN pair at this radio. The diagnostic socket pin numbers are no help behind the dash.

[Harness concept and power diagram](docs/canbus.png) · [Electrical checks, tablet options and installer notes](docs/installation.md) · [Honda service information for US cars](https://techinfo.honda.com/rjanisis/logon.aspx)

## Raspberry Pi setup

Start on the bench with a suitable Pi supply. In [Raspberry Pi Imager](https://www.raspberrypi.com/documentation/computers/remote-access.html), set a username, a hostname such as `fk8-pi`, Wi-Fi credentials and an SSH public key. Copy this folder to the Pi. From inside the folder, run:

```bash
sudo apt update
sudo apt install python3-venv bluez
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-obd.txt -r requirements-ble.txt
bash launch.sh
```

### Wi-Fi display

Put the Pi and tablet on the same trusted network. A phone hotspot can work if it allows clients to reach one another. In a tablet SSH client, forward local port `18765` to `127.0.0.1:8765` on the Pi. With OpenSSH, replace `youruser` with the username you chose:

```bash
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:18765:127.0.0.1:8765 youruser@fk8-pi.local
```

Verify the Pi’s host key and keep the tunnel open. On the tablet, open [the dashboard](http://127.0.0.1:18765/). If the hostname fails, try the Pi’s private IP. For this build I’d use the NetHunter terminal for SSH and the Android browser for the gauges. Stock Android with an SSH client is a fallback. [Check the exact NetHunter device and kernel](https://nethunter.kali.org/kernels.html) before installing. No tablet CAN driver is needed for this arrangement. The Python server listens only on loopback, so there’s no need to publish a port on the router.

### BLE and the Cobra RAD 480i

From a second terminal on the Pi, in the same project folder:

```bash
source .venv/bin/activate
python ble_probe.py --match Cobra --match RAD480 --seconds 10
```

The scan prints matching advertised names and service UUIDs. A match tells you the Pi can see an advertisement. It doesn’t pair the detector or read alerts. An empty result can simply mean the advertised name didn’t match. The radar page still needs a separate adapter for live events. [Cobra’s supported app is Drive Smarter](https://www.cobra.com/pages/drive-smarter-app).

### Logging from the car

With the car parked, stop the simulator server with Ctrl+C. Find the USB adapter with `ls -l /dev/serial/by-id/`. Substitute its actual serial path below. The adapter sends diagnostic queries, so this connection is active even when all you do is read values.

```bash
source .venv/bin/activate
bash launch.sh --obd-port /dev/ttyUSB0
```

Switch the dashboard to **OBD**. Unsupported channels stay blank. For a local log that can keep running if the tablet drops off Wi-Fi, start this in another Pi terminal:

```bash
python3 datalog.py --output "fk8-$(date +%Y%m%d-%H%M%S).jsonl" --seconds 1800 --rate 1
```

That file is a diagnostic log. Use **Data Lab → Export JSON** for browser replay. [The full guide](docs/guide.md) covers the recorder, Hondata CSV import, receiver feeds and parked trouble-code scans.

## Other model years

| Car | What needs checking |
| --- | --- |
| 2017 FK8 | Project car. The diagram above covers its diagnostic connector. Bench and vehicle checks are still separate. |
| 2018–2019 FK8 | AiM groups these years with 2017 for its OBD connection. Check the actual PID list and radio before reusing a configuration. |
| 2020–2021 FK8 | AiM lists a different connection for its powertrain data stream in section 2.2. Test standard OBD support independently. |
| FL5 Civic Type R | Separate development target. [Hondata documents a different setup for its own equipment](https://www.hondata.com/help/flashpro/can_bridge.htm). No FL5 wiring or signal profile has been validated here. |
| Later models | Start a new profile with the model year, market, connector drawing and captured reference readings. Leave unknown channels blank. |

## What I’d build next

- **Radio harness fit check.** Match the radio label to Honda’s connector view, then bench-check each pass-through conductor. Leave the loom stock if there’s no suitable branch.
- **Tablet removal test.** Disconnect the NetHunter tablet mid-log on the bench. Check that the Pi keeps recording, then reconnect and confirm the radio still works with the Pi powered down.

- **Parked startup and shutdown.** Test a clean shutdown on ignition loss and check battery draw after the car goes to sleep.
- **Offline Wi-Fi.** Give the Pi its own private access point so the tablet can reconnect without a phone. Check that a dropped connection leaves the local log intact.
- **BLE accessories.** Start with a documented sensor. Record units, timestamps and disconnects before putting a value on the dash. The Cobra still needs a verified alert interface.
- **Vehicle profiles.** Compare a saved FK8 run with independent readings before adding later models. Publish a separate wiring reference for each verified fitment.

## Development

```bash
python3 -m unittest discover -s tests -v
node tests/test_ui.cjs
```

The UI test uses a mock browser. The [Pi 5 specifications](https://www.raspberrypi.com/products/raspberry-pi-5/) cover wireless and power requirements. The [installation notes](docs/installation.md) include the silent CAN check and electrical references.

The dashboard and preview contain my car photo. Keep personal logs and credentials out of Git. Font licenses are in [licenses](licenses/).
