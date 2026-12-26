"""Vitus Lake | Pixel measurements only. Run from the repo root after fetch.py."""
from pathlib import Path
import csv, json
import rasterio as rio
import numpy as np
from scipy import ndimage as nd
from pyproj import Transformer

base = Path(__file__).resolve().parent
frames = base/'frames'
frames.mkdir(exist_ok=True)
scenes=json.loads((base/'scenes.json').read_text())
days={d['day'].replace('-',''):id for id,d in scenes.items()}
assert len(days)==len(scenes)
# This region was selected from prior scouting. No point seeds or shape outlines.
dates=['20260901','20260909','20250728','20250708']
to_geo=Transformer.from_crs(32607,4326,always_xy=True)
def scene(day):
    with np.load('tiles/'+days[day]+'.npz') as archive:
        return {k:archive[k] for k in archive}
def water(day,cut=450,erosion=0):
    d=scene(day)
    g,n,s,q=[d[k] for k in 'gnsq']
    # Stored integer values throughout. No conversion to physical reflectance.
    w=(s<cut)&(g>=400)&(n<g)&(q>1)&(q<=7)
    if erosion:w=nd.minimum_filter(w,2*erosion+1,mode='constant')
    return w
def components(w):
    # Non-water can escape diagonally. A closed component needs a water barrier.
    b,_=nd.label(~w,structure=np.ones((3,3)))
    size=np.bincount(b.ravel())
    edge=set(np.concatenate([b[0,:],b[-1,:],b[:,0],b[:,-1]]))|{0}
    return b,size,edge
def match(mask,other):
    b,n,e=other
    h=np.bincount(b[mask])
    h[list(e.intersection(range(len(h))))]=0
    k=int(h.argmax())
    if k==0:return 0.,0
    return float(h[k]/(n[k]+mask.sum()-h[k])),int(n[k])
def find(cut=450,erosion=0):
    first,*other=[components(water(day,cut,erosion)) for day in dates]
    b,n,e=first
    out=[]
    for k in np.argsort(-n):
        if k in e or n[k]<100:continue
        mask=b==k
        y,x=nd.center_of_mass(mask)
        lon,lat=to_geo.transform(367500+10*(x+.5),6677400-10*(y+.5))
        matches=[match(mask,t) for t in other]
        data=dict(x=round(x,2),y=round(y,2),lon=round(lon,6),lat=round(lat,6),
                  base_ha=round(n[k]*.01,2),min_iou=round(min(z[0] for z in matches),4),
                  **{f'iou_{dt}':round(z[0],4) for dt,z in zip(dates[1:],matches)})
        out.append((data,mask))
    return out
def write(name,rows):
    with (base/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
def render(day,d):
    # Constant display scale across Sentinel-2 dates, aligned RGB from B04,B03,B02.
    rgb=np.stack([d[k] for k in 'rgb'])
    plot=np.round(np.minimum(1,rgb/3700)**.68*255).astype('uint8')
    with rio.open(frames/(day+'.jpg'),'w',driver='JPEG',quality=94,width=720,height=600,count=3,dtype='uint8') as f:f.write(plot)
def compare():
    regions=find()
    out=[(z,m) for z,m in regions if z['min_iou']>=.5]
    out.sort(key=lambda t:t[0]['x'])
    for i,(data,mask) in enumerate(out):
        data['label']='Tsitus' if data['base_ha']>100 else chr(65+sum(t[0]['base_ha']<100 for t in out[:i]))
    write('all-candidates.csv',[{'label':'',**z} for z,m in regions])
    sensitivity=[]
    for cut in (250,350,450,550,650):
        for erosion in (0,1,2):
            candidates=find(cut,erosion)
            for limit in (.4,.5,.6,.7,.8):
                sensitivity.append(dict(swir_cut=cut,erosion_px=erosion,min_iou=limit,
                                        candidates=len(candidates),kept=sum(z['min_iou']>=limit for z,m in candidates)))
    write('sensitivity.csv',sensitivity)
    checks=[]
    for day,id in sorted(days.items()):
        land=id.startswith('LC')
        d=scene(day)
        if not land:render(day,d)
        variants={'default':water(day),'scl_only':d['q']==6} if not land else {
            'swir_only':(d['s']>0)&(d['s']<8200)&((d['q']&1)==0),
            'qa_strict':(d['s']>0)&(d['s']<8200)&(d['n']<d['g'])&((d['q']&63)==0)}
        for method,w in variants.items():
            compare=components(w)
            for z,m in out:
                ref=m[1::3,1::3] if land else m
                score,size=match(ref,compare)
                checks.append(dict(day=day,scene=id,method=method,label=z['label'],iou=round(score,4),
                                   matched_ha=round(size*(.09 if land else .01),2)))
    write('checks.csv',checks)
    panel=dict(sites=[z for z,m in out],count=len(regions),frames=[],sensitivity=sensitivity)
    for day,id in sorted(days.items()):
        if id.startswith('S'):
            panel['frames'].append(dict(day=day,id=id,scores=[z['iou'] for z in checks if z['day']==day and z['method']=='default']))
    (base/'evidence.json').write_text(json.dumps(panel,indent=2)+'\n')
    print(len(regions),'candidates,',len(out),'persistent')
if __name__=='__main__':compare()
