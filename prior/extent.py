"""Check the extent of the 1993 USGS figure and records in an OSM map extract."""
from pathlib import Path
import csv
import json
import sys
from urllib.request import Request, urlopen

base=Path(__file__).resolve().parent
# Northern graticule label, USGS Open-File Report 93-266, Figure 2, p.14.
north=60+11/60
features=json.loads((base.parent/'vitus.geojson').read_text())['features']
with (base/'extent.csv').open('w',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['site','south_lat','north_lat','figure_top_lat','entirely_north'])
    for feat in features:
        lat=[y for ring in feat['geometry']['coordinates'] for x,y in ring]
        out.writerow([feat['id'],min(lat),max(lat),round(north,8),int(min(lat)>north)])
assert len(features)==7
url='https://api.openstreetmap.org/api/0.6/map.json?bbox=-143.385,60.16,-143.26,60.215'
if len(sys.argv)>1:
    data=json.loads(Path(sys.argv[1]).read_text())
else:
    req=Request(url,headers={'User-Agent':'Vitus Lake open study / https://github.com/Kapersky1337/vitus-seven'})
    with urlopen(req,timeout=30) as response:
        data=json.load(response)
with (base/'map-objects.csv').open('w',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['kind','id','version','date','name','place','natural'])
    for item in data['elements']:
        tags=item.get('tags',{})
        if tags or item['type']!='node':
            out.writerow([item['type'],item['id'],item['version'],item['timestamp'][:10],*[tags.get(k,'') for k in ('name','place','natural')]])
