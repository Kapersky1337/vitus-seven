"""Extract four GeoTIFFs from the two public Farinotti archive members using HTTP ranges."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from zipfile import ZipFile, ZIP_STORED
import hashlib
import io
import requests
import struct
import time

ROOT='https://www.research-collection.ethz.ch/server/api/core/bitstreams/'
DEMS=ROOT+'4e038ca7-853b-425b-971d-5a43b1b408a9/content'
THICK=ROOT+'97ad1a2b-4c94-471c-b323-2c4df0a8f895/content'
IDS=['RGI60-17.05076','RGI60-17.00172']

class Remote(io.RawIOBase):
    def __init__(self,url,n,cache=None,origin=0,full=None):
        self.url,self.n,self.i,self.origin,self.full=url,n,0,origin,full or n
        self.cache={} if cache is None else cache
    def seekable(self):return True
    def readable(self):return True
    def tell(self):return self.i
    def seek(self,n,whence=0):
        self.i=[0,self.i,self.n][whence]+n
        return self.i
    def read(self,n=-1):
        a=self.origin+self.i
        end=self.origin+self.n
        b=min(a+n,end) if n>=0 else end
        if a>=b:return b''
        self.i=b-self.origin
        for (i,j),v in self.cache.items():
            if i<=a and j>=b:return v[a-i:b-i]
        i,j=a,min(end,max(a+65536,b))
        if j==end:i=min(i,max(self.origin,end-65536))
        for attempt in range(4):
            try:
                with requests.get(self.url,headers={'Range':f'bytes={i}-{j-1}'},stream=True,timeout=42) as r:
                    if r.status_code!=206 or r.headers.get('Content-Range')!=f'bytes {i}-{j-1}/{self.full}':raise ValueError('Invalid partial response')
                    v=r.content
                    if len(v)!=j-i:raise ValueError('Truncated archive block')
                self.cache[i,j]=v
                print(self.full,i,j-i,flush=True)
                return v[a-i:b-i]
            except (ValueError,requests.RequestException):
                if attempt==3:raise
                time.sleep(2**attempt)

def fetch(kind):
    dem=kind=='dem'
    remote=Remote(DEMS,3080190169) if dem else Remote(THICK,104627018)
    if dem:
        with ZipFile(remote) as main:
            info=main.getinfo('surface_DEMs_RGI60-17.zip')
            assert info.compress_type==ZIP_STORED
            remote.seek(info.header_offset)
            header=remote.read(30)
            base=info.header_offset+30+sum(struct.unpack_from('<HH',header,26))
            remote=Remote(DEMS,info.file_size,remote.cache,base,remote.full)
    with ZipFile(remote) as z:
        for rid in IDS:
            name=f'surface_DEMs_RGI60-17/surface_DEM_{rid}.tif' if dem else f'RGI60-17/{rid}_thickness.tif'
            data=z.read(name)
            target=Path(f'{rid}_{kind}.tif')
            target.write_bytes(data)
            print(name,hashlib.sha256(data).hexdigest(),flush=True)
if __name__=='__main__':
    with ThreadPoolExecutor(2) as pool:list(pool.map(fetch,['dem','thickness']))
