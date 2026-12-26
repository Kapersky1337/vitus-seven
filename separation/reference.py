"""Recreate the fixed footprints from the 1 September 2026 water mask."""
import csv,sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd

ROOT=Path(__file__).resolve().parent

def build(source):
    with np.load(source) as f:
        water=f['20260901'][1].astype(bool)
    labels,_=nd.label(~water,structure=np.ones((3,3)))
    refs={}
    with (ROOT/'points.csv').open() as f:
        for row in csv.DictReader(f):
            x,y=float(row['x']),float(row['y'])
            k=labels[round(y),round(x)]
            assert k>0
            m=labels==k
            cy,cx=nd.center_of_mass(m)
            assert abs(y-cy)<.01 and abs(x-cx)<.01
            assert np.count_nonzero(m)==round(100*float(row['base_ha']))
            refs[row['label']]=m
    return refs

if __name__=='__main__':
    source=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/'laser/site_b.npz'
    refs=build(source)
    target=ROOT/'reference.npz'
    if target.exists():
        with np.load(target) as other:
            assert set(refs)==set(other.files)
            for k,v in refs.items():
                assert np.array_equal(other[k],v)
    else:
        np.savez_compressed(target,**refs)
    print(len(refs),'reference footprints verified')
