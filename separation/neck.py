"""Count the minimum water-labeled cells on a path from B to the north edge."""
import numpy as np
from scipy import ndimage as nd
from audit import ROOT, save
import csv

SEED=(97,94)
SYSTEM=np.ones((3,3),bool)
def breach(wet):
    """A path can move diagonally. Entering any wet cell costs one."""
    assert not wet[SEED]
    front=np.zeros_like(wet)
    front[0,:]=True
    dry=~wet
    seen=nd.binary_propagation(front&dry,structure=SYSTEM,mask=dry)
    depth=0
    while not seen[SEED]:
        front=nd.binary_dilation(seen,structure=SYSTEM)
        front[0,:]=True
        depth+=1
        seen=nd.binary_propagation(front,structure=SYSTEM,mask=dry|front)
    return depth

def summarize(entries,source):
    out=[]
    for row in entries:
        if row['site']!='B' or row['clear']!='1':continue
        i=row['scene']
        c=source[i]
        q=c%16
        v=c//16
        val={}
        for idx,cut in enumerate([250,350,450,550,650]):
            w=(q==6)&(v<=idx)
            val['breach_'+str(cut)]=breach(w) if not w[SEED] else ''
        out.append(dict(scene=i,date=row['date'],ring=row['ring'],**val))
    return out
if __name__=='__main__':
    with open(ROOT/'rings.csv') as f, np.load(ROOT/'wet.npz') as data:
        save('neck.csv',summarize(csv.DictReader(f),data))
