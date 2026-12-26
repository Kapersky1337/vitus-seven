"""Measure the distance from each footprint to published block means and sample model cells."""
import csv
from pathlib import Path
import sqlite3
import sys
import numpy as np
from pyproj import Transformer
import rasterio
from shapely import distance, from_wkb, get_coordinates, points
from partial import archive

HERE = Path(__file__).resolve().parent
BASE = Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent
sys.path.insert(0,str(BASE/'prior'))
from replay import footprints

rasters = ['raster/bed_elevation.tif','raster/bed_elevation_2sig.tif']
picks = ['IRUAFHF2_IRARES2_50m_mean','IRUAFHF2_IRARES2_20m_mean']
z = None
for name in rasters+['vector/gp/gp_domain.gpkg']+['vector/'+t+'.gpkg' for t in picks]:
    path = Path(name).name
    if not Path(path).exists():
        if z is None:
            z = archive()
        Path(path).write_bytes(z.read(name))

with sqlite3.connect('file:gp_domain.gpkg?mode=ro',uri=True) as c:
    assert c.execute('select srs_id from gpkg_geometry_columns').fetchall()==[(3338,)]
    [(raw,)] = c.execute('select geom from vectorized').fetchall()
    assert raw[:4]==b'GP\x00\x03'
    domain = from_wkb(raw[40:])
domain_xy = Transformer.from_crs(4326,3338,always_xy=True).transform
regions = dict(footprints())
sites = {r['label']:(float(r['lon']),float(r['lat'])) for r in csv.DictReader((BASE/'all-candidates.csv').open()) if r['label']}
rows = []
for name in picks:
    with sqlite3.connect('file:'+name+'.gpkg?mode=ro',uri=True) as c:
        [(srid,)] = c.execute('select srs_id from gpkg_geometry_columns').fetchall()
        assert srid in (4326,3338)
        records = c.execute('select fid,geom,fname,surface_height_m,bed_height_m,ice_thickness_m from "'+name+'"').fetchall()
    assert all(r[1][:4]==b'GP\x00\x01' for r in records)
    x,y = get_coordinates(from_wkb([r[1][8:] for r in records])).T
    lon,lat = Transformer.from_crs(srid,4326,always_xy=True).transform(x,y)
    coords = np.array(Transformer.from_crs(srid,32607,always_xy=True).transform(x,y)).T
    g = points(coords)
    for key,poly in regions.items():
        keep = np.linalg.norm(coords-np.array(poly.centroid.coords)[0],axis=1)<8000
        d = distance(g[keep],poly)
        assert d.min()<3000 and poly.length<10000
        i = np.flatnonzero(keep)[d.argmin()]
        fid,_,flight,s,b,t = records[i]
        row = dict(site=key,layer=name,total=len(g),inside=int((d==0).sum()),gap_m=round(d.min(),1),
                   fid=fid,flight=flight,lon=round(lon[i],6),lat=round(lat[i],6),
                   surface_m=round(s,2),bed_m=round(b,2),thickness_m=round(t,2))
        for field,path in zip(['model_center_m','model_2sigma_m'],rasters):
            with rasterio.open(Path(path).name) as src:
                tr = Transformer.from_crs(4326,src.crs,always_xy=True).transform
                value = float(next(src.sample([tr(*sites[key])]))[0])
                row[field] = round(value,2) if np.isfinite(value) else ''
        center = points(*domain_xy(*sites[key]))
        row['inside_gp_domain'] = int(domain.contains(center))
        row['domain_boundary_m'] = round(center.distance(domain.boundary),1)
        rows.append(row)
with (HERE/'radar.csv').open('w',newline='') as f:
    output = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    output.writeheader()
    output.writerows(rows)
