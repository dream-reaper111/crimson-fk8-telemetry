# CRIMSON FK8 V8 / Night Run

Open FK8_R_Telemetry.html to start in the simulated Night Run cockpit. Choose Idle, Road or Track while parked. Pause freezes the simulator and the animated scene. FX controls decorative motion. Select Overview for the original photo, X-ray and rotating schematic. The Night Run button returns to the new view. Live OBD lock switches to the standard instruments. The photo and original bridge are retained. Sharing the package also shares the photo.

The separate preview PNG shows the Night Run canvas at a simulated instant. The skyline, sun, lighting, reflections and wheel accents are illustrative. Numeric gauges follow the chosen source. Extra desktop and phone canvas renders were checked outside a browser. Physical devices and browser layout remain unverified. The following sections describe retained functionality and earlier versions.

# CRIMSON // FK8 — NEON RED V7 / COMMAND DECK

An original, standalone auxiliary motorsport telemetry dashboard for the 2017–2021 FK8 Honda Civic Type R. This version is a simulator and an experimental, read-only standard OBD-II bridge. It is not an OEM instrument replacement, production vehicle device, or tuning utility.

## V7 — original graphical crimson command deck

Inspired by the supplied 370Z video’s graphic density, not an exact reproduction of that interface. This version retains the exact user-supplied FK8 photo and adds a red command strip with live micrographs, an animated holographic overlay, mixture gauges, temperature visualization, GPS trace, session comparison, service journal, and integration bay. Six extra pages (16 total); **DENSE** toggles the compact cockpit, and the existing fullscreen control remains. Responsive styling targets the dashboard, tablet, desktop and ultrawide; actual browser rendering is not verified.

### Mixture / Hondata
- AFR, lambda and raw knock-count channels join the recorder (31 total). Simulation values are illustrative. For standard OBD live sessions these stay unavailable unless the explicit normalized external adapter is enabled and supplying fresh data. No lambda-to-AFR conversion, real knock interpretation, or safe tune target is inferred.
- Export a datalog from FlashProManager and open **Mixture**, select the CSV, explicitly map its time column and seconds/milliseconds, then map any AFR ratio, lambda ratio, and knock-count columns. Choose **Analyze CSV**. No assumed manufacturer column names or interpretation, no native FlashPro binary reader. Historical CSV output stays separate from live signals.
- A local authorized source may atomically write JSON snapshots to a regular local file. Run the server as:

```bash
python3 server.py --hondata-file ./hondata-feed.json
```

Then enable the local adapter on Mixture. Example normalized contract (the timestamp **must be refreshed**):

```json
{"schema":1,"profile":"hondata","source":"TEST","timestamp":0,"fields":{"afr":14.7,"lambda":1.0,"knock":0}}
```

For a bench-only exercise, run `python3 hondata_demo_feed.py --path ./hondata-test.json` in one terminal and `python3 server.py --hondata-file ./hondata-test.json` in another. The Mixture adapter status and raw values are explicitly marked TEST, not live ECU data.

The bridge accepts TEST or EXTERNAL; mark generated data TEST. Provide only verified raw knock counts, not correction, voltage or control values; omit unavailable channels or use null. Test feeds remain separate and never populate OBD live mixture fields. EXTERNAL means third-party reported, not independently authenticated. Status expires after three seconds. Snapshot source, timestamp and values are retained separately in JSON/CSV exports and background JSONL logs. No direct FlashPro proprietary protocol or Cobra BLE alert decoder is implemented.

Official context: https://www.hondata.com/help/flashpro/on_board_datalogging.htm and https://www.hondata.com/forum/viewtopic.php?t=18687. Cobra's supported Drive Smarter app: https://www.cobra.com/pages/drive-smarter-app.

### Read-only parked DTC scan
Stop the regular OBD server and any other application using the adapter. Park, secure the vehicle and confirm that it is safe to query standard diagnostic data. Run (choose your actual adapter path):

```bash
python3 read_dtc.py --obd-port /dev/ttyUSB0 --output dtc-report.json --parked-confirm
```

This separate CLI validates standard Mode 01 speed and Mode 03 GET_DTC command identifiers, refuses if speed is not confirmed zero, queries only supported commands with force=False, and writes a new JSON report without overwriting. It never clears codes, changes settings, or transmits custom CAN frames. Import the report on **Service**. The app displays historical reported codes, not a full vehicle diagnosis or a guarantee of no faults. The main continuous polling worker remains Mode 01-only. Reference: https://python-obd.readthedocs.io/en/latest/Command%20Tables/.

