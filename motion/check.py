"""Check the exact definition of 'within one pixel' and report failures by band."""
from analyze import *
with (ROOT/'shifts.csv').open() as file:
    rows=list(csv.DictReader(file))
with (ROOT/'tests.csv').open() as file:
    pairs=list(csv.DictReader(file))
assert len(pairs)==30 and len(rows)==15*4*78
def controls(r):
    columns=('start','end','method','band')
    return [s for s in rows if s['site'].startswith(r['site']+'-') and all(r[k]==s[k] for k in columns)]
for site in ('C','D'):
    p=[r for r in pairs if r['site']==site]
    assert all(int(r['agree']) and not int(r['edge']) for r in p)
    residuals=[np.hypot(int(r['dx'])-float(r['median_x']),int(r['dy'])-float(r['median_y'])) for r in p]
    assert max(residuals)==1
    print(site,'zero',residuals.count(0),'one',residuals.count(1),'controls beaten',sum(r['wrong_ge']=='0' for r in p))
    print('Pairs outside control 95th percentile',sum(float(r['control_95px'])<float(r['residual_px']) for r in p))
    for method in ('highpass','raw'):
        for band in 'gn':
            ss=[r for r in rows if r['site']==site and r['method']==method and r['band']==band]
            distances=[]
            for r in ss:
                c=controls(r)
                d=[int(r[k])-np.median([int(u[k]) for u in c]) for k in ['dy','dx']]
                distances.append(np.linalg.norm(d))
            print(method,band,'within 1 pixel',sum(int(x<=1) for x in distances),'reverse agreement',sum(int(r['agree']) for r in ss))
