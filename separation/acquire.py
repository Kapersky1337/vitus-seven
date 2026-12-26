"""Read window-aligned Earth Search TIFF ranges directly on tile 7VCG."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import local
import io,json,sys,zlib
import numpy as np
import requests
import tifffile
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT=Path(__file__).resolve().parent
store=ROOT/'cache'
pool=local()
def chunk(url,start,n):
    if n>262144:
        return b''.join(chunk(url,start+offset,min(n-offset,262144)) for offset in range(0,n,262144))
    if not hasattr(pool,'session'):
        pool.session=requests.Session()
        pool.session.mount("https://",HTTPAdapter(max_retries=Retry(total=1,backoff_factor=0.5,status_forcelist=(429,500,502,503))))
    r=pool.session.get(url,headers={'Range':f'bytes={start}-{start+n-1}'},timeout=10)
    if r.status_code!=206 or len(r.content)!=n:raise ValueError('Expected byte range')
    return r.content

def clip(url):
    """The 7.2 × 6.0 km rectangle uses exact native grid boundaries at both scales."""
    with tifffile.TiffFile(io.BytesIO(chunk(url,0,65536))) as f:
        p=f.pages[0]
        tags=p.geotiff_tags
        assert int(tags['ProjectedCSTypeGeoKey'])==32607
        x,y=tags['ModelTiepoint'][3:5]
        r=tags['ModelPixelScale'][0]
        assert r in (10,20) and (x,y)==(300000,6700020)
        x0=int((367500-x)/r)
        y0=int((y-6677400)/r)
        h,w=int(6000/r),int(7200/r)
        ts=p.tilewidth
        assert ts==p.tilelength and p.compression in (8,32946) and p.predictor in (1,2)
        assert p.dtype in [np.dtype('uint8'),np.dtype('uint16')] and f.byteorder=='<'
        out=np.zeros((h,w),dtype=p.dtype)
        for row in range(y0//ts,(y0+h-1)//ts+1):
            for col in range(x0//ts,(x0+w-1)//ts+1):
                i=row*((p.imagewidth+ts-1)//ts)+col
                if not p.databytecounts[i]:continue
                raw=zlib.decompress(chunk(url,p.dataoffsets[i],p.databytecounts[i]))
                piece=np.frombuffer(raw,dtype=p.dtype).reshape(ts,ts)
                if p.predictor==2:piece=np.cumsum(piece,axis=1,dtype=p.dtype)
                a,b=max(0,col*ts-x0),min(w,(col+1)*ts-x0)
                u,v=max(0,row*ts-y0),min(h,(row+1)*ts-y0)
                out[u:v,a:b]=piece[y0+u-row*ts:y0+v-row*ts,x0+a-col*ts:x0+b-col*ts]
        return out

def get(pair):
    id,band=pair
    target=store/(id+'-'+band+'.npz')
    if target.exists():return
    try:
        data=clip(scenes[id]['bands'][band])
        np.savez_compressed(target,data)
        print(id,band,data.shape,float(np.median(data)),flush=True)
    except Exception as e:
        print(id,band,repr(e),flush=True)
def read(id,band):
    with np.load(store/(id+'-'+band+'.npz')) as f:return f['arr_0']
scenes=json.loads((ROOT/'inventory.json').read_text())
def obtain(items):
    store.mkdir(exist_ok=True)
    with ThreadPoolExecutor(6) as p:
        for _ in range(2):
            list(p.map(get,items))
            items=[(i,b) for i,b in items if not (store/(i+'-'+b+'.npz')).exists()]
            if not items:return
    raise ValueError(f'Run again to retry {items}')
if __name__=='__main__':
    obtain([(id,'q') for id in sorted(scenes,key=lambda k:scenes[k]['cloud'])])
