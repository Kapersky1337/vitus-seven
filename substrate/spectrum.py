"""Compare red-edge bands in complete 20 m blocks and repeatability in 10 m cells."""
from optical import masks,channels,HERE,TILES,write
from rededge import DATES,BANDS
import csv
import numpy as np
from scipy import ndimage as nd

def aggregate(a,f):
    return f(a.reshape(265,2,315,2),axis=(1,3))

def generate():
    m=masks()
    ids={row['scene'].split('_')[2]:row['scene'] for row in csv.DictReader((HERE/'metadata.csv').open()) if row['scene'].startswith('S')}
    dates={k:channels(s) for k,s in sorted(ids.items())}
    reference=dates['20260726']
    m['C_focus']=m['C']&reference[1]&(reference[0]>.3)
    rows=[]
    for day in sorted(DATES):
        scene=ids[day]
        n,ok,q=dates[day]
        bands={'B04':aggregate(np.load(TILES/(scene+'-core-r.npy')),np.mean)}
        for b,label in zip(BANDS,['B05','B06','B07','B8A','B11']):
            bands[label]=np.load(TILES/(scene+'-'+b+'.npy'))
        for name,mask in sorted(m.items()):
            select=aggregate(mask&ok,np.all)&np.logical_and.reduce([a>0 for a in bands.values()])
            row=dict(day=day,site=name,blocks=int(select.sum()))
            for label,a in bands.items():
                row[label]=round(float(np.median(a[select])*.0001),6) if select.any() else ''
            rows.append(row)
    write('spectra.csv',rows)
    rows=[]
    for cutoff in (.2,.3,.4,.5):
        common=m['C']&np.logical_and.reduce([ok&(n>cutoff) for k,(n,ok,_) in dates.items() if k.startswith('2026')])
        label,num=nd.label(common,np.ones((3,3),bool))
        largest=int(np.bincount(label.ravel())[1:].max()) if num else 0
        for day,(n,ok,q) in dates.items():
            sample=common&ok
            med=round(float(np.median(n[sample])),5) if sample.any() else ''
            rows.append(dict(strictly_above=cutoff,common_cells=int(common.sum()),components=int(num),
                             largest_cells=largest,day=day,usable=int(sample.sum()),median_ndvi=med,
                             scl4=int((sample&(q==4)).sum()),scl6=int((sample&(q==6)).sum())))
    write('repeat-c.csv',rows)

    rows=[]
    for steps in range(2,7):
        mask=m['C'] if steps==2 else nd.binary_erosion(m['C'],np.ones((3,3),bool),iterations=steps-2)
        for classes in ((2,3,4,5,6,7),(4,5,7),(4,5),(4,)):
            common=mask&np.logical_and.reduce([ok&(n>.3)&np.isin(q,classes)
                                              for k,(n,ok,q) in dates.items() if k.startswith('2026')])
            rows.append(dict(erosion_steps=steps,interior=int(mask.sum()),
                             allowed_classes=' '.join(map(str,classes)),common_over_30=int(common.sum())))
    write('buffers.csv',rows)
if __name__=='__main__':generate()
