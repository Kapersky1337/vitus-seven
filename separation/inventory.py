"""Catalogue Sentinel-2 L2A passes in the warm months over a common tile."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests

def get(bounds):
    year,lo,hi=bounds
    params = {'collections':'sentinel-2-l2a','limit':500,
              'bbox':'-143.356,60.194,-143.355,60.195',
              'datetime':f'{year}-{lo}T00:00:00Z/{year}-{hi}T23:59:59Z'}
    r=requests.get('https://earth-search.aws.element84.com/v1/search',params=params,timeout=60)
    r.raise_for_status()
    obj=r.json()
    assert obj['numberMatched']==len(obj['features'])
    entries={}
    for item in obj['features']:
        id=item['id']
        if '_7VCG_' not in id:continue
        a=item['assets']
        props=item['properties']
        entries[id]=dict(date=props['datetime'], cloud=props['eo:cloud_cover'], bands={
          b:a[k]['href'] for b,k in [('s','swir16'),('g','green'),('n','nir'),('q','scl')]},
          offset=a['green']['raster:bands'][0].get('offset',0),
          baseline=props.get('s2:processing_baseline'),
          adjusted=props.get('earthsearch:boa_offset_applied'))
    print(year,len(entries),flush=True)
    return entries

if __name__=='__main__':
    with ThreadPoolExecutor(3) as p:
        scenes={k:v for year in p.map(get,[(y,a,b) for y in range(2023,2027) for a,b in [("05-01","06-30"),("07-01","08-31"),("09-01","10-31")]]) for k,v in year.items()}
    Path('inventory.json').write_text(json.dumps(scenes,sort_keys=True,indent=2)+'\n')
