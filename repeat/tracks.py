"""Query NASA OpenAltimetry for ATL08 segments from two ground tracks, including null searches."""
import csv,json,requests
from pathlib import Path
import time,datetime
from concurrent.futures import ThreadPoolExecutor
here=Path(__file__).resolve().parent
catalog=dict(short_name='ATL03',version='007',bounding_box='-143.375,60.186,-143.278,60.204',page_size=800,provider='NSIDC_CPRD')
def get(s):
    d=datetime.datetime.strptime(s[6:14],'%Y%m%d').date()
    rgt=int(s[21:25])
    if rgt not in [464,929]:return
    url='https://openaltimetry.earthdatacloud.nasa.gov/data/api/icesat2/atl08?date='+str(d)+'&minx=-143.375&miny=60.186&maxx=-143.278&maxy=60.204&trackId='+str(rgt)+'&beamNames=gt1l&beamNames=gt1r&beamNames=gt2l&beamNames=gt2r&beamNames=gt3l&beamNames=gt3r&outputFormat=json'
    dest=Path(str(d)+'.json')
    for i in range(3):
        try:
            if not dest.exists():
                response=requests.get(url,timeout=23)
                response.raise_for_status()
                data=response.json()
                assert 'series' in data and data['product']=='ATL08'
                dest.write_text(json.dumps(data))
            data=json.loads(dest.read_text())
            rows=[]
            for b in data['series']:
                for point in b['lat_lon_elev_canopy']:
                    rows.append(dict(day=str(d),track=rgt,beam=b['beam'],strong=int(b['isStrongBeam']),lat=point[0],lon=point[1],h=point[2]))
            print(d,rgt,len(rows),flush=True)
            return [s,str(d),rgt,len(rows),url],rows
        except Exception as exc:
            print(d,rgt,type(exc).__name__,str(exc)[:70],flush=True)
            time.sleep(2*i)
    return [s,str(d),rgt,'unavailable',url],[]
if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:
        values=[item for item in pool.map(get,(here/'catalog.txt').read_text().splitlines()[::-1]) if item]
    with (here/'requests.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['granule','date','rgt','rows','url'])
        for a,rows in values:w.writerow(a)
    with (here/'segments.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=['day','track','beam','strong','lat','lon','h'],lineterminator='\n')
        w.writeheader()
        for a,rows in values:w.writerows(rows)