### Thermal, GPS, comparison and maintenance
- Thermal: existing temperature signals mapped to illustrative color positions over your actual photo. The scale does not represent a thermal camera, physical heat distribution, or safety thresholds.
- GPS Track: opt-in browser geolocation, intended only for closed-course use. Configure while stationary, enable GPS, set the start/finish point and leave its 45 m rearm area. A return within 20 m after at least 30 seconds completes an approximate geofence lap. Only fresh fixes with reported accuracy at most 15 m are accepted; gaps over 10 seconds invalidate the active finish point. GPS is not an electronic timing transponder. Location stays in local tab memory; exported lap CSV contains lap numbers/times only. No coordinates uploaded. Permission, compatible GPS, secure browser context and device required; untested on physical hardware. Stop GPS before closing.
- Compare: select two exported V1/V2 JSON sessions (or copy the current completed session into A/B). Select channel, overlay elapsed-time traces and inspect snapshot statistics. Different source types are labeled; no comparison deltas are inferred, no GPS lap alignment.
- Service: manually record dated service entries, odometer and optional user-entered next-due mileage. Local browser storage and JSON export. No automatic OEM intervals, diagnosis, or maintenance mandates.
- Links: source status and integration limitations. Existing receiver profiles, local BLE discovery tool and receiver adapter contract remain.

### Verification
Automated backend tests and mock DOM/canvas UI tests cover supported read-only OBD commands, parked DTC read, stale/malformed receiver and Hondata feeds, import validation, GPS calculations, recorder and 16 pages. Chromium executable unavailable in build environment; real rendering, browser storage/GPS, actual FlashPro, physical OBD, and Cobra connection/alert decoding are not proven. Keep the OEM dashboard and actual detector alerts available. No app or controller operation while driving.

## V6 — Data Lab and flight recorder

Open **Data Lab** on the navigation bar. Enter a session name, choose 1, 2 or 5 Hz, and start the recorder. Stop to export, replay, or explicitly save to the local browser archive. The program captures at most 9,000 snapshots and 30 minutes; the requested snapshot rate is not the underlying ECU PID update rate. Background tabs, sleeping devices and delays can reduce the actual recorded rate; the analysis shows the achieved rate. Configure only while parked. During live OBD motion, the existing screen locks remain in place; recording already started can continue without interaction.

- Full-session graph with a selectable channel, inspection cursor, minimum, sample mean, maximum and coverage. Time gaps and unavailable samples are not interpolated. Statistics are snapshot statistics, not independent ECU measurement statistics.
- Source and per-channel quality retained; optional per-channel ECU sample age **at bridge snapshot**, bridge timestamp and capture timestamp are stored. Distinct source/status labels are kept for receiver reports, including bench tests and disconnected states.
- Automatic timeline of reported snapshot state/band changes (not actual counts of separate RF detections), manual bookmarks, and a receiver snapshot view at the inspection cursor.
- JSON v2 export/import and CSV (raw original-unit telemetry columns, quality, sample ages, band counts and maximum reported intensity). Older v1 JSON sessions remain importable; no receiver snapshot or age data are invented for legacy sessions.
- Save up to five completed sessions explicitly using IndexedDB on a compatible browser. The local archive is tied to the browser profile and origin, may be unavailable in file previews/private mode, and can be cleared by the browser; always export important sessions. No cloud sync. No silent eviction.
- Replays turn off the live receiver page feed to avoid mixing live alerts with saved vehicle telemetry; historical receiver data is available in Data Lab.
- The existing original vehicle photo, cyberpunk cockpit and read-only OBD/receiver bridge are preserved. The radar scene now invokes its actual circular band renderer.

### Optional background logger (local Linux/Python)

This writes a separate JSON Lines diagnostic log independent of browser lifetime. Start the local server using the desired explicit OBD port and/or receiver snapshot path (see previous instructions). Then, in another terminal from this directory:

```bash
python3 datalog.py --output fk8-session-001.jsonl --rate 1 --seconds 1800
```

