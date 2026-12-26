"""Compare across-track-position relief at four fixed coordinates within each acquisition."""
from pathlib import Path
import csv
from collections import defaultdict
here=Path(__file__).resolve().parent
def rows(path):
    with path.open() as f:
        yield from csv.DictReader(f)
locations=[r for r in rows(here.parent/'laser/profile.csv') if 9<=int(r['segment'])<=12]
assert [int(r['segment']) for r in locations]==[9,10,11,12]
groups=defaultdict(dict)
for r in rows(here/'historical.csv'):
    if r['point']=='B_center':continue
    i=int(r['point'])-9
    ref=locations[i]
    assert float(r['lon'])==float(ref['longitude']) and float(r['lat'])==float(ref['latitude'])
    groups[r['utc'][:10]][i]=r
assert len(groups)==9
out=[]
def record(day,source,heights):
    rel=[round(y-heights[-1],5) for y in heights]
    out.append([day,source,*rel])
for day,group in sorted(groups.items()):
    assert len(group)==4
    if not all(g['accepted']=='1' and g['valid_cells']=='121' for g in group.values()):continue
    for source,key in [('ArcticDEM','center_m'),('Median','patch_p50_m')]:
        record(day,source,[float(group[i][key]) for i in range(4)])
assert len(out)==14
record('2026-08-13','ATL08',[float(g['terrain_m']) for g in locations])
with (here/'relief.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['day','source','north_m','inner_north_m','inner_south_m','south_m'])
    w.writerows(out)
for source in ['ArcticDEM','Median','ATL08']:
    values=[r[2] for r in out if r[1]==source]
    print(source,min(values),max(values))
