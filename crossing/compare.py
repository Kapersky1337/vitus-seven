"""Join two independent laser passes and the released model on its native grid."""
from pathlib import Path
import csv
import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.transform import rowcol

here=Path(__file__).resolve().parent
laser=here.parent/'laser'
with rasterio.open(here.parent/'radar/bed-window.tif') as f:
    grid=f.transform
    bed,spread=f.read().astype('float64')
    assert f.crs.to_epsg()==3338 and f.res==(100.,100.)
to_alaska=Transformer.from_crs(4326,3338,always_xy=True).transform
to_utm=Transformer.from_crs(4326,32607,always_xy=True).transform
to_lonlat=Transformer.from_crs(3338,4326,always_xy=True).transform
with np.load(laser/'site_b.npz') as src:
    water=np.logical_and.reduce([src[k][1] for k in src.files])
# Assign each Sentinel-2 10 m center to one grid cell. Count support for water.
v,u=np.indices(water.shape)
i,j=rowcol(grid,*Transformer.from_crs(32607,3338,always_xy=True).transform(367505+10*u.ravel(),6677395-10*v.ravel()))
n=np.zeros_like(bed)
w=np.zeros_like(bed)
np.add.at(n,(i,j),1)
np.add.at(w,(i,j),water.ravel())
def write(name,rows):
    with (here/name).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
def stats(a,b):
    x,y=rasterio.transform.xy(grid,a,b)
    lon,lat=to_lonlat(x,y)
    res=dict(center_lat=round(lat,6),center_lon=round(lon,6),wet_10m=int(w[a,b]),all_10m=int(n[a,b]),
             bed_m=round(bed[a,b],3),two_sigma_m=round(spread[a,b],3))
    for k in [1,2]:
        z=(bed-spread)[a-k:a+k+1,b-k:b+k+1]
        res[f'min_lower_{2*k+1}x{2*k+1}']=round(float(z.min()),3) if np.isfinite(z).all() else ''
    return res
def project(lat,lon):
    return rowcol(grid,*to_alaska(lon,lat))
def photons(p,day,beam):
    lat,lon,h=np.load(p)['photons'].T
    x,y=to_utm(lon,lat)
    u,v=np.floor((x-367500)/10).astype(int),np.floor((6677400-y)/10).astype(int)
    assert ((u>=0)&(u<720)&(v>=0)&(v<600)).all()
    i,j=project(lat,lon)
    for a,b in sorted(set(zip(i,j))):
        keep=(i==a)&(j==b)
        z=h[keep]
        p10,med,p90=np.percentile(z,[10,50,90])
        s=stats(a,b)
        yield dict(day=day,beam=beam,photons=len(z),wet_photons=int(water[v[keep],u[keep]].sum()),
                   p10=round(p10,3),median=round(med,3),p90=round(p90,3),**s,
                   bed_minus_median_m=round(bed[a,b]-med,3),
                   screen=int(len(z)>=100 and p90-p10<=.5 and n[a,b]>=90 and w[a,b]==n[a,b] and np.isfinite(bed[a,b])))
rows=[]
for name,day in [('gt1l','2025-07-16'),('gt2r','2026-08-13')]:
    rows+=list(photons(laser/(name+'.npz'),day,name))
write('crossings.csv',rows)
out=[]
for r in csv.DictReader((laser/'profile.csv').open()):
    a,b=project(float(r['latitude']),float(r['longitude']))
    out.append({**r,**stats(a,b)})
write('segments.csv',out)
for r in rows:
    if r['wet_photons']>50: print(*r.values())
wide=[]
for date in ['2025-07-16','2026-08-13']:
    for beam in ['gt1l','gt1r','gt2l','gt2r']:
        wide+=list(photons(here/(date+'-'+beam+'.npz'),date,beam))
write('wider.csv',wide)
for date in ['2025-07-16','2026-08-13']:
    valid=[r for r in wide if r['day']==date and r['screen']]
    print(date,len(valid),sum(r['bed_minus_median_m']>0 for r in valid),sum(r['bed_minus_median_m']>50 for r in valid))
    if valid: print(min(r['bed_minus_median_m'] for r in valid),max(r['bed_minus_median_m'] for r in valid))

passed=[r for r in wide if r['screen']]
def cells(records):
    return {(r['center_lat'],r['center_lon']) for r in records}
assert len(passed)==41 and len(cells(passed))==36
assert len(cells(r for r in passed if r['bed_minus_median_m']>50))==8
assert all(r['wet_photons']==r['photons'] for r in passed)
assert sum(r['screen'] for r in rows)==2
