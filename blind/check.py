"""Recompute two raster-minus-ATL03 comparisons offline from the supplied arrays.

Run python blind/check.py from the release root. Dependencies are numpy, rasterio
and pyproj. IDs are zero-based (row, column) in the Alaska window and the
original Viedma grid. All distances are metres. No vertical corrections applied.
"""
import argparse
import csv
from pathlib import Path

import numpy as np
import rasterio
from pyproj import Transformer

HERE = Path(__file__).resolve().parent


def locate(x, y, west, north, shape):
    """Assign projected points to 100 m cells. West and north edges inclusive."""
    nr, nc = shape
    r = np.searchsorted(100 * np.arange(nr + 1) - north, -y, side="right") - 1
    c = np.searchsorted(100 * np.arange(nc + 1) + west, x, side="right") - 1
    inside = (r >= 0) & (c >= 0) & (r < nr) & (c < nc)
    return np.where(inside, r * nc + c, -1)


def tracks(directory, pattern, epsg, count):
    paths = sorted(directory.glob(pattern))
    if len(paths) != count:
        raise ValueError(f"Expected {count} input tracks matching {directory / pattern}")
    project = Transformer.from_crs(4326, epsg, always_xy=True)
    for path in paths:
        with np.load(path) as data:
            lat, lon, h = data["photons"].T
        x, y = project.transform(lon, lat, errcheck=True)
        yield path.stem, x, y, h


def groups(beams, bed, west, north, offset=(0, 0), east=0, up=0):
    """Summarize each beam independently. Shift only the photons in stress tests."""
    for beam, x, y, h in beams:
        ids = locate(x + east, y + up, west, north, bed.shape)
        order = np.argsort(ids)
        for idx, count in zip(*np.unique(ids, return_counts=True)):
            segment, order = order[:count], order[count:]
            if idx < 0 or not np.isfinite(bed.flat[idx]):
                continue
            r, c = divmod(int(idx), bed.shape[1])
            p10, med, p90 = np.quantile(h[segment], [.1, .5, .9])
            dx = x[segment] + east - (west + c * 100)
            yield dict(row=r + offset[0], col=c + offset[1], beam=beam,
                       photons=len(segment), p10_m=p10, median_m=med, p90_m=p90,
                       spread_m=p90 - p10, bed_m=bed.flat[idx],
                       gap_m=bed.flat[idx] - med,
                       west_min_m=dx.min(), east_min_m=100 - dx.max(),
                       west_max_m=dx.max(), east_max_m=100 - dx.min())


def save(path, records):
    if not records:
        raise ValueError(f"No data for {path}")
    with path.open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        for record in records:
            writer.writerow({k: f"{v:.6f}" if isinstance(v, float) else v
                             for k, v in record.items()})


def alaska(root, out):
    with rasterio.open(root / "radar/bed-window.tif") as src:
        if src.crs.to_epsg() != 3338 or tuple(src.transform)[:6] != (
                100, 0, src.bounds.left, 0, -100, src.bounds.top):
            raise ValueError("Expected north-up EPSG:3338 bed at 100 m resolution")
        bed, west, north = src.read(1), src.bounds.left, src.bounds.top
    with np.load(root / "laser/site_b.npz") as data:
        if len(data.files) != 5:
            raise ValueError("Expected five wet masks")
        wet = np.all([data[key][1] == 1 for key in data.files], axis=0)
    r, c = np.indices(wet.shape)
    project = Transformer.from_crs(32607, 3338, always_xy=True)
    x, y = project.transform(367505 + 10 * c, 6677395 - 10 * r, errcheck=True)
    ids = locate(x, y, west, north, bed.shape)
    total = np.bincount(ids[ids >= 0], minlength=bed.size)
    dry = np.bincount(ids[(ids >= 0) & ~wet], minlength=bed.size)
    beams = tracks(root / "crossing", "202?-*-gt*.npz", 3338, 8)
    passing, best = [], {}
    for g in groups(beams, bed, west, north):
        key = g["row"], g["col"]
        idx = np.ravel_multi_index(key, bed.shape)
        if total[idx] == 0 or dry[idx] or g["photons"] < 100 or g["spread_m"] > .5:
            continue
        g["mask_centres"] = total[idx]
        passing.append(g)
        if key not in best or g["median_m"] > best[key]["median_m"]:
            best[key] = g
    for g in passing:
        g["selected"] = int(g is best[g["row"], g["col"]])
    save(out / "alaska.csv", passing)
    print(f"Alaska: {len(passing)} passing beam-cells, {len(best)} unique cells.")
    report(list(best.values()))


def report(records):
    hits = [g for g in records if g["gap_m"] > 50]
    cells = {(g["row"], g["col"]) for g in hits}
    print(f"Gaps > 50 m: {len(hits)}. Distinct cells: {len(cells)}.")
    for g in sorted(hits, key=lambda record: -record["gap_m"]):
        print("  ({row},{col}) {beam} n={photons} gap={gap_m:.6f}".format(**g))


def viedma(root, world, out):
    with np.load(world / "tiles/RGI60-17.05076.npz") as tile:
        epsg, west, north, k = map(int, tile["cfg"])
        bed = tile["w"].astype(float) - tile["t"].astype(float)
        if bed.shape != (k, k):
            raise ValueError("Unexpected tile dimensions")
    for date in ("2026-05-23", "2022-05-20"):
        beams = list(tracks(root, f"{date}-gt*.npz", epsg, 2))
        sensitivity(date, beams, bed, west, north, out)


def sensitivity(date, beams, bed, west, north, out):
    trials = []
    for east in (0, -1, 1, -10, 10, -25, 25, -50, 50):
        for up in (0, -10, 10, -25, 25, -50, 50):
            results = list(groups(beams, bed, west, north, (469, 319), east, up))
            if (east, up) == (0, 0):
                save(out / f"viedma_{date[:4]}.csv", results)
                print(f"Viedma {date}: {len(results)} beam-cells with finite bed.")
                report(results)
            hits = [g for g in results if g["gap_m"] > 50]
            peak = max(results, key=lambda g: g["gap_m"])
            trials.append(dict(east_m=east, north_m=up, intersections=len(results),
                               hits=len(hits), cells=len({(g["row"], g["col"]) for g in hits}),
                               peak_row=peak["row"], peak_col=peak["col"],
                               peak_beam=peak["beam"], peak_n=peak["photons"],
                               peak_gap_m=peak["gap_m"]))
    save(out / f"viedma_{date[:4]}_shifts.csv", trials)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("alaska", "viedma", "worldtest", "out"):
        default = {"alaska": HERE.parent, "out": HERE}.get(name, HERE.parent / name)
        cli.add_argument("--" + name, type=Path, default=default)
    args = cli.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    alaska(args.alaska, args.out)
    viedma(args.viedma, args.worldtest, args.out)
