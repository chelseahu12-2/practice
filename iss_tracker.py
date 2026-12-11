"""Record the International Space Station's position every 5 seconds for one minute.

Each reading is appended to iss_positions.csv as it arrives, so a partial run
still leaves usable data.
"""

import csv
import json
import time
import urllib.request
from datetime import datetime, timezone

API_URL = "http://api.open-notify.org/iss-now.json"
OUTPUT_FILE = "iss_positions.csv"
INTERVAL_SECONDS = 5
DURATION_SECONDS = 60


def fetch_position():
    """Return (unix_timestamp, latitude, longitude) for the ISS right now."""
    with urllib.request.urlopen(API_URL, timeout=10) as response:
        data = json.load(response)
    if data.get("message") != "success":
        raise ValueError(f"unexpected API response: {data}")
    position = data["iss_position"]
    return data["timestamp"], float(position["latitude"]), float(position["longitude"])


def main():
    readings = DURATION_SECONDS // INTERVAL_SECONDS
    start = time.monotonic()

    with open(OUTPUT_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["time_utc", "unix_timestamp", "latitude", "longitude"])

        for i in range(readings):
            try:
                ts, lat, lon = fetch_position()
                time_utc = datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()
                writer.writerow([time_utc, ts, lat, lon])
                f.flush()
                print(f"[{i + 1}/{readings}] {time_utc}  lat={lat:.4f}  lon={lon:.4f}")
            except Exception as e:
                print(f"[{i + 1}/{readings}] reading failed: {e}")

            # Sleep until the next 5-second mark, so slow requests don't cause drift.
            if i < readings - 1:
                next_at = start + (i + 1) * INTERVAL_SECONDS
                time.sleep(max(0, next_at - time.monotonic()))

    print(f"Saved readings to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
