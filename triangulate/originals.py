"""Original bed-model components, in the producers' own grids for Bering Glacier."""
from pathlib import Path
import requests,hashlib
from concurrent.futures import ThreadPoolExecutor
import time
h='RGI60-01.13635'
cluster='https://cluster.klima.uni-bremen.de/~fmaussion/icevol/'
urls={'f_thick':cluster+f'composite/RGI60-01/{h}_thickness.tif',
      'iceboost':f'https://amzn-s3-iceboost.s3.eu-south-1.amazonaws.com/RGI62/rgi1/{h}.tif'}
def fetch(key):
    dst=Path(key+'.tif')
    if not dst.exists():
        for i in range(3):
            try:
                with requests.get(urls[key],timeout=(10,50),stream=True) as r:
                    r.raise_for_status()
                    if int(r.headers.get('Content-Length','0'))>200_000_000: raise ValueError('Check source size')
                    with dst.with_suffix('.partial').open('wb') as stream:
                        for chunk in r.iter_content(chunk_size=262144):stream.write(chunk)
                dst.with_suffix('.partial').rename(dst)
                break
            except requests.RequestException as e:print(key,str(e)[:110],flush=True);time.sleep(4)
    if dst.exists(): print(key,dst.stat().st_size,hashlib.sha256(dst.read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:list(pool.map(fetch,urls))
