"""Fetch exact 20 m SCL cells coincident with Greenland sounding cells. Cache scene blocks."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import csv, io, zlib, time
import requests, numpy as np, tifffile
from pyproj import Transformer
here=Path(__file__).resolve().parent
cache=here/'tiles'
scenes=['S2A_23VMH_20240717_0_L2A','S2B_23VMH_20250905_0_L2A','S2A_23VMH_20260907_1_L2A']
def part(url,a,n):
    for attempt in range(4):
        try:
            with requests.get(url,headers={'Range':f'bytes={a}-{a+n-1}'},timeout=35,stream=True) as r:
                if r.status_code!=206 or len(r.content)!=n:raise IOError('Missing range')
                if not r.headers['Content-Range'].startswith(f'bytes {a}-{a+n-1}/'):raise IOError('Wrong range')
                return r.content
        except (IOError,requests.RequestException):
            if attempt==3:raise
            time.sleep(2)
def samples(cells):
    # Transform a small enclosing window into the optical grid, then use exact centre containment.
    ij=np.array(cells,dtype=int)
    xy=Transformer.from_crs(4326,32623,always_xy=True)
    geo=Transformer.from_crs(32623,4326,always_xy=True)
    x,y=xy.transform((ij[:,1]+.5)/240-60,75-(ij[:,0]+.5)/240)
    rr=((6800040-y)//20).astype(int)
    cc=((x-399960)//20).astype(int)
    i,j=np.mgrid[-15:16,-12:13].reshape(2,-1)
    r=(rr[:,None]+i).ravel()
    c=(cc[:,None]+j).ravel()
    lon,lat=geo.transform(399960+20*(c+.5),6800040-20*(r+.5))
    ri=np.floor(240*(75-lat)).astype(int)
    ci=np.floor(240*(60+lon)).astype(int)
    k=np.repeat(np.arange(len(ij)),len(i))
    ok=(ri==ij[k,0])&(ci==ij[k,1])
    assert np.all((r[ok]>=0)&(c[ok]>=0)&(r[ok]<5490)&(c[ok]<5490))
    return k[ok],r[ok],c[ok]
def url(scene,band):
    d=scene.split('_')[2]
    return f'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/23/V/MH/{d[:4]}/{int(d[4:6])}/{scene}/{band}.tif'
def fetch(target,r,c):
    key=target.split('/')[-2]+'-'+target.split('/')[-1]
    def block(a,n):
        name=cache/f'{key}-{a}.bin'
        if not name.is_file():
            name.write_bytes(part(target,a,n))
        b=name.read_bytes()
        assert len(b)==n
        return b
    with tifffile.TiffFile(io.BytesIO(block(0,8192))) as tif:
        q=tif.pages[0]
        tags=q.geotiff_tags
        assert q.shape==(5490,5490) and int(tags['ProjectedCSTypeGeoKey'])==32623
        assert list(tags['ModelTiepoint'][3:5])==[399960,6800040] and tags['ModelPixelScale'][0]==20
        assert q.compression in (8,32946) and q.predictor in (1,2) and tif.byteorder=='<'
        ts=q.tilewidth
        assert ts==q.tilelength
        select=(r//ts)*((5490+ts-1)//ts)+c//ts
        out=np.zeros(len(r),q.dtype)
        def fill(k):
            n=q.databytecounts[k]
            if n==0:return
            tile=np.frombuffer(zlib.decompress(block(q.dataoffsets[k],n)),q.dtype).reshape(ts,ts)
            if q.predictor==2:tile=np.cumsum(tile,axis=1,dtype=q.dtype)
            z=select==k
            out[z]=tile[r[z]%ts,c[z]%ts]
        with ThreadPoolExecutor(4) as pool:list(pool.map(fill,np.unique(select)))
        return out
if __name__=='__main__':
    cache.mkdir(exist_ok=True)
    cells=[(int(a['i']),int(a['j'])) for a in csv.DictReader((here/'cells.csv').open())]
    k,r,c=samples(cells)
    np.set_printoptions(precision=3)
    print('Pixels',len(k),np.percentile(np.bincount(k),[0,50,100]),flush=True)
    masks={}
    for scene in scenes:
        scl=fetch(url(scene,'SCL'),r,c)
        print(scene,np.unique(scl,return_counts=True),flush=True)
        masks[scene]=scl
    np.savez_compressed(here/'masks.npz',**masks)