The logger makes fixed loopback GET requests, preserves source status/timestamps and explicit errors, and flushes each line to disk. It never overwrites an existing file. The JSONL log is a separate diagnostic format, not directly replayable in the browser; browser JSON/CSV exports remain available for session replay and analysis. The tool does not independently detect radar/laser, and it does not send ECU writes.

### Verification / limitations

Backend unit tests and dependency-free mock DOM/canvas JavaScript tests are included. A Chromium launch was attempted but the browser executable was missing; actual browser rendering, IndexedDB behavior and physical OBD/Cobra alert data remain unverified in the build environment. Actual hardware and authorized receiver alert adapter still required; no new ECU PIDs or proprietary detector drivers were added.

## V5 — NEON NOIR RX

The original FK8 photo and telemetry cockpit are preserved. V5 adds a more dramatic neon-red, magenta and cyan interface and a dedicated **Radar / Laser** page.

- Receiver profiles: **Cobra RAD 480i** (default), Uniden, Escort, Valentine One and generic.
- X, K, Ka and laser channels, intensity, event counts, signal history and animated circular band visualization.
- The circular graphic represents **bands**, not measured range, position or bearing.
- Sources: DEMO (synthetic), EXTERNAL (optional local adapter), OFF. Test and external feed status are separately identified. Stale, invalid, unavailable or mismatched data is cleared. A quiet feed is not evidence that the road is clear.
- No detector control, transmitter, interference or jamming capabilities. The software cannot directly sense RF or laser energy.

### Actual detector integration status

The Cobra RAD 480i supports its manufacturer's Drive Smarter Bluetooth connection. **A third-party alert protocol has not been verified**. V5 implements a common receiver adapter interface, not working proprietary Bluetooth drivers for Cobra, Uniden, Escort or Valentine One. Actual hardware integration requires a documented or otherwise authorized source of alert events and an adapter that writes the snapshot below. The profiles identify expected adapter sources, not proven compatibility with a particular model. Keep the actual detector's own alerts available; do not rely on this prototype while driving.

### Bench test on Linux

From the extracted package directory, in terminal 1:

```bash
python3 receiver_demo_feed.py --path ./receiver-test.json --profile cobra480i
```

In terminal 2, from the same directory:

```bash
python3 server.py --receiver-file ./receiver-test.json
```

Open http://127.0.0.1:8765/ and select **Radar / Laser → External adapter**, leaving the Cobra profile selected. The incoming feed is visibly marked TEST. Stop the test script with Ctrl+C; reports expire after three seconds.

### Receiver adapter contract

The optional local server exposes a read-only `GET /api/receiver` endpoint when configured with an explicit local snapshot path. An authorized adapter must atomically replace that file and update it even when there are zero reports. Use a fresh Unix timestamp (seconds), schema 1, and one of the five exact profile keys. Example **test** snapshot (replace timestamp at runtime):

```json
{"schema":1,"profile":"cobra480i","source":"TEST","timestamp":0,"reports":[{"band":"KA","strength":0.6,"direction":"UNKNOWN"}]}
```

Allowed profiles: cobra480i, uniden, escort, v1, generic. Source must be TEST for generated data, EXTERNAL only for real adapter-reported data. Band: X/K/KA/LASER; strength: normalized number from 0 to 1 or null for unavailable; direction: UNKNOWN/AHEAD/BEHIND/SIDE/LEFT/RIGHT, only from explicit receiver data. Use UNKNOWN when not supported. Maximum 16 reports; unavailable readings must not be invented. Timestamp must be fresh within 3 seconds. The bridge does not attest that external data is authentic; use a trusted local adapter.

### Optional BLE discovery (not a hardware driver)

On a stationary Linux computer with BLE enabled, install the optional Bleak dependency in an isolated environment:

```bash
python3 -m venv .ble-env
source .ble-env/bin/activate
python -m pip install -r requirements-ble.txt
python ble_probe.py --match Cobra --match RAD480 --seconds 10
```

This lists matching advertised names and service UUIDs only. It neither pairs with the detector nor subscribes to alerts. A device might not advertise a matching name or might require the manufacturer's app. BLE and physical receiver tests have not been performed.


## Retained V4 cyberpunk cockpit

