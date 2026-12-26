"""Evaluate glacial margin cross sections and the laser sites outside the model."""
import numpy as np
from registration import registration,anchors,axy,near,sn,bed,h,x,y,dx,dy,write,tx,ty,water,albers,BASE

old=registration()
def index(e,n):
    i=np.floor((y[0,0]+50+dy-n)/100).astype(int)
    j=np.floor((e-x[0,0]+50-dx)/100).astype(int)
    assert ((i>=0)&(i<bed.shape[0])&(j>=0)&(j<bed.shape[1])).all()
    return i,j

i,j=index(tx,ty)
count,wet=np.zeros_like(bed),np.zeros_like(bed)
np.add.at(count,(i,j),1)
np.add.at(wet,(i,j),water.ravel())
rows=[]
for num in [1033,1034,1035]:
    k=int(np.flatnonzero(anchors['id']==num)[0])
    east,north=axy[k+1]-axy[k-1]
    inward=np.array([north,-east])/np.hypot(east,north)
    assert inward[1]>0
    for metres in range(-2000,2001,100):
        u,v=axy[k]+metres*inward
        i,j=index(u,v)
        b=bed[i,j]
        rows.append(dict(edge=num,offset_m=metres,x=round(u,3),y=round(v,3),
             source_interpolated_m=round(float(old(u,v)),3),
             node=f'R{i}C{j}',node_bed_m=round(b,3) if np.isfinite(b) else '',
             node_thickness_m=round(float(h[i,j]),3) if np.isfinite(b) else '',
             n_s2=int(count[i,j]),n_all_wet=int(wet[i,j]),radar_distance_m=round(sn.query([u,v])[0],2)))
write('profiles.csv',rows)

checks=[]
for file in sorted((BASE/'crossing').glob('20??-??-??-gt??.npz')):
    lat,lon,z=np.load(file)['photons'].T
    e,n=albers(lon,lat)
    r,c=index(e,n)
    for a,b in sorted(set(zip(r,c))):
        if count[a,b]<90 or wet[a,b]!=count[a,b] or np.isfinite(bed[a,b]):continue
        sel=(r==a)&(c==b)
        data=z[sel]
        q1,med,q9=np.percentile(data,[10,50,90])
        if len(data)<100 or q9-q1>.5:continue
        prev=np.median(old(e[sel],n[sel]))
        d=near.query((x[a,b]+dx,y[a,b]+dy))[0]
        checks.append(dict(node=f'R{a}C{b}',day=file.name[:10],beam=file.stem[-4:],returns=len(data),
                   laser_m=round(med,3),source_m=round(prev,3),delta_m=round(prev-med,3),nearest_edge_m=round(d,2)))
write('outside.csv',checks)
for cut in [0,500,1000,1500,2000]:
    sample=[r['delta_m'] for r in checks if r['nearest_edge_m']>=cut]
    if sample:print(cut,len(sample),np.percentile(sample,[0,10,50,90,100]))
