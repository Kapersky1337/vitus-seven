"""Download high-confidence ATL03 photons at the selected crossings at Viedma."""
from pathlib import Path
import json, requests, numpy as np
from concurrent.futures import ThreadPoolExecutor
here=Path(__file__).resolve().parent
def fetch(task):
    day,track,beam=task
    url=f'https://openaltimetry.earthdatacloud.nasa.gov/data/api/icesat2/atl03?date={day}&minx=-73.015&miny=-49.515&maxx=-72.995&maxy=-49.500&trackId={track}&beamNames={beam}&outputFormat=json'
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
        tasks=[('2026-05-23',1055,b) for b in ('gt3l','gt3r')]
        tasks.extend(('2022-05-20',895,b) for b in ('gt1l','gt1r'))
        list(pool.map(fetch,tasks))
