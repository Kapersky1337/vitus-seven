"""Save 10 m green and near-infrared windows and the common interior masks."""
from obtain import *
from scipy import ndimage as nd

def build():
    with np.load(ROOT.parent/'separation/wet.npz') as wet,np.load(ROOT.parent/'separation/reference.npz') as ref:
        masks={}
        for site in ('C','D','Tsitus'):
            ok=ref[site].copy()
            for day in dates:
                c=wet[ids[day]]
                q=c%16
                valid=(q>=2)&(q<=7)&(q!=3)&(c//16>=3)
                ok&=np.repeat(np.repeat(valid,2,axis=0),2,axis=1)
            masks[site]=ok
    windows={}
    keep=np.logical_or.reduce(list(masks.values()))
    for d in dates:
        for b in 'gn':
            a=read(ids[d],b)
            assert a.shape==(600,720)
            windows[d+b]=a[keep]
    np.savez_compressed(ROOT/'patches.npz',**windows,**masks)

if __name__=='__main__':build()