- Original cyberpunk HUD styling with neon crimson/electric cyan, a midnight-blue interface, angular panel frames, custom embedded offline fonts and segmented instrument dials.
- Owner-photo X-ray mode combines the exact original FK8 photograph with a stylized red/cyan holographic mesh, perspective grid, animated scan sweep and technical linework.
- **FX** toggles additional decorative HUD glow, points and sweeps. Reduced-motion preferences default the effects off. When the experimental live OBD source locks controls, decorative effects are automatically suspended. Data-driven mechanical visualizations and the telemetry charts remain.
- **Cyberpunk** is the default theme; the existing other accent palettes remain selectable.
- All nine telemetry pages, four vehicle views, recording, playback, units, simulator and read-only OBD bridge remain. No new vehicle signals were added.
- The Barlow Condensed and DM Mono fonts are embedded for offline use. They are SIL Open Font License fonts; copies of their licenses are included in the HTML and in `licenses/`.

## V3 graphical cockpit

V3 preserves the original owner photograph and adds a more graphical display:
- Circular speedometer with actual unit-aware scale, segmented tachometer, RPM history, gear-selection track and mode track.
- Radial side gauges with numeric values and explicit source/availability labels.
- Graphic throttle, brake, boost and lateral acceleration strip.
- **X-ray** view uses the photo silhouette, a transparent original photo layer, an animated red mesh, illustrative engine/airflow paths and rotating wheel graphics. This is not a physical cutaway, scan, or traction estimator.
- Detailed illustrated moving engine pistons, compressor, clutch, gears and axle; gradient telemetry history plots.
- **Scan**, **Photo**, and **3D model** from V2 remain available. The photo and original approximate 3D model use the same source as V2.
- No new sensors, CAN messages, or vehicle measurements were added by this visual update. Unavailable signals remain blank.

## Crimson personal edition

This edition embeds the owner's original side-profile photograph inside the standalone HTML, without network requests or external image files. On the Overview page:

- **Scan** shows the actual photo with an animated red technical overlay, rotating wheel markers and source-aware boost/G-force readouts. The scan is a graphic effect, not a sensor or photogrammetric scan.
- **Photo** shows the same image isolated in the dashboard with no animated overlay.
- **3D model** shows a procedural approximation with red bodywork, bronze wheels, dark aero trim and a rear wing. Rotate left or right, spin, or reset the angle. The model is stylized, not a dimensionally accurate reconstruction of the user's exact car.
- The original photo is embedded in the file itself. Sharing the file or package also shares the photograph.

The black and crimson-red visual theme is the default. The other themes and all V1 telemetry functions remain. Front/rear views, precise wheel geometry, and specifications of modifications are not inferred from the one side photo. Vehicle sensor compatibility remains unverified.

## Quick start — no dependencies or car required

1. Extract the ZIP.
2. Open `FK8_R_Telemetry.html` in a modern Chromium, Firefox, or Edge browser.
3. Choose Idle, Road, or Track from Overview. Select any of the nine pages. Try the themes, unit toggle, fullscreen, pause, and recorder.

The standalone HTML runs entirely offline; it needs no internet, framework, API keys, account, or server. **SIMULATED** means all numbers are generated. The animated vehicle is a procedural, approximate FK8-inspired schematic, not a measured 3D scan or CAD model.

## Pop!_OS or Raspberry Pi

For the simulator, open the HTML, or launch the local HTTP service:

```bash
cd crimson-fk8-telemetry
chmod +x launch.sh
./launch.sh
```

Open **http://127.0.0.1:8765/**. The bridge binds only to local loopback. Stop it with Ctrl+C.

For fullscreen, use the ⛶ button or your browser's fullscreen command. The page adapts to a landscape touchscreen and also stacks the layout on narrow displays. A Raspberry Pi 4/5 with a compatible display is a planned target; actual Pi frame rate, latency, thermal behavior and display fit are unverified. Test the simulator on a bench first.

## Optional vehicle adapter (experimental)

Use only an appropriate, reputable ELM327-compatible USB serial OBD-II device; confirm the device path and compatibility with your specific adapter and model year. Install the optional Python dependency inside a virtual environment:

```bash
cd crimson-fk8-telemetry
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-obd.txt
ls /dev/ttyUSB* /dev/ttyACM* 2>/dev/null
python server.py --obd-port /dev/ttyUSB0
```

Replace the example path with the actual adapter serial path. Do not grant broad serial or system permissions. If needed, consult your OS documentation for access to the specific device.

