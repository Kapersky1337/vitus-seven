"""Reprint the earlier all-site search, then repeat the original site's later query."""
from strips import history,HERE
from concurrent.futures import ThreadPoolExecutor
import csv, json
from shapely.geometry import shape,MultiPoint
from pathlib import Path
late=history.strips()
history.QUERY.update(bbox='-143.358,60.186,-143.345,60.193',datetime='2007-01-01T00:00:00Z/2016-07-31T23:59:59Z')
camera=MultiPoint(list(history.POINTS.values()))
scenes=history.strips()
inside={i['id']:bool(shape(i['geometry']).covers(camera)) for i in scenes}
with (HERE/'strip-selection.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['strip','all_six_inside'])
    for k,v in inside.items():w.writerow([k,int(v)])
def sample(i):
    name=i['id']
    cache=Path('.vitus-cache')
    cache.mkdir(exist_ok=True)
    out=cache/(name+'.json')
    if out.exists():return json.loads(out.read_text())
    try:
        with history.rio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_NUM_THREADS='1',
                 GDAL_HTTP_TIMEOUT='70', GDAL_HTTP_MAX_RETRY='2', CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',
                 CPL_VSIL_CURL_USE_HEAD='NO'):
            rows=list(history.evaluate(i))
    except Exception as err:
        print('failed',name,type(err).__name__,str(err)[:100],flush=True)
        return []
    print(name[:28], [r['patch_p50_m'] for r in rows],flush=True)
    out.write_text(json.dumps(rows))
    return rows
targets=[s for s in scenes if inside[s['id']]]+late
with ThreadPoolExecutor(4) as p:
    rows=[r for group in p.map(sample,targets) for r in group]
print('retained',len(rows),flush=True)
assert len(rows)==6*len(targets), 'Re-run this script to retry failed reads'
rows.sort(key=lambda r:(r["utc"],r["strip"]))
with (HERE/'historical.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
