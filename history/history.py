"""Query public pre-2020 Alaska ArcticDEM strips at five fixed locations in Vitus Lake."""
import csv
from pathlib import Path

import numpy as np
import rasterio as rio
from rasterio.windows import Window
import requests
from pyproj import Transformer

ROOT = Path(__file__).resolve().parent
STAC = 'https://stac.pgc.umn.edu/api/v1/search'
QUERY = dict(collections='arcticdem-strips-s2s041-2m',
             bbox='-143.35568,60.19481,-143.35567,60.19483',
             datetime='2016-08-01T00:00:00Z/2019-12-31T23:59:59Z', limit=100)
# Centroid, then ATL08 gt2r positions 9–12 on the August 13, 2026 site B crossing.
POINTS = {
    'B_center': (-143.355676, 60.19482),
    '09': (-143.35470581054688, 60.19590377807617),
    '10': (-143.35488891601562, 60.195011138916016),
    '11': (-143.35508728027344, 60.19411849975586),
    '12': (-143.3552703857422, 60.1932258605957)
}
project = Transformer.from_crs(4326, 3413, always_xy=True)
xy = [project.transform(*p) for p in POINTS.values()]


def strips():
    response = requests.get(STAC, params=QUERY, timeout=40)
    response.raise_for_status()
    print(response.url, flush=True)
    result = response.json()
    if any(link['rel'] == 'next' for link in result['links']):
        raise RuntimeError('Search returned another page. Check the archive for new products.')
    return sorted(result['features'], key=lambda d: d['properties']['datetime'])


def evaluate(item):
    bands = {}
    grid = None
    for name in ('mask', 'matchtag', 'dem'):
        url = item['assets'][name]['href']
        with rio.open('/vsicurl/' + url) as ds:
            assert ds.crs.to_epsg() == 3413 and ds.res == (2., 2.)
            if grid is None:
                grid = ds.transform
            assert grid == ds.transform
            cells = [ds.index(x, y) for x, y in xy]
            arrays = []
            for i, j in cells:
                a = ds.read(1, window=Window(j-5, i-5, 11, 11))
                assert a.shape == (11, 11)
                arrays.append(a)
            bands[name] = np.stack(arrays)
    meta = item['properties']
    for k, (name, (lon, lat)) in enumerate(POINTS.items()):
        mask, tag, dem = (bands[n][k] for n in ('mask','matchtag','dem'))
        valid = (mask == 0) & (tag == 1) & np.isfinite(dem) & (dem != -9999)
        q = np.percentile(dem[valid], [10, 50, 90]) if valid.any() else [None] * 3
        yield dict(utc=meta['datetime'], point=name, lon=lon, lat=lat,
                   mask=int(mask[5,5]), match=int(tag[5,5]), accepted=int(valid[5,5]),
                   center_m=round(float(dem[5,5]),3) if valid[5,5] else '',
                   valid_cells=int(valid.sum()),
                   **{f'patch_p{n}_m':round(float(x),3) if x is not None else ''
                      for n, x in zip((10, 50, 90), q)}, strip=item['id'])


def main():
    products = strips()
    if not products:
        raise ValueError('No strips. Check the catalog response.')
    output = []
    with rio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_NUM_THREADS='1',
                 GDAL_CACHEMAX=4000000, GDAL_HTTP_TIMEOUT='35', GDAL_HTTP_MAX_RETRY='2',
                 CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif', CPL_VSIL_CURL_USE_HEAD='NO'):
        for item in products:
            rows = list(evaluate(item))
            print(item['id'], [(r['center_m'],r['valid_cells']) for r in rows], flush=True)
            output.extend(rows)
    with (ROOT/'historical.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(output[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(output)


if __name__ == '__main__':
    main()
