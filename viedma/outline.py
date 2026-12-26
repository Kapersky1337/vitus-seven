"""Check each ATL03 photon against the historical RGI outline in UTM 18S.

Signed distances are positive inside and negative outside. Points exactly on
the boundary are excluded from the inside count. Heights are ellipsoidal.
"""
import csv
import json
from pathlib import Path

import numpy as np
from pyproj import Transformer
import shapely
from shapely.geometry import shape

here = Path(__file__).resolve().parent
world = here.parent / 'worldtest'
site = next(s for s in json.loads((world / 'sites.json').read_text())
            if s['id'] == 'RGI60-17.05076')
epsg, x0, y0, _ = site['cfg']
r0, c0 = site['native_origin_rc']
raw = json.loads((world / 'viedma-source.json').read_text())['outline']
outline = shapely.transform(shape(raw), Transformer.from_crs(
    3857, epsg, always_xy=True).transform, interleaved=False)
project = Transformer.from_crs(4326, epsg, always_xy=True)

rows = []
for path in sorted(here.glob('20*-gt??.npz')):
    with np.load(path) as data:
        lat, lon, h = data['photons'].T
    x, y = project.transform(lon, lat)
    r = r0 + ((y0 - y) // 100).astype(int)
    c = c0 + ((x - x0) // 100).astype(int)
    inside = shapely.contains_xy(outline, x, y)
    distance = shapely.distance(shapely.points(x, y), outline.boundary)
    signed = np.where(inside, distance, -distance)
    for i, j in sorted(set(zip(r, c))):
        cell = (r == i) & (c == j)
        heights = h[cell & inside]
        d = signed[cell]
        rows.append(dict(day=path.stem[:10], id=f'R{i}C{j}', beam=path.stem[-4:],
                         n=len(d), inside_n=len(heights),
                         signed_min_m=round(float(d.min()), 2),
                         signed_median_m=round(float(np.median(d)), 2),
                         signed_max_m=round(float(d.max()), 2),
                         inside_laser_m=round(float(np.median(heights)), 4) if len(heights) else ''))

with (here / 'outline.csv').open('w', newline='') as stream:
    writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
