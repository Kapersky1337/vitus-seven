"""Independent local join around the featured centre and sensitivity to a wider map search."""
import gzip,csv
from pathlib import Path
import numpy as np
from rasterio.warp import transform
here=Path(__file__).resolve().parent
key='RGI60-17.05076'
with np.load(here.parent/'tiles'/f'{key}.npz') as tile:
    t,e,w,n=(tile[k].astype(float) for k in ('t','e','w','n'))
    depth=250+n+t-w
    assert tuple(tile['cfg'])==(32718,641050,4517350,70)
xc,yc=643700.,4512400.
i,j=49,26
assert abs(depth[i,j]-398.013)<.001
rows=[]
with gzip.open(here/'wgs84_viedma.csv.gz','rt') as stream:
    for k,record in enumerate(csv.reader(stream),1):
        lat,lon,d=map(float,record)
        if abs(lat+49.524)>.002 or abs(lon+73.0144)>.002:continue
        (x,),(y,)=transform('EPSG:4326','EPSG:32718',[lon],[lat])
        dx,dy=x-xc,y-yc
        if -50<=dx<50 and -50<dy<=50 and d>0:
            rows.append([k,lat,lon,d,round(dx,3),round(dy,3),round(float(np.hypot(dx,dy)),3)])
rows.sort(key=lambda r:r[-1])
def save(name,head,table):
    with (here/name).open('w') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(head.split())
        writer.writerows(table)
assert len(rows)==13 and rows[0][3]==859.61 and np.median([r[3] for r in rows])==848.44
save('observations.csv','line lat lon depth_m east_m north_m distance_m',rows)
test=[]
for r in [0,1,2,3,4,5,6,7,8,9,10]:
    win=np.s_[i-r:i+r+1,j-r:j+r+1]
    valid=np.isfinite(depth[win]+e[win])&(t[win]>0)
    if not valid.all():break
    high=(depth[win]+e[win]).max()
    gap=min(row[3] for row in rows)*.963-10-high
    test.append([2*r+1,round(depth[win].max(),2),round(high,2),round(gap,2)])
save('neighbourhood.csv','side_cells deepest_m with_uncertainty_m stress_gap_m',test)
print(test)
