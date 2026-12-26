"""Refresh a frozen site's model and imagery from the exact source URLs."""

import argparse
import json
import tempfile
from pathlib import Path

import numpy as np
import rasterio
import requests
from rasterio.windows import Window

HERE = Path(__file__).resolve().parent


def read_model(path, cfg):
    epsg, x, y, k = map(int, cfg)
    with rasterio.open(path) as ds:
        assert ds.res == (100, 100) and ds.crs.to_epsg() == epsg
        assert ds.descriptions == ("thickness", "thickness_err", "jensen_gap", "h_wgs84", "n_geoid")
        i, j = ds.index(x + 0.2, y - 0.2)
        assert ds.xy(i, j, offset="ul") == (x, y)
        t, e, w, n = ds.read(
            [1, 2, 4, 5], window=Window(j, i, k, k), boundless=True, fill_value=np.nan
        )
        return {"t": t, "e": e, "w": w, "n": n}, (i, j)


def reduce_scene(q, s):
    return q == 6, np.where(q == 6, s, 0)


def verify(site, only_selected):
    from clip import clip

    model = site["model_url"]
    assert model.startswith("https://amzn-s3-iceboost.s3.eu-south-1.amazonaws.com/")
    with np.load(HERE / "tiles" / (site["id"] + ".npz")) as z:
        cfg = z["cfg"].tolist()
        with tempfile.NamedTemporaryFile(suffix=".tif") as f:
            response = requests.get(model, timeout=90)
            response.raise_for_status()
            f.write(response.content)
            f.flush()
            bands, origin = read_model(f.name, cfg)
            assert list(origin) == site["native_origin_rc"]
            for key, band in bands.items():
                np.testing.assert_equal(z[key], band)
        print(site["id"], "match on all four model bands", flush=True)
        for idx, scene in enumerate(site["scenes"]):
            if only_selected and not scene["selected"]:
                continue
            assert all(
                scene[k].startswith("https://sentinel-cogs.s3.us-west-2.amazonaws.com/")
                for k in ("q", "s")
            )
            q, s = reduce_scene(clip(scene["q"], *cfg), clip(scene["s"], *cfg))
            np.testing.assert_equal(z["q"][idx], q)
            np.testing.assert_equal(z["s"][idx], s)
            print(scene["id"], "match on SCL water and masked B11", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("id", help="RGI60-17.05076 or all")
    parser.add_argument("--only-selected", action="store_true")
    opts = parser.parse_args()
    records = json.loads((HERE / "sites.json").read_text())
    matches = [s for s in records if s["id"] == opts.id or opts.id == "all"]
    if not matches:
        parser.error("unknown site")
    for obj in matches:
        verify(obj, opts.only_selected)
