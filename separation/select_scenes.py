"""Select clear scenes using only SCL. Avoid reading invalid spectral windows."""
import csv
from acquire import ROOT,scenes,read,store,obtain
from pathlib import Path
import numpy as np

REF='S2B_7VCG_20260901_0_L2A'
LABELS='A B C D E F Tsitus'.split()
def candidates():
    with (ROOT/'points.csv').open() as f:
        return {row['label']:(float(row['x']),float(row['y'])) for row in csv.DictReader(f)}
def clear_flags(i,q):
    row={'scene':i,'date':scenes[i]['date'][:10]}
    poor=np.isin(q,[0,1,3,8,9,10])
    for name,(x,y) in candidates().items():
        r,c=int(y//2),int(x//2)
        w=70 if name=='Tsitus' else 30
        patch=poor[r-w:r+w,c-w:c+w]
        assert patch.shape==(2*w,2*w)
        row[name]=int(patch.sum())
    row['keep']=int(any(clear(row,k) for k in LABELS))
    return row
def clear(row,k):
    limit=980 if k=='Tsitus' else 180
    return int(row[k])<=limit
def write(file,rows):
    with (ROOT/file).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def create_selection():
    rows=[clear_flags(i,read(i,'q')) for i in sorted(scenes,key=lambda k:scenes[k]['date'])]
    write('screen.csv',rows)
    print(len(rows),sum(r['keep'] for r in rows))
    return rows
if __name__=='__main__':create_selection()
