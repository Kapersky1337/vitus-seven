"""Repeat the edge check. Add --online to verify all high-confidence photon coordinates."""
import csv
import sys
from pathlib import Path
import numpy as np
from pyproj import Transformer
from scipy.ndimage import binary_erosion
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent
site_b = '--b' in sys.argv
beam = 'gt2r' if site_b else 'gt1l'
URL = (ROOT/(beam+'.url')).read_text().strip()
high = np.load(ROOT/(beam+'.npz'))['photons']
if '--online' in sys.argv:
    import requests
    r = requests.get(URL, timeout=100)
    r.raise_for_status()
    line = next(b for b in r.json() if b['beam_name']==beam)
    samples = next(v['data'] for v in line['series'] if v['name']=='High')
    np.testing.assert_array_equal(high, np.array(samples))
    print('All high-confidence coordinates and heights match.')
lat, lon, height = high.T
east, north = Transformer.from_crs(4326, 32607, always_xy=True).transform(lon, lat)
i, j = (6677400 - north)/10, (east - 367500)/10
idx = np.floor(i).astype(int), np.floor(j).astype(int)
rows = []
with np.load(ROOT/('site_b.npz' if site_b else 'site_c.npz')) as pack:
    for date in sorted(pack.files):
        footprint, water = pack[date].astype(bool)
        assert np.all((i>=0)&(i<600)&(j>=0)&(j<720))
        dist = cKDTree(np.column_stack(np.nonzero(footprint))+.5).query(np.column_stack((i,j)))[0]*10
        hit = footprint[idx]
        interior = binary_erosion(footprint, structure=np.ones((3,3), bool))[idx]
        near = water[idx] & (dist>30) & (dist<200)
        row = dict(mask=date, plotted_photons=int(hit.sum()), distinct_pixels=len(set(zip(idx[0][hit], idx[1][hit]))),
                   interior_photons=int(interior.sum()), comparison_photons=int(near.sum()))
        for tag, keep in [('inside',hit),('water',near)]:
            for q in [10,50,90]:
                row[f'{tag}_p{q}_m']=round(float(np.percentile(height[keep], q)),5)
        row['median_difference_m'] = round(float(np.median(height[hit])-np.median(height[near])),5)
        row['interior_median_m'] = round(float(np.median(height[interior])),5) if np.any(interior) else ''
        rows.append(row)
with (ROOT/('laser-b.csv' if site_b else 'laser.csv')).open('w',newline='') as out:
    writer = csv.DictWriter(out, fieldnames=rows[0].keys(),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)

if site_b:
    with (ROOT/'photons-b.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['north_m','height_m','inside_sep01','water_sep01','interior_sep01'])
        writer.writerows(zip(np.round(north-6675443.3,2),np.round(height,4),hit.astype(int),water[idx].astype(int),interior.astype(int)))
