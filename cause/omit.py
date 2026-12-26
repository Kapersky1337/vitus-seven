"""Delete boundary observations, without using a contemporary level or a water mask."""
import numpy as np
from itertools import combinations
from scipy.linalg import cho_factor,cho_solve
from scipy.spatial.distance import cdist
from geometry import HERE,write

def kernel(a,b,length):
    u=cdist(a,b)*np.sqrt(5)/length
    return np.exp(-u)*(1+u+u*u/3)

def solve(picks,edge,query,length,amp,noise):
    data=np.vstack([picks,edge])
    x=data[:,:2]
    matrix=kernel(x,x,length)
    matrix.flat[::len(x)+1]+=(noise/amp)**2
    cf=cho_factor(matrix)
    features=kernel(query,x,length)
    # Include a second response of ones to examine the effect of the constant mean.
    responds=np.column_stack((data[:,2],np.ones(len(data))))
    coeff=cho_solve(cf,responds)
    influence=cho_solve(cf,features.T).T
    start=features@coeff
    inv=cho_solve(cf,np.eye(len(data))[:,-len(edge):])[-len(edge):]
    def without(indices):
        # Partitioned inverse identity for refitting after observation deletion.
        j=indices+len(picks)
        adjustment=np.linalg.solve(inv[np.ix_(indices,indices)],coeff[j])
        return start-influence[:,j]@adjustment
    return start,without

def run():
    z=np.load(HERE/'lattice.npz')
    pos=np.dstack([z['x']+z['dx'],z['y']+z['dy']])
    sites=pos[36:39,26:28].reshape(6,2)
    mid=sites.mean(axis=0)
    a=np.genfromtxt(HERE/'edge.csv',names=True,delimiter=',')
    b=np.c_[a['x'],a['y'],a['source_m']]
    out=[]
    sets=[]
    for radius in [3500,5000]:
        delta=np.linalg.norm(b[:,:2]-mid,axis=1)
        use=delta<radius
        edges=b[use]
        order=np.argsort(delta[use])
        near=order[:5]
        far=order[-5:]
        assert np.all(a['ring'][use]==0) and np.array_equal(np.sort(near),np.flatnonzero(delta[use]<=1000))
        source=z['soundings'][:,:3]
        source=source[np.linalg.norm(source[:,:2]-mid,axis=1)<radius]
        for spacing in [50,100,500,1000]:
            obs=source
            if spacing>50:
                idx=np.unique(np.floor(obs[:,:2]/spacing),axis=0,return_inverse=True)[1]
                obs=np.array([np.median(obs[idx==i],axis=0) for i in range(idx.max()+1)])
            for length,amp,noise in [(1765.476,155.939,10.45)]+[(l,150,s) for l in [1000,1500,2000] for s in [5,10,15]]:
                start,remove=solve(obs,edges,sites,length,amp,noise)
                # Check the partitioned solve against a fresh factorization.
                check,_=solve(obs,np.delete(edges,near,axis=0),sites,length,amp,noise)
                assert np.allclose(check,remove(near),atol=1e-6,rtol=0)
                scenarios={'all':start,**{f'omit{k}':remove(order[:k]) for k in range(1,10)},
                           'next5':remove(order[5:10]),'distant5':remove(far)}
                for k in range(6):
                    for selected in combinations(near,k):
                        result=remove(np.array(selected)) if selected else start
                        codes=a['id'][use][list(selected)].astype(int)
                        sets.append(dict(run=len(out)//3+1,removed=k,ids=' '.join(map(str,sorted(codes))),
                                         before_m=round(float(start[-1,0]),5),after_m=round(float(result[-1,0]),5)))
                for mean in (0,100,-100):
                    row=dict(radius_m=radius,spacing_m=spacing,length_m=length,amplitude_m=amp,noise_m=noise,prior_mean_m=mean)
                    for label,values in scenarios.items():
                        estimate=values[:,0]+mean*(1-values[:,1])
                        row[label+'_mean_m']=round(float(estimate.mean()),5)
                        row[label+'_peak_m']=round(float(estimate[-1]),5)
                    out.append(row)
    write('deletion.csv',out)
    write('subsets.csv',sets)
    for mean in (0,100,-100):
        d=[r for r in out if r['prior_mean_m']==mean]
        for label in [*(f'omit{k}' for k in range(1,10)),'next5','distant5']:
            for t in ['mean_m','peak_m']:
                delta=[r['all_'+t]-r[label+'_'+t] for r in d]
                heights=[r[label+'_'+t] for r in d]
                print(mean,label,t,np.round(np.percentile(delta,[0,50,100]),3),np.round(np.percentile(heights,[0,50,100]),3))

if __name__=='__main__':run()
