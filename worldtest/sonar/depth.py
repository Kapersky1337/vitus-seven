"""Join published boat soundings to the same 100 m optical-screen cells."""
import argparse
import csv
import gzip
import io
import json
from pathlib import Path

import numpy as np
from pyproj import Transformer
from shapely import contains_xy, transform
from shapely.geometry import shape

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TARGETS = {"viedma": "RGI60-17.05076", "upsala": "RGI60-17.00172"}


def load(name, verify):
    file = f"wgs84_{name}.csv"
    raw = gzip.decompress((HERE / (file + ".gz")).read_bytes())
    if verify:
        import requests
        url = f"https://zenodo.org/api/records/7112456/files/{file}/content"
        r = requests.get(url, timeout=60)
        r.raise_for_status()
        if raw != r.content:
            raise ValueError(f"Online source differs from frozen copy of {file}")
    points = np.loadtxt(io.BytesIO(raw), delimiter=",", encoding="utf-8-sig")
    return points[np.isfinite(points).all(axis=1) & (points[:, 2] > 0)]


def join(site, obs, cells):
    epsg, x, y, _ = site["cfg"]
    i0, j0 = site["native_origin_rc"]
    p, q = Transformer.from_crs(4326, epsg, always_xy=True).transform(obs[:, 1], obs[:, 0])
    ri = np.floor((y-q)/100).astype(int) + i0
    cj = np.floor((p-x)/100).astype(int) + j0
    inside = None
    if site["id"] == TARGETS["viedma"]:
        source = json.loads((ROOT / "viedma-source.json").read_text())
        project = Transformer.from_crs(3857, epsg, always_xy=True).transform
        geom = transform(shape(source["outline"]), project, interleaved=False)
        inside = contains_xy(geom, p, q)
    with np.load(ROOT / "tiles" / (site["id"] + ".npz")) as z:
        t, e, w, n = [z[k].astype(float) for k in ("t", "e", "w", "n")]
    predicted = site["water_m"] - (w - n - t)
    valid = (t > 0) & (t < 1e4) & np.isfinite(predicted)
    out = []
    for row in cells:
        if row["id"] != site["id"]:
            continue
        i, j = int(row["row"]), int(row["col"])
        keep = (ri == i) & (cj == j)
        if not keep.any():
            continue
        ii, jj = i-i0, j-j0
        cx, cy = x + 100*jj + 50, y - 100*ii - 50
        r = np.hypot(p[keep]-cx, q[keep]-cy)
        h = obs[keep, 2]
        est = predicted[ii, jj]
        delta = np.median(h) - est
        inner = int(row["interior3x3"])
        worst = None
        if inner:
            block = np.s_[ii-1:ii+2, jj-1:jj+2]
            assert valid[block].all()
            # Deliberately conservative stress case. This is not an interval.
            worst = 0.963*h.min() - 10 - (predicted[block] + e[block]).max()
        out.append({
            "id": site["id"], "row": i, "col": j, "lon": row["lon"], "lat": row["lat"],
            "n": len(h), "rgi_inside_n": int(inside[keep].sum()) if inside is not None else "",
            "nearest_center_m": round(float(r.min()), 2),
            "within25m_n": int((r <= 25).sum()), "interior3x3": inner,
            "predicted_depth_m": round(float(est), 3),
            "survey_min_m": float(h.min()), "survey_median_m": round(float(np.median(h)), 3),
            "survey_max_m": float(h.max()), "survey_minus_model_m": round(float(delta), 3),
            "stress_m": round(float(worst), 3) if inner else ""
        })
    return out


def main(online):
    sites = json.loads((ROOT / "sites.json").read_text())
    with (ROOT / "cells.csv").open() as f:
        cells = list(csv.DictReader(f))
    results = []
    for name, rid in TARGETS.items():
        source = load(name, online)
        site = next(s for s in sites if s["id"] == rid)
        rows = join(site, source, cells)
        results.extend(rows)
        print(name, len(source), "positive positions,", sum(r["n"] for r in rows), "matched")
        interior = [r for r in rows if r["interior3x3"]]
        tight = [r for r in interior if r["within25m_n"] and r["n"] >= 5]
        for label, part in [("all", rows), ("interior", interior), ("tight", tight)]:
            a = np.array([r["survey_minus_model_m"] for r in part])
            print(label, len(part), "median", np.median(a), "range", a.min(), a.max(),
                  "over 100 m", (a > 100).sum())
        print("interior stress >100 m", sum(r["stress_m"] > 100 for r in interior))
    with (HERE / "depth.csv").open("w", newline="") as f:
        out = csv.DictWriter(f, fieldnames=results[0], lineterminator="\n")
        out.writeheader()
        out.writerows(results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true")
    main(parser.parse_args().online)
