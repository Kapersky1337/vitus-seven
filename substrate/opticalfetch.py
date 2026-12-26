"""Retrieve only the 6.3 km by 5.3 km region containing the seven footprints."""
from pathlib import Path
import csv,json,sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import fetch

def chunk(session,url,start,count):
    result=[]
    for i in range(0,count,360000):
        n=min(count-i,360000)
        resp=session.get(url,headers={'Range':f'bytes={start+i}-{start+i+n-1}'},timeout=30)
        if resp.status_code!=206 or len(resp.content)!=n: raise ValueError('Incomplete TIFF chunk')
        result.append(resp.content)
    return b''.join(result)

def main():
    fetch.W,fetch.H=6300,5300
    fetch.chunk=chunk
    scenes=json.loads((HERE.parent/'scenes.json').read_text())
    ids=[r['scene'] for r in csv.DictReader((HERE/'metadata.csv').open()) if r['scene'].startswith('S')]
    jobs=[(s,k,name) for s in ids for k,name in [('r','red'),('n','nir'),('q','scl')]]
    def process(job):
        s,k,name=job
        path=fetch.tiles/(s+'-core-'+k+'.npy')
        if path.exists():return
        try:
            cropped=fetch.band(scenes[s]['assets'][name],10,False)
            np.save(path,cropped)
            print(s,k,flush=True)
        except Exception as e: print(s,k,type(e).__name__,flush=True)
    for _ in range(3):
        with ThreadPoolExecutor(4) as pool:list(pool.map(process,jobs))
        if all((fetch.tiles/(s+'-core-'+k+'.npy')).exists() for s,k,_ in jobs):return
    raise RuntimeError('Some Sentinel windows unavailable. Run unchanged to retry.')
if __name__=='__main__':main()
