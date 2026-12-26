"""Historic outline support and Copernicus DEM comparison for Viedma flags."""

import argparse
import io
import json
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from pyproj import Transformer
from replay import compute, write
from scipy.ndimage import distance_transform_edt
from shapely import transform
from shapely.geometry import Point, box, shape

HERE = Path(__file__).resolve().parent
DEM = "Copernicus_DSM_COG_10_S50_00_W074_00_DEM"
URL = f"https://copernicus-dem-30m.s3.amazonaws.com/{DEM}/{DEM}.tif"
OUTLINE = "https://www.glims.org/geoserver/ows"
ID = "RGI60-17.05076"


def download():
    """Use HTTP ranges to fetch one native GLO-30 block in the public tile."""
    import rasterio
    import requests
    import tifffile
    from clip import chunk

    args = {
        "service": "WFS",
        "request": "GetFeature",
        "version": "1.0.0",
        "typeName": "GLIMS:RGI_SouthernAndes",
        "outputFormat": "application/json",
        "cql_filter": f"RGIID='{ID}'",
    }
    r = requests.get(OUTLINE, params=args, timeout=45)
    r.raise_for_status()
    geo = r.json()
    assert geo["crs"]["properties"]["name"].endswith("::3857")
    assert geo["features"][0]["properties"]["RGIID"] == ID
    g = geo["features"][0]["geometry"]
    header = chunk(URL, 0, 65536)
    with tifffile.TiffFile(io.BytesIO(header)) as tif:
        p = tif.pages[0]
        assert (p.tilewidth, p.tilelength, p.imagewidth, p.imagelength) == (1024, 1024, 3600, 3600)
        assert p.compression == 8 and p.predictor == 3 and p.dtype == np.dtype("float32")
        assert p.geotiff_tags["ModelTiepoint"][3:5] == [-74.0, -49.0]
        assert p.geotiff_tags["GTRasterTypeGeoKey"] == 2
        # Native block at block row 1, col 3 in the source TIFF (4 blocks per row).
        start, n = p.dataoffsets[7], p.databytecounts[7]

    def read(offset):
        return chunk(URL, start + offset, min(95000, n - offset))

    with ThreadPoolExecutor(3) as pool:
        blob = b"".join(pool.map(read, range(0, n, 95000)))
    # Have GDAL decode only the native block. The temporary file is sparse.
    with tempfile.NamedTemporaryFile(suffix=".tif") as f:
        f.write(header)
        f.seek(start)
        f.write(blob)
        f.flush()
        with rasterio.open(f.name) as ds:
            tile = ds.read(1, window=rasterio.windows.Window(3072, 1024, 528, 1024))
    return g, tile


def main(online=False):
    source = json.loads((HERE / "viedma-source.json").read_text())
    if online:
        geom, tile = download()
        assert geom == source["outline"], "GLIMS outline changed"
    geom = shape(source["outline"])
    transform_xy = Transformer.from_crs(3857, 32718, always_xy=True).transform
    outline = transform(geom, transform_xy, interleaved=False)
    coord = Transformer.from_crs(32718, 4326, always_xy=True)
    site = next(r for r in json.loads((HERE / "sites.json").read_text()) if r["id"] == ID)
    _, cells, _, _, masks, selected = compute(site)
    r0, c0 = site["native_origin_rc"]
    _, x0, y0, _ = site["cfg"]
    with np.load(HERE / "tiles" / (ID + ".npz")) as z:
        surfaces = z["w"].astype(float) - z["n"]
        thickness = z["t"].astype(float)
    distances = distance_transform_edt(masks[selected].all(axis=0)) * 20
    rows = []
    for cell in cells:
        if cell["excess_m"] <= 50:
            continue
        i, j = cell["row"] - r0, cell["col"] - c0
        x, y = x0 + 100 * j + 50, y0 - 100 * i - 50
        p = Point(x, y)
        overlap = outline.intersection(box(x - 50, y - 50, x + 50, y + 50)).area / 10000
        lon, lat = coord.transform(x, y)
        rr, cc = round((-49 - lat) * 3600), round((74 + lon) * 3600)
        h = source["samples"][f"{rr},{cc}"]
        if online:
            assert 1024 <= rr < 2048 and 3072 <= cc < 3600
            assert h == float(tile[rr - 1024, cc - 3072]), "DEM sample changed"
        surface = float(surfaces[i, j])
        rows.append(
            {
                "row": cell["row"],
                "col": cell["col"],
                "excess_m": cell["excess_m"],
                "dates_passed": cell["dates_passed"],
                "x": x,
                "y": y,
                "center_inside": int(outline.contains(p)),
                "to_outline_m": round(outline.boundary.distance(p), 2),
                "fraction_inside": round(overlap, 4),
                "nearest_failed_eroded_center_m": round(distances[5 * i + 2, 5 * j + 2], 1),
                "model_surface_m": round(surface, 3),
                "dem_row": rr,
                "dem_col": cc,
                "glo30_m": round(h, 3),
                "surface_difference_m": round(surface - h, 3),
                "swap_excess_m": round(h - float(thickness[i, j]) - cell["ref_m"], 3),
            }
        )
    write("viedma-comparison.csv", rows)
    print(len(rows), "Viedma flags,", sum(r["center_inside"] for r in rows), "centers in outline")
    if online:
        print("GLIMS outline and GLO-30 pixels match the online sources")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true")
    main(parser.parse_args().online)
