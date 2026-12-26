"""Look for later public stereo strips without reading any raster data."""
import csv
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent
endpoint = 'https://stac.pgc.umn.edu/api/v1/search'
time_window = '2020-01-01T00:00:00Z/2026-12-26T00:00:00Z'
areas = {
    'center':'-143.35568,60.19481,-143.35567,60.19483',
    'vicinity':'-143.359,60.192,-143.352,60.198'
}
catalogs = ['arcticdem-strips-s2s041-2m,arcticdem-strips-s2s042-2m','earthdem-strips-s2s041-2m']
rows = []
for name, box in areas.items():
    for catalog in catalogs:
        query = dict(collections=catalog,bbox=box,datetime=time_window,limit=100)
        response = requests.get(endpoint,params=query,timeout=30)
        response.raise_for_status()
        result = response.json()
        if any(link['rel']=='next' for link in result['links']):
            raise RuntimeError('More than one page. Review additional items before counting.')
        items = result['features']
        rows.append(dict(area=name,catalog=catalog,hits=len(items),
                         ids=' '.join(i['id'] for i in items), url=response.url))
        print(name,catalog,len(items),flush=True)
with (ROOT/'coverage.csv').open('w', newline='') as f:
    writer=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