While safely parked, open the browser and click **OBD**. On connection, standard sensor values appear only if supported by both the vehicle and the adapter/library. Unsupported and stale data remain unavailable. RPM and speed are prioritized; requests are serialized and limited to no more than about five per second. The UI can refresh faster than the sensor polling rate; repeated values are not additional measurements.

The bridge uses python-OBD's supported-command checks and a fixed Mode 01 current-data allowlist. It does not offer raw CAN transmission, actuator tests, ECU flashing, DTC clearing, or calibration writes. Standard diagnostic reads and adapter initialization necessarily send read requests. It is not a hardware-level receive-only CAN monitor.

Connected movement or an unknown live speed locks page and configuration controls; return to a safe stationary state to change them. Reloading the page starts in simulation. The factory gauges and warnings remain authoritative. Do not configure or interact with a touchscreen while driving; use closed-course data analysis after a session. For physical installation, use a professional automotive installer, fused appropriately rated power, proper mounting, enclosure, and thermal/ignition shutdown design. No live-car testing, hardware mounting, or automotive safety certification has been performed.

### Signal availability

| Signal | Simulator | Experimental OBD bridge |
|---|---|---|
| RPM, speed, throttle, load | Generated | Standard Mode 01 where supported |
| Coolant, intake, oil temperatures | Generated | Standard PID where supported, including optional oil temp |
| Manifold and ambient pressure | Generated | Standard PID where supported |
| Boost | Generated | Derived from fresh manifold minus barometric pressure only |
| Fuel level, fuel rate, fuel trims, ignition advance, voltage | Generated | Standard PID where supported |
| Gear, brake, steering, clutch, drive mode, oil pressure, engine power | Generated/illustrative | Not implemented; blank |
| Lateral/longitudinal G, grip model, route, lap time | Generated/illustrative | Not implemented; blank |
| Track GPS and external IMU | Simulated route only | No input driver yet |

Engine/piston, compressor, drivetrain, fuel and body graphics are illustrative. They are not physical simulations or exact component motion. The G plot's scale is illustrative, not a prediction of traction or a safety limit. No real tire-grip model is included. The track course, lap time, and distance are synthetic, not a measured GPS track.

## Recorder

Click **REC** while in simulation or while the vehicle bridge reports the car stationary and connected. It samples up to 5 Hz, stops automatically at 9,000 samples/30 minutes and stays in the current browser tab. Use Recorder to export JSON (replayable format) or CSV (analytics). A source change stops recording instead of blending sources. Export before closing the tab or beginning another recording. Import JSON exported by this program, then replay, pause, or seek. OBD recordings may repeat slow-updating readings; null/unavailable samples remain null. The elapsed time is recorded from the browser's monotonic clock. This is not an independently timestamped ECU recorder.

## Verification

Run the included standard-library server tests:

```bash
python3 -m unittest discover -s tests -v
```

The optional dependency-free Node.js logic/canvas smoke check:

```bash
node tests/test_ui.cjs
```

The packaged personal edition passed six Python tests, including actual loopback HTTP access, stale/unsupported data and read-only POST rejection, and a JavaScript mock DOM/canvas smoke test covering nine pages, photo, scan and X-ray views, graphical instruments, rotation and spin control, profile and unit switching, recording and replay, invalid import rejection, offline OBD handling and thousands of drawing operations.

The test environment lacks a functional Chromium executable; no actual browser visual or touch-screen inspection was possible. Real hardware and python-OBD installation/adapter communication have not been tested. This is a working prototype, not road-ready production software.

## Future versions

- Add model-year-specific, independently verified Honda enhanced data channels.
- Add an external GPS and calibrated IMU with time synchronization and real closed-course lap replay.
- Add estimated gear ratios based on verified gearing/tire configuration, marked as derived.
- Add ignition-aware power management and a hardware bench validation suite.
- Replace the procedural body schematic with an original licensed 3D FK8 model if desired.
- Test and tune on a Raspberry Pi and actual screen.

## Files

- `FK8_R_Telemetry.html` — self-contained dashboard and simulator
- `server.py` — local optional OBD signal bridge
- `launch.sh` — local Linux launcher
- `requirements-obd.txt` — optional adapter dependency
- `tests/` — verification tests

Reference: [python-OBD connection documentation](https://python-obd.readthedocs.io/en/latest/Connections/), [python-OBD project](https://github.com/dkg/python-OBD). Vehicle-specific compatibility is intentionally not asserted.
