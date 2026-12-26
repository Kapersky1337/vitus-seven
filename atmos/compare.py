"""Top-of-atmosphere check of the same Sentinel-2 exposures."""
import csv,struct,io
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
from patch import rewrite

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
CACHE=Path('toa-tiles')

def masks():
    first,water=np.load(ROOT/'laser/site_b.npz')['20260901'].astype(bool)
    label,num=nd.label(~water,np.ones((3,3),bool))
    masks={}
    for row in csv.DictReader((ROOT/'all-candidates.csv').open()):
        if not row['label']:continue
        key=label[round(float(row['y'])),round(float(row['x']))]
        a=label==key
        assert key>0 and a.sum()==round(float(row['base_ha'])*100)
        if row['label']=='B':assert np.array_equal(a,first)
        masks[row['label']]=nd.binary_erosion(a,structure=np.ones((3,3),bool),iterations=2)
    strong=masks['C'].copy()
    minimum=np.full(strong.shape,1.)
    for r in csv.DictReader((ROOT/'substrate/interior-c.csv').open()):
        if r['day'].startswith('2026'):
            y,x=int(r['y']),int(r['x'])
            minimum[y,x]=min(minimum[y,x],float(r['ndvi']))
    masks['C repeated']=strong&(minimum>.30)
    masks['C remainder']=strong&(minimum<=.30)
    assert int(masks['C repeated'].sum())==52
    return masks

def band(path):
    b=rewrite(path)
    precision=b[42]&127
    assert precision==14
    with Image.open(io.BytesIO(b)) as image:
        a=np.asarray(image)
        assert a.dtype==np.uint16 and a.shape==(1024,2048) and not np.any(a%2)
        # Pillow left aligns 15-bit JPEG2000 samples in uint16.
        win=(a[214:814,606:1326]>>1).astype(float)
        return (win-1000.)/10000.

def median(a,ok):
    return round(float(np.median(a[ok])),6) if ok.any() else ''

def calculate(cache=CACHE):
    m=masks()
    out=[]
    bounds=[]
    repeated=m["C repeated"]
    y,x=np.nonzero(repeated)
    for scene in csv.DictReader((HERE/'scenes.csv').open()):
        day=scene['day']
        paths=[cache/(day+'-'+k+'.j2k')for k in ['B04','B08']]
        red,nir=map(band,paths)
        valid=(red>0)&(nir>0)
        vi=(nir-red)/np.maximum(nir+red,1e-6)
        shifts=[np.median(vi[y+dy,x+dx]) for dy in range(-1,2) for dx in range(-1,2)]
        bounds.append(dict(day=day,lowest_median=round(float(min(shifts)),6),
                           highest_median=round(float(max(shifts)),6)))
        for label,mask in sorted(m.items()):
            ok=mask&valid
            row=dict(day=day,site=label,cells=int(mask.sum()),usable=int(ok.sum()),
                      median_red=median(red,ok),median_nir=median(nir,ok),
                      median_ndvi=median(vi,ok),over_20=int((ok&(vi>.2)).sum()),over_30=int((ok&(vi>.3)).sum()))
            out.append(row)
        print(day,' '.join(str(r['median_ndvi']) for r in out[-9:]),flush=True)
    assert len(out)==90
    with (HERE/'alignment.csv').open('w')as f:
        writer=csv.DictWriter(f,fieldnames=list(bounds[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(bounds)
    with (HERE/'toa.csv').open('w')as f:
        writer=csv.DictWriter(f,fieldnames=list(out[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(out)
if __name__=='__main__':calculate()
