"""Compare old surface, implied node lattice and laser measurements on two alignments."""
from pathlib import Path
import sys
from scipy.interpolate import RegularGridInterpolator
from scipy.spatial import cKDTree
import numpy as np
from pyproj import Transformer
from geometry import HERE,albers,geographic,write

BASE=HERE.parent if len(sys.argv)==1 else Path(sys.argv[1])
lattice=np.load(HERE/'lattice.npz')
bed,h,x,y,dx,dy=[lattice[k] for k in ('bed','h','x','y','dx','dy')]
surface=bed+h
anchors=np.genfromtxt(HERE/'edge.csv',names=True,delimiter=',')
axy=np.column_stack([anchors['x'],anchors['y']])
near=cKDTree(axy)
sn=cKDTree(lattice['soundings'][:,:2])
swir=np.load(BASE/'laser/site_b.npz')
water=np.logical_and.reduce([swir[k][1] for k in swir.files])
m,n=np.indices(water.shape)
transform=Transformer.from_crs(32607,3338,always_xy=True)
tx,ty=transform.transform(367505+10*n.ravel(),6677395-10*m.ravel())

def registration():
    raw=np.load(HERE/'surface.npz')
    interp=RegularGridInterpolator((raw['gy'][::-1],raw['gx']),raw['dem'][::-1],bounds_error=True)
    # Source grid interpolation as in the archive, including its use of the two outside bounds.
    def predicted(e,n):return interp((n,e))
    out=[]
    for tag,ex,no in [('native',0,0),('node',dx,dy),('west',-50,0),('east',50,0),
                       ('south',0,-50),('north',0,50),('far-west',-100,0),('far-east',100,0)]:
        diff=surface-predicted(x+ex,y+no)
        a=np.abs(diff[np.isfinite(diff)])
        print(tag, 'n, p10 median p90 max',len(a),np.percentile(a,[10,50,90,100]))
        out.append(dict(rule=tag,east_m=round(float(ex),4),north_m=round(float(no),4),n=len(a),
                        **{f'p{k}_abs_m':round(float(np.percentile(a,k)),6) for k in [10,50,90,100]}))
    write('alignment.csv',out)
    return predicted

def controls():
    uv=Transformer.from_crs(3338,32607,always_xy=True)
    ex,ny=uv.transform(*axy.T)
    j=np.floor((ex-367500)/10).astype(int)
    i=np.floor((6677400-ny)/10).astype(int)
    out=[]
    for k in np.flatnonzero((j>=0)&(j<720)&(i>=0)&(i<600)):
        a=anchors[k]
        wet=sum(bool(swir[d][1,i[k],j[k]]) for d in swir)
        out.append(dict(id=int(a['id']),ring=int(a['ring']),lon=a['lon'],lat=a['lat'],
            source_m=round(float(a['source_m']),3),water_dates=wet))
    write('shore.csv',out)
    ag=[r for r in out if r['water_dates']==5]
    print('all water anchors',len(ag),'of',len(out),'min/max',min(z['source_m'] for z in ag),max(z['source_m'] for z in ag))

def cells(offset):
    ex,no=(float(dx),float(dy)) if offset else (0.,0.)
    def pixel(e,n):
        i=np.floor((y[0,0]+50+no-n)/100).astype(int)
        j=np.floor((e-x[0,0]+50-ex)/100).astype(int)
        assert ((i>=0)&(i<bed.shape[0])&(j>=0)&(j<bed.shape[1])).all()
        return i,j
    i,j=pixel(tx,ty)
    count=np.zeros_like(bed)
    wet=np.zeros_like(bed)
    np.add.at(count,(i,j),1)
    np.add.at(wet,(i,j),water.ravel())
    out=[]
    for file in sorted((BASE/'crossing').glob('20??-??-??-gt??.npz')):
        lat,lon,z=np.load(file)['photons'].T
        r,c=pixel(*albers(lon,lat))
        for a,b in sorted(set(zip(r,c))):
            if count[a,b]<90 or wet[a,b]!=count[a,b] or not np.isfinite(bed[a,b]):continue
            heights=z[(r==a)&(c==b)]
            q1,med,q9=np.percentile(heights,[10,50,90])
            if len(heights)<100 or q9-q1>.5:continue
            node=(x[a,b]+dx,y[a,b]+dy)
            d,k=near.query(node)
            obs=anchors[k]
            lon0,lat0=geographic(x[a,b]+ex,y[a,b]+no)
            out.append(dict(grid='node' if offset else 'native',id=f'R{a}C{b}',lat=round(lat0,6),lon=round(lon0,6),
                   day=file.name[:10],beam=file.stem[-4:],returns=len(heights),water_cells=int(wet[a,b]),
                   laser_m=round(float(med),3),bed_m=round(float(bed[a,b]),3),h_m=round(float(h[a,b]),3),
                   implied_surface_m=round(float(surface[a,b]),3),gap_m=round(float(bed[a,b]-med),3),
                   edge_node=int(obs['id']),edge_height_m=round(float(obs['source_m']),3),edge_d_m=round(float(d),2),
                   sounding_d_m=round(float(sn.query(node)[0]),2)))
    g={r['id']:r for r in out}
    print('node?',offset,'passes',len(out),'cells',len(g),'over50',[(r['id'],r['gap_m']) for r in g.values() if r['gap_m']>50])
    return out

if __name__=='__main__':
    registration()
    controls()
    raw=cells(False)
    aligned=cells(True)
    assert len(raw)==41 and len({r['id'] for r in raw})==36
    write('cells.csv',raw+aligned)
