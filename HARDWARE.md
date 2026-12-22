# Hardware selection record

Research checked 2026-12-22. No part in this table has been validated in the owner's FK8. All USD amounts below are **unquoted planning allowances**, not current vendor prices. Recheck stock, current list price, exact model, electrical ratings and local currency before purchase. The V11 readiness utility can test device recognition but cannot establish automotive electrical suitability.

| Item | Selection and validation requirement | Planning cost | Source |
| --- | --- | ---: | --- |
| Raspberry Pi 5, 4 GB | Primary host; 5 V / 5 A USB-C supply, cooling and 64-bit OS | quote required | [Pi 5 product brief](https://pip-assets.raspberrypi.com/categories/892-raspberry-pi-5/documents/RP-008348-DS-10-raspberry-pi-5-product-brief.pdf) |
| Raspberry Pi 4 Model B, 4 GB | Alternative host; 5 V / 3 A input and lower thermal/performance budget | quote required | [Pi 4 product brief](https://pip-assets.raspberrypi.com/categories/545-raspberry-pi-4-model-b/documents/RP-008344-DS-7-raspberry-pi-4-product-brief.pdf) |
| Automotive-rated power converter and shutdown controller | Select for measured load, crank, transient, reverse-polarity and key-off behavior | $80–250 allowance | [Power design research](docs/installation.md) |
| Fused distribution, rated wire and connectors | Select fuse from wire ampacity and approved source, not a generic value | $30–100 allowance | [Power design research](docs/installation.md) |
| Isolated USB CAN interface | SocketCAN driver and verified hardware silent/listen-only operation; optional | $150–400 allowance | [VScom isolated adapter example](https://www.vscom.de/datasheet/430_datasheet.pdf), [SocketCAN](https://docs.kernel.org/networking/can.html) |
| USB ELM327-compatible OBD adapter | Explicit serial path and python-OBD supported Mode 01 queries | $30–120 allowance | [python-OBD connection guide](https://python-obd.readthedocs.io/en/latest/Connections/) |
| USB GNSS receiver | NMEA or local gpsd support, reported accuracy and timestamp | $40–120 allowance | [gpsd documentation](https://gpsd.io/), [u-blox USB example](https://gnss.store/products/elt0084) |
| External SSD or high-endurance microSD | Capacity and write endurance for the chosen logging rate; test clean shutdown | $40–150 allowance | [Pi 5 storage interfaces](https://www.raspberrypi.com/products/raspberry-pi-5/) |
| Enclosure, cooler and optional touchscreen | Mounting, glare, thermal and cable retention check | $50–250 allowance | [Pi 5 accessories](https://www.raspberrypi.com/products/raspberry-pi-5/) |
| Private Wi-Fi and BLE | Pi-integrated radios are candidates; check cabin range and interference | included in Pi board | [Pi 5 brief](https://pip-assets.raspberrypi.com/categories/892-raspberry-pi-5/documents/RP-008348-DS-10-raspberry-pi-5-product-brief.pdf) |
| Android tablet | Removable browser/SSH client; exact NetHunter edition and mount check | quote required | [Kali kernel list](https://nethunter.kali.org/kernels.html) |
| Reversible radio T-harness | Exact market/radio/amplifier mating parts and continuity validation first | quote required | [Wiring gate](WIRING.md) |
| Cobra RAD 480i | Owner hardware; direct data API unavailable | already owned | [Cobra support](https://support.cobra.com/support/solutions/articles/47001286259-cobra-radar-detectors) |

The separate tablet charger must be included in the measured electrical load. No radio signal circuit is a Pi or tablet power source. An installer must calculate worst-case converter input current from measured output watts, minimum input voltage and converter efficiency, then select wire and protection using the actual supply and manufacturer data. The factory harness branch stays unpopulated until the matching Honda drawing and bench continuity test are complete.
