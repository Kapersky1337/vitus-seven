"""Retrieve and inspect 20 m bands around the red to NIR transition, independently of B08."""
from opticalfetch import HERE,fetch,chunk
import numpy as np
from concurrent.futures import ThreadPoolExecutor
import requests,json,csv
from pathlib import Path

DATES=('20260726','20250728','20260901','20240820')
BANDS=('rededge1','rededge2','rededge3','nir08','swir16')
def collect():
    fetch.W,fetch.H=6300,5300
    fetch.chunk=chunk
    scenes=json.loads((HERE.parent/'scenes.json').read_text())
    urls={}
    for day in DATES:
        key=next(k for k in scenes if day in k)
        r=requests.get('https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/'+key,timeout=30)
        r.raise_for_status()
        item=r.json()
        assert item['properties']['earthsearch:boa_offset_applied'] is True
        for band in BANDS:
            urls[(key,band)]=item['assets'][band]['href']
    def download(job):
        key,band=job
        path=fetch.tiles/(key+'-'+band+'.npy')
        if path.exists():return
        try:
            a=fetch.band({'href':urls[job]},20,False)
            np.save(path,a)
            print(key,band,flush=True)
        except Exception as e:print(key,band,type(e).__name__,flush=True)
    for _ in range(3):
        with ThreadPoolExecutor(3) as pool:list(pool.map(download,urls))
        if all((fetch.tiles/(k+'-'+b+'.npy')).exists() for k,b in urls):return
    raise RuntimeError('Missing band files. Retry unchanged.')
if __name__=='__main__':collect()
