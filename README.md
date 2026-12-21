# Crimson FK8 · Night Run

An offline telemetry dashboard built around a red Honda Civic Type R FK8. Night Run puts speed, RPM and gear beside the car. Switch to Overview for the photo, X-ray and 3D views, or open Data Lab to record and compare sessions.

![Night Run dashboard with simulated gauges and a red FK8 against the neon skyline](docs/night-run.png)

## Start the dashboard

Open **FK8_R_Telemetry.html** directly for the simulator. For the local bridge, run the following from the project directory with Python 3.10 or newer.

```bash
bash launch.sh
```

Open [the local dashboard](http://127.0.0.1:8765). Stop the server with Ctrl+C. The simulator needs no hardware or Python packages.

## Publish the downloaded ZIP on Pop!_OS

The release ZIP includes the owner's vehicle photo in both the HTML and preview. The publisher creates a **private** repository under the active GitHub.com account. It tests the project, commits only listed release files, pushes main and checks the remote commit ID. If GitHub CLI needs authentication, follow its browser sign-in instructions. Use the intended GitHub account.

```bash
cd ~/Downloads
unzip -n Crimson_FK8_GitHub.zip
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
