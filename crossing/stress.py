"""Vary photon count, height concentration and grid positioning without refitting the surface."""
from pathlib import Path
import csv, itertools, math
root=Path(__file__).resolve().parent
all_rows=list(csv.DictReader((root/'wider.csv').open()))
out=[]
for count,span,size in itertools.product([50,100,200,500],[.4,.5,.75],[1,3,5]):
    by_cell={}
    for r in all_rows:
        if int(r['all_10m'])<90 or r['wet_10m']!=r['all_10m'] or int(r['photons'])<count:continue
        if float(r['p90'])-float(r['p10'])>span:continue
        key='bed_m' if size==1 else f'min_lower_{size}x{size}'
        if not r[key] or not math.isfinite(float(r[key])):continue
        ident=r['center_lat'],r['center_lon']
        by_cell.setdefault(ident,[]).append(float(r[key])-float(r['median']))
    out.append(dict(min_photons=count,max_interdecile_m=span,window=size,cells=len(by_cell),
                    positive=sum(min(v)>0 for v in by_cell.values()),over50=sum(min(v)>50 for v in by_cell.values())))
with (root/'stress.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=out[0].keys(),lineterminator='\n')
    w.writeheader();w.writerows(out)
for size in [1,3,5]:
    base=[z for z in out if z['window']==size and z['max_interdecile_m']==.5 and z['min_photons']==100]
    print(base)
    q=[z['over50'] for z in out if z['window']==size]
    print(min(q),max(q))
