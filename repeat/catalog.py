from pathlib import Path
from collections import Counter
import requests
bbox='-143.375,60.186,-143.278,60.204'
r=requests.get('https://cmr.earthdata.nasa.gov/search/granules.json',params=dict(short_name='ATL03',version='007',bounding_box=bbox,page_size=800,provider='NSIDC_CPRD'),timeout=40)
r.raise_for_status()
gs=[x['title'].split('.h5')[0]+'.h5' for x in r.json()['feed']['entry']]
print(len(gs),Counter(g[21:25] for g in gs))
Path(__file__).with_name('catalog.txt').write_text('\n'.join(gs)+'\n')
