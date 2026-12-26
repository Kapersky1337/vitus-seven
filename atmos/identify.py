import requests,csv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
def get(row):
 key=row['scene'].replace('L2A','L1C')
 url='https://earth-search.aws.element84.com/v1/collections/sentinel-2-l1c/items/'+key
 r=requests.get(url,timeout=12);r.raise_for_status()
 j=r.json()
 for k in ('red','nir'):
  a=j['assets'][k]; b=a['raster:bands'][0]
  assert b['offset']==-.1 and b['scale']==.0001 and a['proj:transform'][:6]==[10,0,300000,0,-10,6700020],(a,b)
 return dict(day=key.split('_')[2],id=key,url=url,red=j['assets']['red']['href'],nir=j['assets']['nir']['href'],product=j['properties']['s2:product_uri'])
if __name__=='__main__':
 with ThreadPoolExecutor(4)as pool:data=list(pool.map(get,csv.DictReader((Path(__file__).resolve().parent.parent/'substrate/metadata.csv').open())))
 with Path(__file__).with_name('scenes.csv').open('w')as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n');w.writeheader();w.writerows(sorted(data,key=lambda r:r['day']))
