# Removable Android tablet

The Pi retains OBD, CAN, GPS and local recording. The tablet needs only a modern browser and SSH client. The loopback dashboard and optional authenticated WebSocket stream can both be reached through SSH port forwards. The browser's **Links** page accepts an enrolled token for live read-only stream data; the Pi keeps recording independently of the tablet. The WebSocket stream has separate enrollment and certificate requirements for direct `wss://` use.

[Kali's Rootless guide](https://www.kali.org/docs/nethunter/nethunter-rootless/) covers stock unrooted Android. The [kernel list](https://nethunter.kali.org/kernels.html) includes legacy Android 8.1 entries for Galaxy Tab S4 Wi-Fi `gts4lwifi` and LTE `gts4llte`; it does not establish current security support. A9/A9+ remain browser and Rootless candidates, with no full NetHunter kernel claim. Check the exact model, Android version, mount, screen glare and charging before purchase.
