#!/usr/bin/env python3
"""Copy an exported V7 browser journal into the V10/V11 maintenance database."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from maintenance_store import MaintenanceStore


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("vehicle_id")
    parser.add_argument("journal_export", type=Path)
    parser.add_argument("--vehicle-description", help="Create vehicle record if it does not already exist")
    args = parser.parse_args()
    if not args.journal_export.is_file():
        parser.error("Export file does not exist")
    store = MaintenanceStore(args.database)
    try:
        if not store.db.execute("SELECT 1 FROM vehicles WHERE id=?", (args.vehicle_id,)).fetchone():
            if not args.vehicle_description:
                parser.error("Vehicle is absent; supply --vehicle-description to create it")
            store.vehicle(args.vehicle_id, args.vehicle_description)
        print(json.dumps(store.import_browser_journal(args.vehicle_id,
                                                     args.journal_export.read_text(encoding="utf-8")), indent=2))
    finally:
        store.close()


if __name__ == "__main__":
    main()
