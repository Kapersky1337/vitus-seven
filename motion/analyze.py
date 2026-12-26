"""Integer translation test over fixed interior pixels. Never read the perimeter."""
import numpy as np
from scipy import ndimage as nd
from pathlib import Path
from itertools import combinations,product
import csv
ROOT=Path(__file__).resolve().parent
DATES=['20240921','20250901','20260911','20250708','20250728','20260901']
SITES=['C','D','Tsitus']
OFFSETS=np.array(list(product(range(-3,4),repeat=2)))
CENTER=24

def normalized(a):
    a=a-a.mean(axis=-1,keepdims=True)
    return a/np.maximum(1e-10,np.linalg.norm(a,axis=-1,keepdims=True))

def track(array,rc):
    """Return mean-centered unit-length patches for every trial displacement."""
    rows,cols=rc[:,:,None]+OFFSETS.T[:,None,:]
    return normalized(array[rows,cols].T)

def result(a,b):
    f=b@a[CENTER]
    r=a@b[CENTER]
    k=int(np.argmax(f))
    l=int(np.argmax(r))
    dr,dc=OFFSETS[k]
    gap=f[k]-np.max(f[np.max(np.abs(OFFSETS-OFFSETS[k]),axis=1)>1])
    return dict(corr=round(float(f[k]),4),gap=round(float(gap),4),zero=round(float(f[CENTER]),4),dy=int(dr),dx=int(dc),
                reverse_y=int(OFFSETS[l,0]),reverse_x=int(OFFSETS[l,1]),
                agree=int((OFFSETS[l]==-OFFSETS[k]).all()),edge=int(max(abs(dr),abs(dc))==3))

def regions(masks):
    core={s:nd.minimum_filter(m,size=9) for s,m in masks.items()}
    for site in ('C','D'):
        rc=np.array(np.where(core[site]))
        yield site,rc
        # Copy the exact template shape to non-overlapping Tsitus interior patches.
        base=rc-rc.min(axis=1,keepdims=True)
        h,w=base.max(axis=1)+1
        loc=core['Tsitus']
        n=0
        for y in range(0,loc.shape[0]-h,h+2):
            for x in range(0,loc.shape[1]-w,w+2):
                shifted=base+np.array([[y],[x]])
                if loc[tuple(shifted)].all():
                    n+=1
                    yield f'{site}-Tsitus-{n:02}',shifted

def parse(f):
    masks={s:f[s] for s in SITES}
    keep=np.logical_or.reduce(list(masks.values()))
    arrays={}
    for day in DATES:
        for b in 'gn':
            img=np.zeros(keep.shape,dtype=float)
            img[keep]=f[day+b]
            arrays[b,day]=img
    return masks,arrays

def survey(masks,arrays,days=DATES):
    rc=dict(regions(masks))
    for band in 'gn':
        for method in ['highpass','raw']:
            tr={}
            for d in days:
                img=arrays[band,d]
                if method=='highpass':img=img-nd.uniform_filter(img,3)
                tr[d]={site:track(img,coords) for site,coords in rc.items()}
            for x,y in combinations(sorted(days),2):
                for site,co in rc.items():
                    yield dict(site=site,start=x,end=y,band=band,method=method,size=co.shape[1],**result(tr[x][site],tr[y][site]))
def save(name,rows):
    with (ROOT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
if __name__=='__main__':
    with np.load(ROOT/'patches.npz') as f:
        rows=list(survey(*parse(f)))
        save('shifts.csv',rows)
