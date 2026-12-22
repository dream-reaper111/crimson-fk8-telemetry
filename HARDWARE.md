# Hardware

The proposed host is a Raspberry Pi 5 with 64-bit Raspberry Pi OS, secured cooling, high-endurance storage, a protected 5 V power design, and an ELM327-compatible USB serial adapter. The tablet is a separate display over an SSH tunnel. All physical installation is pending bench and vehicle validation.

An optional isolated CAN receiver must be provably silent in hardware and configured listen-only before contact with a verified vehicle network. `can_activity.py` only counts data frames. No radio connector assignment is installation ready. [Hardware validation record](docs/V9_HARDWARE_VALIDATION.md) and [existing installation notes](docs/installation.md) contain the detailed gates.
