"""Find deepest Farinotti predictions within 100 and 200 m per axis, on complete model windows."""
import csv
from pathlib import Path
import rasterio
import numpy as np
from extract import write,HERE
from sources import IDS

with (HERE/'comparison.csv').open() as f:
    rows=list(csv.DictReader(f))

result=[]
for rid in IDS:
    with rasterio.open(f'{rid}_dem.tif') as s, rasterio.open(f'{rid}_thickness.tif') as t:
        assert t.transform==s.transform and s.crs==t.crs and t.res==(100.,100.)
        surface=s.read(1,masked=True).filled(np.nan).astype(float)
        ice=t.read(1,masked=True).filled(np.nan).astype(float)
        data=np.where(ice>0,ice-surface,np.nan)
    with (HERE/'inputs.csv').open() as f:
        subset=[r for r in csv.DictReader(f) if r['id']==rid]
    for rec,row in zip(subset,[r for r in rows if r['id']==rid],strict=True):
        assert rec['row']==row['row'] and rec['col']==row['col']
        i,j=int(rec['far_row']),int(rec['far_col'])
        cell=dict(id=rid,row=row['row'],col=row['col'])
        for k in (1,2):
            win=data[i-k:i+k+1,j-k:j+k+1]+float(row['ref_m'])
            usable=win.size==(2*k+1)**2 and np.isfinite(win).all()
            cell[f'far_max_{2*k+1}_m']=round(float(win.max()),4) if usable else ''
        result.append(cell)
write('adjacent.csv',result)
