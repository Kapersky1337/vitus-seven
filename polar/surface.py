"""Compare ETOPO surface values with the bed layer at matching sounding cells."""
import csv
import numpy as np
from audit import here, write

with np.load(here/'surface.npz') as f:
    dem,sid=f['bed'],f['sid']
rows=[]
with (here/'cells.csv').open() as f:
    for r in csv.DictReader(f):
        a,b=int(r['i'])-3276,int(r['j'])-3180
        block=dem[a-1:a+2,b-1:b+2]
        assert block.shape==(3,3) and np.isfinite(block).all()
        row={k:r[k] for k in ('i','j','center_lat','center_lon','min_water','n_years','pings','ship_median_m','bed_m')}
        row.update(surface_sid=int(sid[a,b]),surface_m=float(dem[a,b]),min_surface_3x3_m=float(block.min()))
        rows.append(row)
write('surface.csv',rows)
for limit,n,positive in [(0,679,59),(.9,439,17),(1,271,8)]:
    group=[r for r in rows if float(r['min_water'])>=limit]
    above=[r for r in group if r['surface_m']>0]
    assert len(group)==n and len(above)==positive
    if limit>=.9:
        assert all(r['surface_sid']==1 for r in group)
        assert all(r['min_surface_3x3_m']<0 for r in above)
    if limit==1:assert all(int(r['n_years'])==1 for r in above)
    print(limit,n,positive)
assert [r['surface_m'] for r in rows if (r['i'],r['j']) in [('3298','3392'),('3303','3390')]]==[-80,-388]
