"""Read true-colour cartographic context from the two selected Sentinel-2 scenes."""
from concurrent.futures import ThreadPoolExecutor
import io,json,sys,zlib,time,requests
from pathlib import Path
import numpy as np
import tifffile
from PIL import Image
here=Path(__file__).resolve().parent
def chunk(url,start,n):
    block=65536
    def read(k):
        m=min(n-k,block)
        for step in range(6):
            try:
                with requests.get(url,headers={'Range':f'bytes={start+k}-{start+k+m-1}'},timeout=(6,14)) as response:
                    if response.status_code==206 and len(response.content)==m:
                        return response.content
            except requests.RequestException:
                pass
            time.sleep(step+1)
        raise IOError(f'unavailable range {start+k}')
    with ThreadPoolExecutor(3) as pool:
        return b''.join(pool.map(read,range(0,n,block)))
sites=json.loads((here.parent/'worldtest/sites.json').read_text())
def get(name,key,day):
    s=next(site for site in sites if site['id'].endswith(key))
    scene=next(v for v in s['scenes'] if v['selected'] and v['day']==day)
    url=scene['s'].replace('/B11.tif','/TCI.tif')
    print(day,name,url,flush=True)
    f=tifffile.TiffFile(io.BytesIO(chunk(url,0,65536)))
    src=f.pages[0]
    tags=src.geotiff_tags
    assert tags['ProjectedCSTypeGeoKey']==32718 and tags['ModelPixelScale'][0]==10
    src=f.pages[1]
    assert src.tilewidth==src.tilelength==512 and src.compression==8 and src.predictor==2
    x,y=s['cfg'][1]-2800,s['cfg'][2]+2800
    a,b=tags['ModelTiepoint'][3:5]
    u,v=int((x-a)/10),int((b-y)/10)
    assert u>=0 and v>=0 and x==a+10*u and y==b-10*v
    u,v=u//2,v//2
    size=630
    img=np.zeros((size,size,3),np.uint8)
    def fetch(arg):
        r,c=arg
        k=r*((src.imagewidth+511)//512)+c
        buf=chunk(url,src.dataoffsets[k],src.databytecounts[k])
        data=np.frombuffer(zlib.decompress(buf),np.uint8).reshape(512,512,3).cumsum(axis=1,dtype=np.uint8)
        print(name,r,c,flush=True)
        dy,dx=r*512-v,c*512-u
        y0,y1=max(0,dy),min(size,dy+512)
        x0,x1=max(0,dx),min(size,dx+512)
        img[y0:y1,x0:x1]=data[y0-dy:y1-dy,x0-dx:x1-dx]
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(fetch,[(r,c) for r in range(v//512,(v+size-1)//512+1) for c in range(u//512,(u+size-1)//512+1)]))
    dest=here/(name+'-'+day[:4]+'.jpg')
    Image.fromarray(img).save(dest,quality=92)
    print(dest.name,dest.stat().st_size,flush=True)
if __name__=='__main__':
    for site,idx,day in [('viedma','05076','2026-01-21'),('upsala','00172','2026-03-22')]:
        if not (here/(site+'-'+day[:4]+'.jpg')).exists():get(site,idx,day)
