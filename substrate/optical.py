"""Check optical greenness on the interior 10 m cells of the seven reference masks."""
from scipy import ndimage as nd
from thermal import HERE,TILES,write
import numpy as np
import csv

def masks():
    masks={}
    first,water=np.load(HERE.parent/'laser/site_b.npz')['20260901'].astype(bool)
    label,n=nd.label(~water,np.ones((3,3),bool))
    for row in csv.DictReader((HERE.parent/'all-candidates.csv').open()):
        if not row['label']:continue
        key=label[round(float(row['y'])),round(float(row['x']))]
        mask=label==key
        assert key>0 and int(mask.sum())==round(float(row['base_ha'])*100)
        if row['label']=='B':assert np.array_equal(mask,first)
        assert not (mask[530:].any() or mask[:,630:].any())
        masks[row['label']]=nd.binary_erosion(mask[:530,:630],structure=np.ones((3,3),bool),iterations=2)
    return masks

def channels(s):
    n,r,q=(np.load(TILES/(s+'-core-'+k+'.npy')).astype(float) for k in 'nrq')
    ndvi=(n-r)/np.maximum(n+r,1)
    return ndvi,(n>0)&(r>0)&(q>1)&(q<=7),q

def generate():
    mask=masks()
    records=[]
    subset=[r for r in csv.DictReader((HERE/'metadata.csv').open()) if r['scene'].startswith('S')]
    dates={}
    pixels=[]
    for row in sorted(subset,key=lambda r:r['scene'].split('_')[2]):
        s=row['scene']
        assert row['offset_applied']=='True'
        dt=s.split('_')[2]
        ndvi,valid,q=channels(s)
        dates[dt]=(ndvi,valid)
        for y,x in zip(*np.nonzero(mask['C'])):
            pixels.append(dict(day=dt,x=int(x),y=int(y),scl=int(q[y,x]),
                               ndvi=round(float(ndvi[y,x]),6) if valid[y,x] else ''))
        for name,m in sorted(mask.items()):
            ok=m&valid
            out=dict(scene=s,day=dt,site=name,cells=int(m.sum()),usable=int(ok.sum()),
                     scl4_vegetation=int((m&(q==4)).sum()),scl6_water=int((m&(q==6)).sum()))
            for p in (10,50,90,100):
                out[f'ndvi_p{p}']=round(float(np.percentile(ndvi[ok],p)),4) if ok.any() else ''
            for cut in (.2,.3,.4,.5):
                out['over_'+str(round(cut*100))]=int((ok&(ndvi>cut)).sum())
            records.append(out)
    write('optical.csv',records)
    write('interior-c.csv',pixels)
    return mask,dates
if __name__=='__main__':
    generate()
