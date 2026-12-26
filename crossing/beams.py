"""Download high-confidence ATL03 photons at the two known tracks in the audit rectangle."""
from pathlib import Path
import json, requests, numpy as np
from concurrent.futures import ThreadPoolExecutor
here=Path(__file__).resolve().parent
def fetch(task):
    day,track,beam=task
    url=f'https://openaltimetry.earthdatacloud.nasa.gov/data/api/icesat2/atl03?date={day}&minx=-143.375&miny=60.186&maxx=-143.278&maxy=60.204&trackId={track}&beamNames={beam}&outputFormat=json'
    target=here/f'{day}-{beam}.npz'
    if target.exists(): return
    r=requests.get(url,timeout=60)
    r.raise_for_status()
    a=r.json()
    if not isinstance(a,list):
        print(day,beam,str(a)[:95]);return
    lines=[k['data'] for s in a if s['beam_name']==beam for k in s['series'] if k['name']=='High']
    print(day,beam,[len(t) for t in lines],flush=True)
    if lines and lines[0]:
        np.savez_compressed(target,photons=np.array(lines[0]),source=np.array(url))
if __name__=='__main__':
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(fetch,[(d,t,b) for d,t in [('2026-08-13',929),('2025-07-16',464)] for b in ('gt2r','gt1l','gt1r','gt2l')]))
