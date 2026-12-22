# Hardware validation record

No Pi 5, 2017 FK8, radio, ELM327, isolated CAN interface, Cobra RAD 480i, FlashPro, or NetHunter tablet was connected for this release. All physical compatibility is **hardware untested**.

## Factory head unit

Honda's [ServiceNews A16040B](https://static.nhtsa.gov/odi/tsbs/2020/MC-10171735-0001.pdf) explicitly says to leave the empty 12-pin audio-unit service cavity disconnected. The existing connector A/E hypotheses are research candidates only. No radio-side terminal numbers, orientation, amplifier option, market fitment, or CAN network were verified. Obtain the exact Honda ServiceExpress electrical drawing and radio part number before any harness is built. The proposed T-harness must pass every occupied OEM circuit straight through with auxiliary equipment unplugged and unpowered. Restore the OEM plug if any factory function changes.

The [AiM FK8 sheet](https://www.aim-sportline.com/download/ecu/stock/honda/Honda_Civic_Type_R_FK8_2017-2021_100_eng.pdf) is a diagnostic-connection research reference; it does not establish radio wiring. The 2017–2019 and 2020–2021 descriptions must not be conflated. The sheet could not be fetched for independent review in this environment.

## Power and radio continuity gate

Record exact market, VIN-specific configuration privately, head-unit part number, amplifier option, connector-view direction, connector keys, wire functions, approved source, fuse, converter rating, worst-case host/tablet/adapter load, key-off draw, crank behavior, and shutdown delay. No fuse or terminal selection is installation ready. Ignition sensing hardware is optional and absent by default.

## Tablet and receiver gate

The [Kali Rootless guide](https://www.kali.org/docs/nethunter/nethunter-rootless/) documents a userspace option. The [NetHunter kernel list](https://nethunter.kali.org/kernels.html) must be matched to the exact tablet model, Android version, and kernel before claiming full support. The Pi retains every vehicle interface. Cobra's direct alert protocol has no documented integration here; an advertisement from `ble_probe.py` is not an alert feed.
