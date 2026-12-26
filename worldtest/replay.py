"""Reconstruct the paired-season optical screen from the frozen numerical subset."""

import csv
import json
from pathlib import Path

import numpy as np
from pyproj import Transformer
from scipy import ndimage as nd

HERE = Path(__file__).resolve().parent


def write(name, rows):
    with (HERE / name).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def water(q, s, limit=450, radius=1, largest=True):
    m = q & (s < limit)
    if largest:
        labels, n = nd.label(m)  # 4-connectivity
        counts = np.bincount(labels.ravel())[1:]
        if n == 0 or counts.max() < 250:
            return np.zeros_like(m)
        m = labels == (1 + counts.argmax())
    return nd.minimum_filter(m, 2 * radius + 1, mode="constant") if radius else m


def coarse(fine):
    return fine.reshape(70, 5, 70, 5).all((1, 3))


def annual_pair(scenes, masks):
    selected = []
    for year in ["2025", "2026"]:
        ids = [i for i, s in enumerate(scenes) if s["day"].startswith(year)]
        winner = max(ids, key=lambda k: int(masks[k].sum()))
        assert masks[winner].any()
        selected.append(winner)
    assert sorted(selected) == [i for i, s in enumerate(scenes) if s["selected"]]
    return selected


def compute(site):
    with np.load(HERE / "tiles" / (site["id"] + ".npz")) as z:
        q, s, t, e, w, n = [z[k] for k in ("q", "s", "t", "e", "w", "n")]
        assert z["cfg"].tolist() == site["cfg"]
    scenes = site["scenes"]
    masks = np.array([water(qq, ss) for qq, ss in zip(q, s)])
    selected = annual_pair(scenes, masks)
    model = (t > 0) & (t < 1e4) & np.isfinite(w) & np.isfinite(n)
    ok = model & coarse(masks[selected].all(axis=0))
    ref = site["water_m"]
    if ref is None:
        assert not ok.any(), "Missing level for screened cells"
    d = w.astype(float) - n - t - (ref or 0)

    def screen(**opts):
        filtered = [water(q[i], s[i], **opts) for i in selected]
        return model & coarse(np.logical_and.reduce(filtered))

    raw = screen(largest=False, radius=0)
    connected = screen(radius=0)
    inner = nd.minimum_filter(model, 3, mode="constant")
    full = nd.minimum_filter(ok, 3, mode="constant")
    low = screen(limit=250)
    high = screen(limit=650)
    wide = screen(radius=5)
    support = np.sum([coarse(m) for m in masks], axis=0)

    def count(mask):
        return int((mask & (d > 50)).sum()) if ref is not None else ""

    stats = {
        "id": site["id"],
        "name": site["name"],
        "date1": scenes[selected[0]]["day"],
        "date2": scenes[selected[1]]["day"],
        "ref_m": ref,
        "eligible": int(ok.sum()),
        "median_m": round(float(np.median(d[ok])), 2) if ok.any() else "",
        "max_m": round(float(d[ok].max()), 2) if ok.any() else "",
        "above0": int((ok & (d > 0)).sum()) if ref is not None else "",
        "raw_gt50": count(raw),
        "connected_gt50": count(connected),
        "gt50": count(ok),
        "gt100": int((ok & (d > 100)).sum()) if ref is not None else "",
        "dn250_gt50": count(low),
        "dn650_gt50": count(high),
        "water100m_gt50": count(wide),
        "model3x3_gt50": count(ok & inner),
        "interior3x3_gt50": count(full),
        "interior3x3": int(full.sum()),
    }
    cells = []
    epsg, x, y, _ = site["cfg"]
    coord = Transformer.from_crs(epsg, 4326, always_xy=True)
    r0, c0 = site["native_origin_rc"]
    for i, j in zip(*np.where(ok)):
        lon, lat = coord.transform(x + j * 100 + 50, y - i * 100 - 50)
        cells.append(
            {
                "id": site["id"],
                "row": r0 + i,
                "col": c0 + j,
                "lon": round(lon, 7),
                "lat": round(lat, 7),
                "h_wgs84": round(float(w[i, j]), 3),
                "geoid": round(float(n[i, j]), 3),
                "ice": round(float(t[i, j]), 3),
                "ice_unc": round(float(e[i, j]), 3),
                "ref_m": ref,
                "excess_m": round(float(d[i, j]), 3),
                "model3x3": int(inner[i, j]),
                "interior3x3": int(full[i, j]),
                "water100m": int(wide[i, j]),
                "dates_passed": int(support[i, j]),
                "scenes_tested": len(scenes),
            }
        )
    return stats, cells, ok, d, masks, selected


def main():
    records = json.loads((HERE / "sites.json").read_text())
    rows, cells, tests = [], [], []
    for site in records:
        result, out, ok, d, masks, _pair = compute(site)
        rows.append(result)
        cells.extend(out)
        if site["name"] == "Viedma":
            flags = ok & (d > 50)
            for meta, mask in zip(site["scenes"], masks):
                m = coarse(mask)
                tests.append(
                    {
                        "scene": meta["id"],
                        "day": meta["day"],
                        "selected": int(meta["selected"]),
                        "eroded_pixels": mask.sum(),
                        "original_flags_passed": int((flags & m).sum()),
                        "peak_passed": int(
                            m[np.unravel_index(np.where(ok, d, -np.inf).argmax(), d.shape)]
                        ),
                    }
                )
    write("summary.csv", rows)
    write("cells.csv", cells)
    write("viedma-scenes.csv", tests)
    print(len(rows), "paired windows,", sum(r["eligible"] > 0 for r in rows), "with support")
    for k in (
        "eligible",
        "above0",
        "raw_gt50",
        "connected_gt50",
        "gt50",
        "gt100",
        "water100m_gt50",
        "model3x3_gt50",
        "interior3x3_gt50",
        "interior3x3",
    ):
        print(k, sum(r[k] or 0 for r in rows))


if __name__ == "__main__":
    main()
