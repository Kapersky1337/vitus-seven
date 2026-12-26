"""Project the ICESat-2 ATL08 terrain segments onto the five optical masks."""
import csv
import json
import sys
from pathlib import Path
import numpy as np
from pyproj import Transformer

base = Path(__file__).resolve().parent
rows = json.loads((base/'atl08-2026-08-13-929.json').read_text())
def extract(payload):
    rec = next(b for b in payload['series'] if b['beam']=='gt2r')
    return np.array(rec['lat_lon_elev_canopy'])[:, :3]
a = extract(rows)
if '--online' in sys.argv:
    import requests
    r=requests.get((base/'atl08.url').read_text().strip(),timeout=120)
    r.raise_for_status()
    np.testing.assert_array_equal(a,extract(r.json()))
lat, lon, h = a.T
east, north = Transformer.from_crs(4326,32607,always_xy=True).transform(lon,lat)
x,y = (east-367500)/10, (6677400-north)/10
dist = np.hypot(east-east[9],north-north[9])*np.sign(y-y[9])
records = []
with np.load(base/'site_b.npz') as masks:
    for k in range(len(h)):
        row = dict(segment=k+1, along_m=round(dist[k],2), latitude=lat[k], longitude=lon[k],
                   col=round(x[k],3), row=round(y[k],3), terrain_m=round(h[k],5))
        for day in sorted(masks.files):
            mask, water = masks[day][:, int(y[k]), int(x[k])]
            row['mask_'+day] = 'B' if mask else ('water' if water else 'other')
        records.append(row)
with (base/'profile.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)
print('Two inside segments minus the two flanks, m', np.mean(h[[9,10]])-np.mean(h[[8,11]]))
