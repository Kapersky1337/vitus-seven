"""Export the screened cells as native 100 m footprints and a display overlay."""
from pathlib import Path
import csv, json
from collections import defaultdict
from pyproj import Transformer
import rasterio

here=Path(__file__).resolve().parent
albers=Transformer.from_crs(4326,3338,always_xy=True).transform
wgs=Transformer.from_crs(3338,4326,always_xy=True).transform
utm=Transformer.from_crs(3338,32607,always_xy=True).transform
groups=defaultdict(list)
with rasterio.open(here.parent/'radar/bed-window.tif') as f:
    for r in csv.DictReader((here/'wider.csv').open()):
        if r['screen']!='1':continue
        key=f.index(*albers(float(r['center_lon']),float(r['center_lat'])))
        groups[key].append(r)
    grid=f.transform
    bed=f.read(1)
assert len(groups)==36
features=[]
overlay=[]
for (i,j),samples in sorted(groups.items(),key=lambda p:(p[0][1],p[0][0])):
    row=samples[0]
    name=f'R{i}C{j}'
    assert abs(float(bed[i,j])-float(row['bed_m']))<.001
    corners=[grid*(j+dx,i+dy) for dx,dy in [(0,0),(0,1),(1,1),(1,0),(0,0)]]
    ring=[[round(c,8) for c in wgs(*xy)] for xy in corners]
    differences=[float(z['bed_minus_median_m']) for z in samples]
    assert len(set(v>50 for v in differences))==1
    values=dict(id=name,bed=float(row['bed_m']),low=min(differences),high=max(differences),
                lat=float(row['center_lat']),lon=float(row['center_lon']),dates=sorted(set(z['day'] for z in samples)),
                n=int(row['all_10m']))
    props={**values,'dates':','.join(values['dates']),'heights_m':','.join(z['median'] for z in samples),
           'credit':'Zeel Patel using ICESat-2, modified Copernicus Sentinel data and Tober et al. (2026), doi:10.25422/azu.data.22223923, CC BY 4.0'}
    features.append(dict(type='Feature',properties=props,geometry=dict(type='Polygon',coordinates=[ring])))
    points=[(round((e-367500)/10,2),round((6677400-n)/10,2)) for e,n in (utm(*xy) for xy in corners)]
    obs=[dict(beam=z['beam'],day=z['day'],laser=float(z['median']),photons=int(z['photons']),diff=float(z['bed_minus_median_m'])) for z in samples]
    overlay.append(dict(**values,points=points,passes=obs))
assert sum(c['low']>50 for c in overlay)==8
(here/'cells.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features),separators=(',',':'))+'\n')
(here/'overlay.json').write_text(json.dumps(overlay,separators=(',',':'))+'\n')
