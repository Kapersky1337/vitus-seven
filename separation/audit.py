"""Test whether native-grid water encloses a reference footprint and reaches the open lake."""
from pathlib import Path
import csv
import numpy as np
from scipy import ndimage as nd

ROOT=Path(__file__).resolve().parent
LABELS='A B C D E F Tsitus'.split()
def ref20():
    # Count exact 10 m reference squares under each aligned 20 m sample.
    with np.load(ROOT/'reference.npz') as ref:
        return {k:v.reshape(300,2,360,2).sum(axis=(1,3)).astype(int) for k,v in ref.items()}

def lake(w):
    """Largest 4-neighbor water body must meet the south AND an east or west edge."""
    labels,n=nd.label(w)
    if n:
        k=1+np.bincount(labels.ravel())[1:].argmax()
        chosen=labels==k
        if chosen[-1].any() and (chosen[:,0].any() or chosen[:,-1].any()):return chosen
    return np.zeros_like(w)

def regions(w):
    lbl,n=nd.label(~lake(w),structure=np.ones((3,3)))
    edges=np.unique(np.r_[lbl[0,:],lbl[-1,:],lbl[:,0],lbl[:,-1],0])
    areas=np.bincount(lbl.ravel(),minlength=n+1)
    return lbl,areas,edges

def measure(m,weights):
    # Match against a component completely enclosed by the main water body.
    lbl,area,edges=m
    h=np.bincount(lbl.ravel(),weights=weights.ravel(),minlength=len(area))
    h[edges]=0
    k=int(h.argmax())
    if not k:return 0.,0,0
    return float(h[k]/(4*area[k]+weights.sum()-h[k])),k,int(area[k])

def flags(q,v,refs):
    broad=(q>=2)&(q<=7)
    pure=q==6
    loose=((v<=4)&broad)
    connected=nd.binary_propagation((np.indices(q.shape)[0]==0)&~loose,mask=~loose,structure=np.ones((3,3)))
    masks={'class_only':pure,
           'loose450':(v<=2)&broad,
           **{f'wet{cut}':(v<=i)&pure for i,cut in enumerate([250,350,450,550,650])}}
    methods={label:regions(w) for label,w in masks.items()}
    eroded={j:regions(nd.minimum_filter(masks['wet450'],size=2*j+1,mode='nearest')) for j in (1,2)}
    for name in LABELS:
        r=refs[name]
        data={a:measure(m,r) for a,m in methods.items()}
        jacc,k,size=data['wet450']
        band={a:round(values[0],6) for a,values in data.items()}
        ok=jacc>=.5
        robust=all(data[a][0]>=.5 for a in data if a!='class_only')
        strong=[int(measure(eroded[j],r)[0]>=.5) for j in eroded]
        def share(mark):return round(float(r[mark].sum()/r.sum()),6)
        yield name,dict(**band, area_ha=round(size*.04,2),northern=share(connected),
                        water_class_fraction=share(q==6),snow_fraction=share(q==11),
                        poor_fraction=share(np.isin(q,[0,1,3,8,9,10])),
                        ring=int(ok),stable=int(robust),
                        after_1=int(ok and strong[0]),after_2=int(ok and strong[1]))

def result(rows,archive):
    refs=ref20()
    for row in rows:
        i=row['scene']
        if i not in archive:continue
        code=archive[i]
        for name,tests in flags(code%16,code//16,refs):
            available=int(row[name])<=(980 if name=='Tsitus' else 180)
            yield dict(scene=i,date=row['date'],site=name,clear=int(available),**tests)

def save(name,rows):
    with (ROOT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def summary(rows):
    bysite=[]
    for name in LABELS:
        valid=[r for r in rows if r['site']==name and r['clear']]
        sightings=[r for r in valid if r['ring']]
        first=sightings[0]['date'] if sightings else ''
        recent=sightings[-1]['date'] if sightings else ''
        prior=[r['date'] for r in valid if r['date']<first and r['northern']>=.5]
        counts={key:sum(r[key] for r in valid) for key in ('ring','stable','after_1','after_2')}
        years={f'y{y}':sum(r['date'].startswith(str(y)) for r in sightings) for y in range(2023,2027)}
        strict=[r for r in valid if r['stable'] and r['after_1'] and r['poor_fraction']==0 and r['snow_fraction']==0]
        bysite.append(dict(site=name,clear=len(valid),**counts,**years,last_north=prior[-1] if prior else '',
                     first=first,last=recent,class_only=sum(r['class_only']>=.5 for r in valid),
                     strict=len(strict),first_strict=strict[0]['date'] if strict else '',last_strict=strict[-1]['date'] if strict else ''))
    return bysite

if __name__=='__main__':
    with (ROOT/'screen.csv').open() as f:screen=list(csv.DictReader(f))
    with np.load(ROOT/'wet.npz') as archive:
        assert {r['scene'] for r in screen if int(r['keep'])}==set(archive.files)
        rows=list(result(screen,archive))
    save('rings.csv',rows)
    save('summary.csv',summary(rows))
    print((ROOT/'summary.csv').read_text())
