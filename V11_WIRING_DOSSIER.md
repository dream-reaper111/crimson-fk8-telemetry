# 2017 FK8 factory Display Audio integration dossier

This is an engineering reference for the owner's red 2017 FK8. It is **not** an installation pinout. The factory radio, camera, audio, amplifier if fitted, climate controls, steering controls and safety networks must continue functioning with the auxiliary computer absent or powered down. The diagram in [docs/diagrams/v11-wiring.mmd](docs/diagrams/v11-wiring.mmd) represents that continuity requirement.

## Verified reference and open identifiers

American Honda's [ServiceNews on the empty 12-pin cavity](https://static.nhtsa.gov/odi/tsbs/2020/MC-10171735-0001.pdf) covers 2016–20 Civic Display Audio and says not to insert a plug into that cavity. The cavity remains disconnected. It is a separate feature from occupied OEM harness connectors.

[Honda service information](https://techinfo.honda.com/rjanisis/logon.aspx) requires authorized access and exact vehicle lookup. Matching factory electrical troubleshooting drawings, the actual radio part number, market and amplifier configuration were not available in this workspace. [AiM's FK8 ECU connection sheet](https://www.aim-sportline.com/download/ecu/stock/honda/Honda_Civic_Type_R_FK8_2017-2021_100_eng.pdf) is a candidate data-interface reference, not authorization for a radio connector pinout. The [CivicX service PDF](https://www.civicx.com/forum/servicemanual/SM_39.pdf) is secondary research; it cannot establish the owner's exact configuration by itself. Authorized ALLDATA records were not accessible here.

No connector A/E assignment, orientation, wire color, fuse tap, or terminal number is installation-ready. Existing candidate references stay unverified. No generic Civic drawing should be substituted for the specific FK8.

## Protected auxiliary architecture

The Pi should receive power from a separately fused, protected automotive supply with overvoltage, reverse-polarity, cranking and load-dump ratings verified against the actual product datasheet. An external controller should hold power long enough for a clean filesystem flush and then disconnect the auxiliary load. `power_controller.py` expresses an ON/OFF/UNKNOWN state machine; it has no GPIO or vehicle control output and defaults to disabled. A physical implementation requires bench validation before enabling `protected_hardware`.

The optional passive CAN branch needs galvanic isolation or another verified protective interface and a genuinely listen-only adapter. The application does not configure the vehicle bus or transmit frames. The USB OBD adapter is a separate diagnostic-query path. Neither path should be connected through an assumed radio terminal.

The tablet is removable and communicates through a private HTTPS/WSS link or SSH tunnel. It is not part of a factory radio or safety circuit. A factory display integration has not been designed or validated.

## Before a physical installation

1. Record exact VIN-derived market, radio part number, amplifier option, connector shell identifiers and matching factory diagram under authorized access.
2. With the proposed T-harness disconnected from auxiliary loads, verify end-to-end continuity and insulation for every occupied OEM circuit against the matching drawing. Do not probe a safety network with an unverified tool.
3. Measure auxiliary current across boot, steady load, shutdown and cranking bench profiles; choose fuse and wire size from the protected supply datasheet and installation standard.
4. Bench test power loss, undervoltage, thermal shutdown and storage recovery with the Pi isolated from the vehicle.
5. Confirm the radio, camera, audio, steering, climate and factory warnings behave normally before and after the auxiliary unit is disconnected.
6. Roll back by removing the inline auxiliary harness and restoring the original factory connector mating. Verify continuity and full factory function again.

No physical step above was executed in this release.
