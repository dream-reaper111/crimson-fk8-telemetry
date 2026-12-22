# Compatibility

V10 software paths are tested on a Pop!_OS Linux host with Python 3.12 and Node. The standalone dashboard was rendered in Chromium at 800×480, 1280×720 and 600×1024. Pi 4/5, Android tablet, ELM327, silent CAN, GPS, Cobra and radio-harness behavior remain hardware untested. The six vehicle profile records remain experimental except the original FK8 development profile. See [the V10 matrix](docs/V10_FEATURE_MATRIX.md).

| Target | Software status | Physical status |
| --- | --- | --- |
| Pop!_OS / Linux | Python and Node suites pass | OBD/CAN hardware untested |
| Raspberry Pi OS 64-bit, Pi 5 | Installer and health scripts pass syntax checks | Pi hardware untested |
| Android browser | Standalone HTML and SSH tunnel approach | Device rendering untested |
| Kali NetHunter Rootless | SSH terminal documentation | Candidate tablets untested |
| Full NetHunter | No device claim | Match exact model and kernel against Kali list |
| 2017 FK8 | Default development profile, standard Mode 01 discovery | Vehicle and radio not tested |
| Later FK8, FL5, Si, Hatchback, Integra Type S | Disabled experimental profiles | No validated signals or wiring |
