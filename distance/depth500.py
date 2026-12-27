"""Recalculate the half-kilometre comparison directly from survey rows and grid tiles."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from pyproj import Transformer
from scipy.ndimage import maximum_filter, minimum_filter
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "worldtest"
IDS = {"Viedma": "RGI60-17.05076", "Upsala": "RGI60-17.00172"}


def read(path):
    with (ROOT / path).open() as stream:
        return list(csv.DictReader(stream))


def write(name, rows):
    with (HERE / (name + ".csv")).open("w", newline="") as stream:
        w = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def val(n):
    return round(float(n), 4)


def profiles(name, raw, east, north, row, col, matched, predicted, i0, j0):
    """Longest endpoint separation among runs in archive order. No timing inferred."""
    idx = np.flatnonzero(matched & (raw[:, 2] >= 500))
    step = np.hypot(np.diff(east), np.diff(north))
    cut = np.flatnonzero((np.diff(idx) > 1) | (step[idx[:-1]] > 20)) + 1
    runs = np.split(idx, cut)
    run = max(runs, key=lambda r: np.hypot(east[r[-1]]-east[r[0]], north[r[-1]]-north[r[0]]))
    length = np.r_[0., np.cumsum(step[run[:-1]])]
    return [dict(site=name, line=k+1, path_m=val(s), east_m=val(east[k]), north_m=val(north[k]),
                 lon=raw[k, 1], lat=raw[k, 0], row=row[k]+i0, col=col[k]+j0,
                 sonar_m=raw[k, 2], model_m=val(predicted[row[k], col[k]]))
            for k, s in zip(run, length)]


def chains(name, raw, east, north, matched):
    """Geometric support regardless of archive order. No interpolation between records."""
    hit = matched & (raw[:, 2] >= 500)
    xy = np.unique(np.column_stack((east[hit], north[hit])), axis=0)
    tree = cKDTree(xy)
    for radius in (10, 20, 25, 50):
        edges = tree.query_pairs(radius, output_type="ndarray")
        g = csr_matrix((np.ones(len(edges)), edges.T), shape=(len(xy), len(xy)))
        count, groups = connected_components(g, directed=False)
        p = xy[groups == np.bincount(groups).argmax()]
        yield dict(site=name, max_step_m=radius, unique_points=len(xy), components=count,
                   largest_points=len(p), largest_east_span_m=val(np.ptp(p[:, 0])),
                   largest_north_span_m=val(np.ptp(p[:, 1])))


def site_tables(name, rid, outputs):
    site = next(s for s in json.loads((ROOT / "sites.json").read_text()) if s["id"] == rid)
    epsg, x, y, width = site["cfg"]
    i0, j0 = site["native_origin_rc"]
    with np.load(ROOT / "tiles" / (rid + ".npz")) as tile:
        t, e, w, n = [tile[k].astype(float) for k in ("t", "e", "w", "n")]
    predicted = site["water_m"] + n + t - w
    screen = np.zeros((width, width), bool)
    for r in read("cells.csv"):
        if r["id"] == rid:
            screen[int(r["row"])-i0, int(r["col"])-j0] = True
    interior = minimum_filter(screen, 3, mode="constant", cval=False)
    valid = (t > 0) & (t < 10000) & np.isfinite(predicted + e)
    assert valid[screen].all()
    worst = maximum_filter(np.where(valid, predicted + e, -np.inf), 3, mode="constant", cval=-np.inf) + 10
    raw = np.loadtxt(ROOT / "sonar" / f"wgs84_{name.lower()}.csv.gz", delimiter=",", encoding="utf-8-sig")
    east, north = Transformer.from_crs(4326, epsg, always_xy=True).transform(raw[:, 1], raw[:, 0])
    row = np.floor((y - north) / 100).astype(int)
    col = np.floor((east - x) / 100).astype(int)
    inside = (row >= 0) & (col >= 0) & (row < width) & (col < width) & (raw[:, 2] > 0)
    matched = np.zeros(len(raw), bool)
    matched[inside] = screen[row[inside], col[inside]]
    outputs["sequences"].extend(profiles(name, raw, east, north, row, col, matched, predicted, i0, j0))
    outputs["links"].extend(chains(name, raw, east, north, matched))
    records = []
    for i, j in np.unique(np.column_stack((row[matched], col[matched])), axis=0):
        k = np.flatnonzero(matched & (row == i) & (col == j))
        dx, dy = east[k] - x - 100*j - 50, north[k] - y + 100*i + 50
        dist = np.hypot(dx, dy)
        h = raw[k, 2]
        med = np.median(h)
        # Equal weight for each occupied 10 m subcell, irrespective of repeat passes.
        square = np.floor((dx + 50)/10)*10 + np.floor((dy + 50)/10)
        reduced = np.median([np.median(h[square == a]) for a in np.unique(square)])
        strict = interior[i, j] and len(k) >= 5 and dist.min() <= 25
        stress = interior[i, j] and h.min()*.963 >= 500 and worst[i, j] < 500
        records.append(dict(site=name, row=i+i0, col=j+j0, n=len(k), n500=int((h >= 500).sum()),
                            interior=int(interior[i, j]), tight=int(strict), nearest_m=val(dist.min()),
                            sonar_min_m=val(h.min()), sonar_median_m=val(med), sonar_max_m=val(h.max()),
                            model_m=val(predicted[i, j]), bins10=len(np.unique(square)),
                            balanced_m=val(reduced), low_m=val(h.min()*.963),
                            high_m=val(worst[i, j]) if interior[i, j] else "", survives=int(stress)))
    outputs["matched"].extend(records)
    a = np.array([r["sonar_median_m"] for r in records])
    b = np.array([r["model_m"] for r in records])
    for threshold in range(100, 901, 25):
        outputs["thresholds"].append(dict(site=name, threshold_m=threshold, matched=len(a),
                                          sonar=int((a >= threshold).sum()), model=int((b >= threshold).sum()),
                                          both=int(((a >= threshold) & (b >= threshold)).sum()),
                                          model_all_screened=int((predicted[screen] >= threshold).sum())))
    print(name, "screened", screen.sum(), "model maximum", val(predicted[screen].max()))
    for label in ("all", "interior", "tight"):
        q = [r for r in records if label == "all" or r[label]]
        counts = dict(cells=len(q), records=sum(r["n"] for r in q), deep_records=sum(r["n500"] for r in q),
                      sonar=sum(r["sonar_median_m"] >= 500 for r in q),
                      balanced=sum(r["balanced_m"] >= 500 for r in q),
                      all_deep=sum(r["sonar_min_m"] >= 500 for r in q),
                      model=sum(r["model_m"] >= 500 for r in q),
                      stress=sum(r["survives"] for r in q) if label != "all" else "")
        print(label, counts)
        outputs["counts"].append(dict(site=name, subset=label, **counts))
    # Require positive thickness and finite uncertainty at every point in wider tests.
    for width in (1, 3, 5, 7, 11):
        complete = minimum_filter(valid, width, mode="constant", cval=False)
        high = maximum_filter(np.where(valid, predicted + e, -np.inf), width, mode="constant", cval=-np.inf) + 10
        sample = [r for r in records if r["interior"] and complete[r["row"]-i0, r["col"]-j0]]
        for cutoff in (400, 450, 475, 500, 525, 550, 600):
            survivors = [r for r in sample if r["sonar_min_m"]*.963 >= cutoff
                         and high[r["row"]-i0, r["col"]-j0] < cutoff]
            outputs["stress"].append(dict(site=name, side_cells=width, cutoff_m=cutoff, complete=len(sample),
                                           surviving=len(survivors), tight=sum(r["tight"] for r in survivors)))
    # Count the occupied blocks across all possible alignments on the 100 m lattice.
    for size in (3, 5, 10):
        for label in ("sonar", "stress"):
            points = [(r["row"], r["col"]) for r in records
                      if (r["survives"] if label == "stress" else r["sonar_median_m"] >= 500)]
            counts = [len({((i+u)//size, (j+v)//size) for i, j in points})
                      for u in range(size) for v in range(size)]
            outputs["blocks"].append(dict(site=name, group=label, side_m=size*100, phases=size**2,
                                          cells=len(points), min_blocks=min(counts), max_blocks=max(counts)))


def main():
    result = {key: [] for key in ("matched", "counts", "sequences", "links", "blocks", "thresholds", "stress")}
    for name, rid in IDS.items():
        site_tables(name, rid, result)
    original = {(r["id"], int(r["row"]), int(r["col"])): r for r in read("sonar/depth.csv")}
    assert len(result["matched"]) == len(original) == 488
    for r in result["matched"]:
        ref = original[IDS[r["site"]], r["row"], r["col"]]
        assert abs(r["model_m"] - float(ref["predicted_depth_m"])) < .001
        assert abs(r["sonar_median_m"] - float(ref["survey_median_m"])) < .001
        assert r["interior"] == int(ref["interior3x3"])
    for name, rows in result.items():
        write(name, rows)


if __name__ == "__main__":
    main()
