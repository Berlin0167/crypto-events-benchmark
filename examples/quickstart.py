"""Quickstart: load the sample and compute average 1-day CAR by event type.

Run: python examples/quickstart.py (stdlib only, no pandas needed)
"""
import csv
import gzip
import os
import statistics
from collections import defaultdict

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVENTS = os.path.join(BASE, "data", "crypto_events_sample_20k.csv.gz")
IMPACT = os.path.join(BASE, "data", "event_impact_20k.csv.gz")


def read(path):
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def main():
    events = {int(r["event_id"]): r for r in read(EVENTS)}
    print(f"events: {len(events)}")

    by_type = defaultdict(list)
    for r in read(IMPACT):
        ev = events.get(int(r["event_id"]))
        if ev and r["car_1d"]:
            by_type[ev["event_type"]].append(float(r["car_1d"]))

    print("\nevent_type            n     mean car_1d, %")
    for t, vals in sorted(by_type.items(), key=lambda kv: -len(kv[1]))[:10]:
        print(f"{t:<20}{len(vals):>6}     {statistics.mean(vals):+.2f}")


if __name__ == "__main__":
    main()
