"""Extract historical surface components and alternative ice thicknesses at the same 36 cells."""
from pathlib import Path
import json, csv, hashlib,sys
import rasterio as rio
from pyproj import Transformer
import numpy as np
from contextlib import ExitStack

here=Path(__file__).resolve().parent
base=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else here.parent
sources=['tober','iceboost','f_thick','farinotti','millan']
data=json.loads((base/'crossing/overlay.json').read_text())
def num(q):
    return round(float(q),5) if np.isfinite(q) else ''
def point(s,x,y):
    i,j=s.index(x,y)
    result=next(s.sample([(x,y)],masked=True)).filled(np.nan).astype(float)
    return tuple(result),int(i),int(j)
def tab(file,records):
    with (here/file).open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=records[0].keys(),lineterminator='\n')
        wr.writeheader()
        wr.writerows(records)
with ExitStack() as ctxt:
    table=[]
    rasters={q:ctxt.enter_context(rio.open(q+'.tif')) for q in sources}
    proj={name:Transformer.from_crs(4326,s.crs,always_xy=True).transform for name,s in rasters.items()}
    bed=ctxt.enter_context(rio.open(base/'radar/bed-window.tif'))
    assert rasters['iceboost'].descriptions==('thickness','thickness_err','jensen_gap','h_wgs84','n_geoid')
    for r in data:
        xy=r['lon'],r['lat']
        albers=proj['tober'](*xy)
        i,j=bed.index(*albers)
        assert f'R{i}C{j}'==r['id']
        val=next(bed.sample([albers]))[0]
        assert abs(r['bed']-val)<.001
        row=dict(id=r['id'],lat=r['lat'],lon=r['lon'],laser_m=max(a['laser'] for a in r['passes']),bed_m=num(val))
        for name,s in rasters.items():
            (t,*bands),i,j=point(s,*proj[name](*xy))
            key=f'{i}:{j}'
            row[name+'_index']=key
            row[name+'_m']=num(t) if t>0 else ''
            if name=='iceboost':
                row['iceboost_unc_m']=num(bands[0])
                row['iceboost_surface_m']=num(bands[2])
                row['iceboost_geoid_m']=num(bands[3])
        table.append(row)
    tab('samples.csv',table)
    manifest=[]
    for key,f in rasters.items():
        file=Path(key+'.tif')
        with file.open('rb') as fp:
            manifest.append(dict(name=key,size=file.stat().st_size,sha256=hashlib.file_digest(fp,'sha256').hexdigest(),crs=f.crs.to_epsg(),grid_m=f.res[0],counts=f.count))
    tab('sources.csv',manifest)
