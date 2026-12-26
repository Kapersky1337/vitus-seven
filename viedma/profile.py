"""Test the Viedma crossing on the published lattice and at continuous positions."""
import sys,csv,json
from pathlib import Path
from itertools import product
from pyproj import Transformer
import numpy as np
from scipy.ndimage import map_coordinates
here=Path(__file__).resolve().parent
world=Path(sys.argv[1]) if len(sys.argv)>1 else here.parent/'worldtest'
key='RGI60-17.05076'
g=np.load(world/'tiles'/f'{key}.npz')
site=next(s for s in json.load((world/'sites.json').open()) if s['id']==key)
epsg,x0,y0,k=map(int,g['cfg'])
ri,ci=site['native_origin_rc']
to_xy=Transformer.from_crs(4326,epsg,always_xy=True).transform
to_geo=Transformer.from_crs(epsg,4326,always_xy=True).transform
bed=g['w'].astype(float)-g['t']
def write(name,rows):
    with (here/name).open('w') as stream:
        w=csv.DictWriter(stream,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def rnd(v):return round(float(v),4) if np.isfinite(v) else ''
def middle(a):return rnd(np.median(a)) if len(a) else ''
def interp(x,y):
    return map_coordinates(bed,[(y0-y)/100-.5,(x-x0)/100-.5],order=1,cval=np.nan,prefilter=False)
rows=[]
checks=[]
for path in sorted(here.glob('20*-gt??.npz')):
    day=path.stem[:10]
    beam=path.stem[-4:]
    lat,lon,h=np.load(path)['photons'].T
    x,y=to_xy(lon,lat)
    i=((y0-y)//100).astype(int)
    j=((x-x0)//100).astype(int)
    for r,c in sorted(set(zip(i,j))):
        mask=(i==r)&(j==c)
        xmid,ymid=x0+100*c+50,y0-100*r-50
        clon,clat=to_geo(xmid,ymid)
        xs,ys,hh=x[mask],y[mask],h[mask]
        dx=np.abs(xs-xmid)
        dy=np.abs(ys-ymid)
        med=np.median(hh)
        diff=interp(xs,ys)-hh
        pct=np.percentile(hh,[10,90])
        q=g['q'][:,r*5:r*5+5,c*5:c*5+5].all(axis=(1,2))
        count=sum(int(s['selected'] and wet) for wet,s in zip(q,site['scenes'],strict=True))
        rows.append(dict(day=day,id=f'R{ri+r}C{ci+c}',beam=beam,lat=rnd(clat),lon=rnd(clon),
                         n=len(hh),laser_m=rnd(med),p10_p90_m=rnd(pct[1]-pct[0]),
                         x_clearance_min_m=rnd(min(50-dx)),x_clearance_max_m=rnd(max(50-dx)),
                         y_span_m=rnd(np.ptp(ys)),water_selected=count,water_full=sum(q),
                         surface_m=rnd(g['w'][r,c]),thick_m=rnd(g['t'][r,c]),bed_m=rnd(bed[r,c]),
                         gap_m=rnd(bed[r,c]-med),bilinear_n=int(np.isfinite(diff).sum()),
                         bilinear_gap_m=middle(diff[np.isfinite(diff)])))
        if (ri+r,ci+c) not in [(498,352),(497,353)]:continue
        # Freeze actual observations. Vary placement on the grid, not the data selected.
        for east,north in product(range(-100,101,10),repeat=2):
            xx,yy=xs+east,ys+north
            val=bed[((y0-yy)//100).astype(int),((xx-x0)//100).astype(int)]-hh
            smooth=interp(xx,yy)-hh
            checks.append(dict(day=day,id=f'R{ri+r}C{ci+c}',beam=beam,east_m=east,north_m=north,box_m=max(abs(east),abs(north)),
                               grid_m=middle(val),bilinear_m=middle(smooth)))
write('pairs.csv',rows)
write('shift.csv',checks)
for beam in ['gt1l','gt3l','gt3r']:
    print(beam)
    for n in [0,10,20,30,40,50,100]:
        a=[v for v in checks if v['beam']==beam and v['box_m']<=n]
        print(n,len(a),*[('missing' if any(v[k]=='' for v in a) else min(v[k] for v in a)) for k in ['grid_m','bilinear_m']])
