"""Test sensitivity to misplaced and deliberately offset template patches."""
from analyze import *

def series(masks,arrays,days=DATES):
    rc=dict(regions(masks))
    tr={}
    for d in days:
        arr=[arrays[b,d]-nd.uniform_filter(arrays[b,d],3) for b in 'gn']
        tr[d]={s:np.hstack([track(a,pos) for a in arr])/np.sqrt(2) for s,pos in rc.items()}
    for x,y in combinations(sorted(days),2):
        for site in ['C','D']:
            a,b=tr[x][site],tr[y][site]
            u=result(a,b)
            ctrl=[s for s in rc if s.startswith(site+'-')]
            v=[result(tr[x][s],tr[y][s]) for s in ctrl]
            # How close to the grid origin are real Tsitus matches?
            ty,tx=np.median([[t['dy'],t['dx']] for t in v],axis=0)
            distances=[np.hypot(t['dx']-tx,t['dy']-ty) for t in v]
            wrong=[float(np.max(tr[y][s]@a[CENTER])) for s in ctrl]
            # Place the first template two pixels away, then try to recover it.
            injected=[t for t in OFFSETS if np.linalg.norm(t)==2]
            drifts=[]
            for dy,dx in injected:
                score=b@a[CENTER+7*dy+dx]
                drifts.append(np.linalg.norm(OFFSETS[int(score.argmax())]-[dy+ty,dx+tx]))
            yield dict(site=site,start=x,end=y,**u,n_control=len(ctrl),
                median_y=ty,
                median_x=tx,
                residual_px=round(float(np.hypot(u['dy']-ty,u['dx']-tx)),3),
                median_corr=round(float(np.median([t['corr'] for t in v])),4),
                control_95px=round(float(np.quantile(distances,.95,method='higher')),2),
                control_le1=sum(int(x<=1) for x in distances),
                wrong_ge=sum(int(z>=u['corr']) for z in wrong),wrong_max=round(max(wrong),4),
                recovered_exact=sum(int(z==0) for z in drifts),recovered_le1=sum(int(z<=1) for z in drifts))

if __name__=='__main__':
    with np.load(ROOT/'patches.npz') as f:
        save('tests.csv',list(series(*parse(f))))
