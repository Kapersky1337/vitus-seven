"""Extract source inputs at preselected 100 m cells. Run in a scratch directory."""
from pathlib import Path
import csv
import sys
import json
import hashlib
import requests
import rasterio
import numpy as np
from sources import IDS

HERE=Path(__file__).resolve().parent
WORLD=Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent/'worldtest'
M22='https://cluster.klima.uni-bremen.de/~oggm/velocities/millan22/thickness/RGI-17/THICKNESS_RGI-17.7_2021July23.tif'

def write(file,items):
    with (HERE/file).open('w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=items[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(items)

def main():
    m=Path('m22.tif')
    if not m.exists():
        resp=requests.get(M22,timeout=180)
        resp.raise_for_status()
        m.write_bytes(resp.content)
    files=[m]+[Path(f'{rid}_{v}.tif') for rid in IDS for v in ['thickness','dem']]
    manifest=[]
    for file in files:
        with file.open('rb') as f:
            manifest.append(dict(file=file.name,bytes=file.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest()))
    with (WORLD/'sonar/depth.csv').open() as f:
        cells=list(csv.DictReader(f))
    sites=json.loads((WORLD/'sites.json').read_text())
    samples=[]
    with rasterio.open(m) as mi:
        assert mi.crs.to_epsg()==32718 and mi.res==(50.,50.)
        for rid in IDS:
            site=next(s for s in sites if s['id']==rid)
            epsg,x,y,_=site['cfg']
            assert epsg==32718
            ii,jj=site['native_origin_rc']
            with rasterio.open(f'{rid}_dem.tif') as s,rasterio.open(f'{rid}_thickness.tif') as t:
                assert t.transform==s.transform and s.crs==t.crs==mi.crs
                assert t.res==(100.,100.)
                st=s.read(1,masked=True).filled(np.nan).astype(float)
                ice=t.read(1,masked=True).filled(np.nan).astype(float)
                for row in cells:
                    if row['id']!=rid:continue
                    r,c=int(row['row']),int(row['col'])
                    cx,cy=x+100*(c-jj)+50,y-100*(r-ii)-50
                    i,j=t.index(cx,cy)
                    assert t.xy(i,j)==(cx,cy)
                    a,b=mi.index(cx,cy)
                    assert mi.xy(a,b)==(cx+25,cy-25)
                    patch=mi.read(1,window=rasterio.windows.Window(b-1,a-1,2,2)).astype(float)
                    valid=np.isfinite(patch)&(patch>0)&(patch<10000)
                    full=valid.all()
                    def fmt(v):
                        return round(float(v),6) if np.isfinite(v) else ''
                    samples.append(dict(id=rid,row=r,col=c,far_row=i,far_col=j,
                        far_surface_m=fmt(st[i,j]),far_ice_m=fmt(ice[i,j]) if ice[i,j]>0 else '',
                        mil_row_first=a-1,mil_col_first=b-1,mil_count=int(valid.sum()),
                        mil_thickness_mean_m=fmt(patch.mean()) if full else ''))
    write('inputs.csv',samples)
    write('sources.csv',manifest)

if __name__=='__main__':main()
