"""Recheck Earth Search offsets, then retrieve native-grid Landsat windows."""
import csv,json,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests
import numpy as np
import rasterio as rio
from rasterio.windows import Window
from rasterio.warp import transform_bounds
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from fetch import token,tiles,LEFT,TOP,W,H,CRS
scenes=json.loads((ROOT.parent/'scenes.json').read_text())
BANDS=('lwir11','qa','cdist','emis','trad','qa_pixel','red','nir08','qa_aerosol','qa_radsat')

def metadata(sid):
    url='https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/'+sid
    r=requests.get(url,timeout=40)
    r.raise_for_status()
    item=r.json()
    p=item['properties']
    for key in ('red','nir','scl'):
        assert item['assets'][key]['href']==scenes[sid]['assets'][key]['href']
    assert p['earthsearch:boa_offset_applied'] is True
    return dict(scene=sid,source=url,baseline=p['s2:processing_baseline'],offset_applied=True)

def collect(row):
    sid=row['scene']
    path=tiles/(sid+'-heat.npz')
    sampled=dict(np.load(path)) if path.exists() else {}
    if all(k in sampled for k in BANDS):return
    url='https://planetarycomputer.microsoft.com/api/stac/v1/collections/landsat-c2-l2/items/'+sid
    r=requests.get(url,timeout=40)
    r.raise_for_status()
    assets=r.json()['assets']
    for key in BANDS:
        if key in sampled:continue
        url=assets[key]['href']+'?'+token()
        with rio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='25',GDAL_HTTP_MAX_RETRY='1'):
            with rio.open('/vsicurl/'+url) as ds:
                assert ds.res==(30.,30.) and ds.crs.to_epsg() in (32606,32607,32608)
                x1,y1,x2,y2=transform_bounds(CRS,ds.crs,LEFT,TOP-H,LEFT+W,TOP)
                col,r0=(~ds.transform)*(x1,y2)
                c2,r2=(~ds.transform)*(x2,y1)
                clip=Window(int(col),int(r0),int(c2)-int(col)+1,int(r2)-int(r0)+1)
                epsg=ds.crs.to_epsg()
                origin=ds.window_transform(clip)*(0,0)
                assert 'epsg' not in sampled or sampled['epsg']==epsg
                assert 'origin' not in sampled or tuple(sampled['origin'])==origin
                sampled['epsg']=epsg
                sampled['origin']=origin
                sampled[key]=ds.read(1,window=clip)
                assert sampled[key].shape==sampled['lwir11'].shape
    np.savez_compressed(path,**sampled)
    print(sid,flush=True)

def attempt(row):
    try:
        collect(row)
        return True
    except Exception as err:
        print(row['scene'],type(err).__name__,flush=True)
        return False

if __name__=='__main__':
    ids=sorted(k for k,v in scenes.items() if k.startswith('S') and v['day']>='2024-01-01')
    with ThreadPoolExecutor(3) as pool:
        rows=list(pool.map(metadata,ids))
    assert len(rows)==10
    with (ROOT/'metadata.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    thermal=list(csv.DictReader((ROOT/'thermal-scenes.csv').open()))
    for _ in range(3):
        with ThreadPoolExecutor(3) as pool:
            if all(list(pool.map(attempt,thermal))):break
    else:
        raise RuntimeError('Landsat windows incomplete. Rerun to retry.')
