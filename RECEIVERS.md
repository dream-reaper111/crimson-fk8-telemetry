# Radar and laser receiver ingress

The Cobra RAD 480i is the owner's primary receiver. Cobra's [Drive Smarter support page](https://support.cobra.com/support/solutions/articles/47001286259-cobra-radar-detectors) identifies the RAD 480i as a supported app device. It does not publish an alert data API for this project, so direct Pi integration remains blocked. `ble_probe.py` can discover advertisements but cannot read alerts.

`receiver.py` accepts only recent, bounded, documented external JSON snapshots with an explicit Cobra, Escort, Uniden, Valentine One or generic profile. It preserves X/K/Ka/laser, reported strength and reported direction, and rejects stale or invalid input. It never infers range, bearing or identity. The dashboard has a separate clearly marked demo mode. No jamming, interference or receiver control is implemented.
# V11 event history

`receiver_store.py` captures only fresh `EXTERNAL_FEED` and explicitly marked `TEST_FEED` reports, deduplicates identical alerts, and retains band, intensity, direction and timestamp. `scripts/receiver_record.py` polls a configured authorized feed file; it does not talk to a detector. Cobra's [Drive Smarter support](https://support.cobra.com/support/solutions/articles/47001286259-cobra-radar-detectors) lists the RAD 480i as supported in its app, but does not publish an alert-event interface for this project. Direct RAD 480i Bluetooth alert decoding remains blocked. Nothing in the dashboard should be interpreted as detector range or bearing unless the authorized feed explicitly supplies a supported direction.
