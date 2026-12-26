"""Local, deterministic Matérn sensitivity test. Differs from production in README."""


import numpy as np
from scipy.spatial.distance import cdist
from scipy.linalg import cho_solve,cho_factor
from geometry import HERE,write

# Two adjacent laser beams cross three consecutive rows of the same high residual patch.
sites=[(i,j) for i in (36,37,38) for j in (26,27)]
z=np.load(HERE/'lattice.npz')
node=np.dstack([z['x']+z['dx'],z['y']+z['dy']])
test=np.array([node[t] for t in sites])
mid=test.mean(axis=0)
old=np.array([z['bed'][t] for t in sites])
anchors=np.genfromtxt(HERE/'edge.csv',names=True,delimiter=',')
shore=np.genfromtxt(HERE/'shore.csv',names=True,delimiter=',')
ids=shore['id'][shore['water_dates']==5]
laser=13.37  # approximate observed lake surface in August, a high bound on submerged ground
target=old.mean()

def kernel(x,y,scale):
    d=cdist(x,y)*np.sqrt(5)/scale
    return np.exp(-d)*(1+d+d*d/3)

def select(radius,spacing):
    p=z['soundings'][:,:3]
    p=p[np.linalg.norm(p[:,:2]-mid,axis=1)<radius]
    if spacing>50:
        index=np.unique(np.floor(p[:,:2]/spacing),axis=0,return_inverse=True)[1]
        p=np.array([np.median(p[index==i],axis=0) for i in range(index.max()+1)])
    b=np.c_[anchors['x'],anchors['y'],anchors['source_m']]
    inside=np.linalg.norm(b[:,:2]-mid,axis=1)<radius
    assert not anchors['ring'][inside].any()
    return p,b[inside],anchors['id'][inside]

def evaluate(p,b,n,scale,amplitude,noise):
    coords=np.r_[p[:,:2],b[:,:2]]
    f=kernel(coords,coords,scale)+(noise/amplitude)**2*np.eye(len(coords))
    c=kernel(test,coords,scale)
    weights=cho_solve(cho_factor(f),c.T).T
    observed=np.r_[p[:,2],b[:,2]]
    actual=weights@observed
    blind=c[:,:len(p)]@cho_solve(cho_factor(f[:len(p),:len(p)]),p[:,2])
    # Hold all radar observations and covariance parameters fixed.
    def change(ids,deltas=None):
        idx=[int(np.flatnonzero(n==i)[0]) for i in ids]
        if deltas is None:deltas=b[idx,2]-laser
        return actual-weights[:,len(p)+np.array(idx)]@deltas
    near=[1035,1034,1033]
    far=[1027,1028,1029]
    drop=np.array([b[n==i,2].item()-laser for i in near])
    new=change([i for i in n if i in ids])
    placebo=change(far,drop)
    return dict(as_archived_edge=actual,lake_edge=new,near_three=change(near),
                distant_three=placebo,one_nearest=change([1035]),radar_only=blind)

def run():
    out=[]
    details=[]
    for radius in (3500,5000):
        for spacing in (50,100,500,1000):
            p,b,n=select(radius,spacing)
            # Archived iteration 900 of the example run and nine bracketing variants.
            params=[(1765.476,155.939,10.45)]+[(l,150,noise) for l in (1000,1500,2000) for noise in (5,10,15)]
            for k,(l,a,s) in enumerate(params):
                re=evaluate(p,b,n,l,a,s)
                def value(v):return round(float(v),4)
                raw=re['as_archived_edge']
                rec=dict(radius_m=radius,spacing_m=spacing,length_m=l,amplitude_m=a,noise_m=s,
                    peak_before_m=value(raw[-1]),peak_after_m=value(re["lake_edge"][-1]),
                    peak_drop_m=value(raw[-1]-re["lake_edge"][-1]),
                    n_picks=len(p),n_edges=len(b),n_changed=np.isin(n,ids).sum(),
                    released_mean_m=value(target),proxy_rmse_m=value(np.mean((old-raw)**2)**.5),
                    **{key+'_mean_m':value(r.mean()) for key,r in re.items()},
                    lake_drop_m=value((raw-re['lake_edge']).mean()),
                    near_drop_m=value((raw-re['near_three']).mean()),
                    distant_drop_m=value((raw-re['distant_three']).mean()))
                out.append(rec)
                if k==0 and radius==5000:
                    for q,t in enumerate(sites):
                        details.append(dict(site='R%dC%d'%t,spacing_m=spacing,released_m=value(old[q]),
                             **{key+'_m':value(r[q]) for key,r in re.items()}))
                    print(rec)
    write('sensitivity.csv',out)
    write('examples.csv',details)
    for key in ['as_archived_edge_mean_m','proxy_rmse_m','lake_edge_mean_m','radar_only_mean_m',
                'lake_drop_m','near_drop_m','distant_drop_m']:
        vals=np.array([r[key] for r in out])
        print(key,np.percentile(vals,[0,50,100]))

if __name__=='__main__':run()
