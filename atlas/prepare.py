"""Join the paired model products to the published survey comparison and generate the atlas."""
from pathlib import Path
import csv,json
from statistics import median
root=Path(__file__).resolve().parents[1]
here=root/'atlas'
def read(p):
    with (root/p).open() as stream:return list(csv.DictReader(stream))
def key(v):
    return v['id'],int(v['row']),int(v['col'])
def lookup(v):
    return ('RGI60-17.05076' if v['site']=='Viedma' else 'RGI60-17.00172',int(v['row']),int(v['col']))
def save(name,records):
    with (here/name).open('w') as out:
        w=csv.DictWriter(out,fieldnames=records[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(records)

sites={s['id']:s for s in json.loads((root/'worldtest/sites.json').read_text())}
both={key(v):v for v in read('othermodel/inputs.csv')}
first={key(v):v for v in read('worldtest/sonar/depth.csv')}
cells=[]
for r in read('distance/matched.csv'):
    k=lookup(r)
    f=both[k]
    if not f['far_ice_m']:continue
    site=sites[k[0]]
    origin=site['native_origin_rc']
    survey=first[k]
    far=float(site['water_m'])-float(f['far_surface_m'])+float(f['far_ice_m'])
    assert int(r['n'])==int(survey['n'])
    assert abs(float(survey['survey_median_m'])-float(r['sonar_median_m']))<.0011
    cells.append(dict(site=r['site'],row=k[1],col=k[2],lat=float(survey['lat']),lon=float(survey['lon']),
                n=int(r['n']),far=round(far,4),ice=float(r['model_m']),sonar=float(r['sonar_median_m']),
                min=float(r['sonar_min_m']),max=float(r['sonar_max_m']),stress=int(r['survives']),
                interior=int(r['interior']),tight=int(r['tight']),east=k[2]-origin[1],south=k[1]-origin[0]))
save('comparison.csv',cells)
sweep=[]
for cut in range(0,901,5):
    for name in ['Both','Viedma','Upsala']:
        for scope in ['all','interior','tight']:
            part=[r for r in cells if (name=='Both' or r['site']==name) and (scope=='all' or r[scope])]
            sweep.append(dict(site=name,scope=scope,cut=cut,cells=len(part),
                        **{v:sum(a[v]>=cut for a in part) for v in ('far','ice','sonar','min','max')}))
save('sweep.csv',sweep)
main=next(q for q in sweep if q['site']=='Both' and q['scope']=='all' and q['cut']==500)
assert [main[k] for k in ('cells','far','ice','sonar','min')]==[475,0,0,121,103]
assert sum(r['n'] for r in cells)==11316
assert sum(r['stress'] for r in cells)==70
assert sum(r['sonar']>max(r['far'],r['ice']) for r in cells)==350
case=next(r for r in cells if r['site']=='Viedma' and r['row']==518 and r['col']==345)
assert [round(case[k],2) for k in ['far','ice','sonar']]==[18.33,398.01,848.44]
print(main)
for name in ['Both','Viedma','Upsala']:
    print(name)
    for scope in ['all','interior','tight']:
        part=[r for r in cells if (name=='Both' or r['site']==name) and (scope=='all' or r[scope])]
        print(scope,len(part),sum(r['sonar']>=500 for r in part),sum(r['n'] for r in part),sum(r['stress'] for r in part))
