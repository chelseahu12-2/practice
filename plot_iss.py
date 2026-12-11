"""Plot the ISS path recorded by iss_tracker.py and save it as a PNG.

Draws two maps side by side: the whole world, with the path's location
boxed, and a close-up of the path itself.
"""

import csv

import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib

matplotlib.use("Agg")  # render straight to a file, no window
import matplotlib.pyplot as plt

INPUT_FILE = "iss_positions.csv"
OUTPUT_FILE = "iss_path.png"
ZOOM_MARGIN_DEGREES = 6

TRACK_COLOR = "#d62728"


def read_positions(path):
    times, lats, lons = [], [], []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            times.append(row["time_utc"])
            lats.append(float(row["latitude"]))
            lons.append(float(row["longitude"]))
    if not lats:
        raise SystemExit(f"No readings found in {path}")
    return times, lats, lons


def add_base_map(ax):
    ax.add_feature(cfeature.OCEAN, facecolor="#dbe9f6")
    ax.add_feature(cfeature.LAND, facecolor="#f2efe9")
    ax.add_feature(cfeature.COASTLINE, linewidth=0.6, edgecolor="#555555")
    ax.add_feature(cfeature.BORDERS, linewidth=0.3, edgecolor="#999999")


def draw_track(ax, lats, lons, **style):
    # Geodetic lines follow the curve of the Earth and wrap correctly at ±180°.
    ax.plot(lons, lats, transform=ccrs.Geodetic(), color=TRACK_COLOR, **style)


def main():
    times, lats, lons = read_positions(INPUT_FILE)
    lon_min, lon_max = min(lons), max(lons)
    lat_min, lat_max = min(lats), max(lats)

    fig = plt.figure(figsize=(14, 6))

    # Left: world view, with a box around the area shown on the right.
    world = fig.add_subplot(1, 2, 1, projection=ccrs.PlateCarree())
    world.set_global()
    add_base_map(world)
    draw_track(world, lats, lons, linewidth=2.5)
    world.plot(
        [lon_min - ZOOM_MARGIN_DEGREES, lon_max + ZOOM_MARGIN_DEGREES,
         lon_max + ZOOM_MARGIN_DEGREES, lon_min - ZOOM_MARGIN_DEGREES,
         lon_min - ZOOM_MARGIN_DEGREES],
        [lat_min - ZOOM_MARGIN_DEGREES, lat_min - ZOOM_MARGIN_DEGREES,
         lat_max + ZOOM_MARGIN_DEGREES, lat_max + ZOOM_MARGIN_DEGREES,
         lat_min - ZOOM_MARGIN_DEGREES],
        transform=ccrs.PlateCarree(), color="#333333", linewidth=1,
    )
    world.set_title("Where the ISS was")

    # Right: close-up of the path, one dot per reading.
    zoom = fig.add_subplot(1, 2, 2, projection=ccrs.PlateCarree())
    zoom.set_extent(
        [lon_min - ZOOM_MARGIN_DEGREES, lon_max + ZOOM_MARGIN_DEGREES,
         lat_min - ZOOM_MARGIN_DEGREES, lat_max + ZOOM_MARGIN_DEGREES],
        crs=ccrs.PlateCarree(),
    )
    add_base_map(zoom)
    draw_track(zoom, lats, lons, linewidth=1.5, marker="o", markersize=4)
    zoom.plot(lons[0], lats[0], "o", color="#2ca02c", markersize=9,
              transform=ccrs.PlateCarree(), label=f"Start  {times[0][11:19]} UTC")
    zoom.plot(lons[-1], lats[-1], "s", color="#1f1f1f", markersize=8,
              transform=ccrs.PlateCarree(), label=f"End  {times[-1][11:19]} UTC")
    gridlines = zoom.gridlines(draw_labels=True, linewidth=0.3, color="#aaaaaa")
    gridlines.top_labels = gridlines.right_labels = False
    zoom.legend(loc="lower right")
    zoom.set_title(f"ISS path: {len(lats)} readings")

    fig.suptitle(f"International Space Station position, {times[0][:10]}", fontsize=14)
    fig.tight_layout()
    fig.savefig(OUTPUT_FILE, dpi=150)
    print(f"Saved plot to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
