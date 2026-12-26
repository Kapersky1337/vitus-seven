"""Read only small satellite windows. Cache compressed local arrays by scene."""
import json, functools, requests
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import rasterio as rio
from rasterio.warp import reproject,transform_bounds
import numpy as np


LEFT,TOP=367500,6677400
W,H=7200,6000
CRS='EPSG:32607'
tiles=Path('tiles')
tiles.mkdir(exist_ok=True)
@functools.lru_cache(None)
def token():
    r=requests.get('https://planetarycomputer.microsoft.com/api/sas/v1/token/landsateuwest/landsat-c2',timeout=30)
    r.raise_for_status()
    return r.json()['token']

import io, zlib
import tifffile
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

def chunk(s,url,start,n):
    r=s.get(url,headers={'Range':f'bytes={start}-{start+n-1}'},timeout=14)
    if r.status_code!=206 or len(r.content)!=n:raise ValueError('Expected byte range')
    return r.content

def band(asset,m,land):
    """Decode single-band DEFLATE tiles directly, then register with nearest neighbour."""
    url=asset['href']
    if land:url+='?'+token()
    with requests.Session() as s:
        s.mount("https://",HTTPAdapter(max_retries=Retry(total=2,backoff_factor=0.5,status_forcelist=(429,500,502,503))))
        with tifffile.TiffFile(io.BytesIO(chunk(s,url,0,65536))) as f:
            p=f.pages[0]
            tags=p.geotiff_tags
            crs='EPSG:'+str(int(tags['ProjectedCSTypeGeoKey']))
            x,y=tags['ModelTiepoint'][3:5]
            res=tags['ModelPixelScale'][0]
            ts=p.tilewidth
            assert ts==p.tilelength and p.compression in (8,32946) and p.predictor in (1,2)
            assert p.dtype in [np.dtype('uint8'),np.dtype('uint16')] and f.byteorder=='<'
            l,b,r,t=transform_bounds(CRS,crs,LEFT,TOP-H,LEFT+W,TOP)
            a0,a1=int((l-x)//(res*ts)),int((r-x-0.01)//(res*ts))
            b0,b1=int((y-t)//(res*ts)),int((y-b-0.01)//(res*ts))
            a=np.zeros(((b1-b0+1)*ts,(a1-a0+1)*ts),np.uint16)
            for j in range(b0,b1+1):
                for i in range(a0,a1+1):
                    if i<0 or j<0 or i*ts>=p.imagewidth or j*ts>=p.imagelength: continue
                    k=j*((p.imagewidth+ts-1)//ts)+i
                    if p.databytecounts[k]==0: continue
                    z=chunk(s,url,p.dataoffsets[k],p.databytecounts[k])
                    tile=np.frombuffer(zlib.decompress(z),p.dtype).reshape(ts,ts)
                    if p.predictor==2:tile=np.cumsum(tile,axis=1,dtype=p.dtype)
                    a[(j-b0)*ts:(j-b0+1)*ts,(i-a0)*ts:(i-a0+1)*ts]=tile
            out=np.zeros((H//m,W//m),np.uint16)
            reproject(a,out,src_transform=rio.transform.from_origin(x+a0*ts*res,y-b0*ts*res,res,res),
                      src_crs=crs,dst_crs=CRS,dst_transform=rio.transform.from_origin(LEFT,TOP,m,m),
                      resampling=rio.enums.Resampling.nearest)
            return out

def fetch(it):
    id,d=it
    out=tiles/(id+'.npz')
    if out.exists():return
    land=id.startswith('L')
    names=['green','nir08' if land else 'nir','swir16','qa_pixel' if land else 'scl','red','blue']
    try:
        data={key:band(d['assets'][k],30 if land else 10,land) for key,k in zip(['g','n','s','q','r','b'],names)}
        data['offset']=0 if land else d['assets']['green']['raster:bands'][0].get('offset',0)
        np.savez_compressed(out,**data)
        print(id,'ok',data['offset'], np.median(data['n']),flush=True)
    except Exception as e:
        print(id,'failed',type(e).__name__,flush=True)
if __name__=='__main__':
    scenes=json.loads(Path('scenes.json').read_text())
    for _ in range(3):
        with ThreadPoolExecutor(4) as ex: list(ex.map(fetch,scenes.items()))
        if all((tiles/(id+'.npz')).exists() for id in scenes): break
    else:raise SystemExit('Some scenes unavailable. Run again to retry missing files.')
