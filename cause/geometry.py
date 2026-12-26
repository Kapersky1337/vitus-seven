"""Reconstruct candidate edge samples from archive gp_interp.ipynb geometry steps.
See README for distinctions between archived code and production settings.
"""
from pathlib import Path
import csv
import sqlite3
import numpy as np
from pyproj import Transformer
import rasterio
import shapely as s

HERE=Path(__file__).resolve().parent
albers=Transformer.from_crs(4326,3338,always_xy=True).transform
geographic=Transformer.from_crs(3338,4326,always_xy=True).transform

def write(name,rows):
    with (HERE/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def source(path):
    with sqlite3.connect('file:'+path+'?mode=ro',uri=True) as c:
        [(name,srid)]=c.execute('SELECT table_name,srs_id FROM gpkg_geometry_columns').fetchall()
        [(data,)]=c.execute(f'SELECT geom FROM "{name}"').fetchall()
    assert data[:4]==b'GP\x00\x03' and srid in (3338,4326)
    g=s.from_wkb(data[40:])
    return s.transform(g,albers,interleaved=False) if srid==4326 else g

def edge(line):
    x=np.array(line.coords)
    lengths=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(x,axis=0),axis=1))]
    n=int(lengths[-1]//500)
    at=np.linspace(0,lengths[-1],n)
    pts=np.column_stack([np.interp(at,lengths,axis) for axis in x.T])
    if n<3:return pts,np.arange(n)
    # Strict crossing test from the notebook, pruned by bounding box.
    pairs=s.STRtree(s.linestrings(np.stack((pts[:-1],pts[1:]),axis=1)))
    a,b=pairs.query(s.linestrings(np.stack((pts[:-1],pts[1:]),axis=1)))
    def ccw(p,q,r):return (r[1]-p[1])*(q[0]-p[0])>(q[1]-p[1])*(r[0]-p[0])
    keep=np.ones(n,dtype=bool)
    for i,j in zip(a,b):
        if j<=i+1:continue
        u,v,w,z=pts[i],pts[i+1],pts[j],pts[j+1]
        if ccw(u,w,z)!=ccw(v,w,z) and ccw(u,v,w)!=ccw(u,v,z):keep[i+1]=False
    return pts[keep],np.flatnonzero(keep)

def anchors():
    with sqlite3.connect('file:01_rgi60_Alaska_bering.gpkg?mode=ro',uri=True) as c:
        [(gid,name,day)]=c.execute('SELECT RGIId,Name,BgnDate FROM "01_rgi_60_Alaska_bering" WHERE RGIId=?',('RGI60-01.13635',)).fetchall()
    assert str(day)=='20100910'
    g=source('01_rgi60_Alaska_bering_dissolve.gpkg').simplify(50)
    pts,idx=edge(g.exterior)
    leave=np.ones(len(pts),bool)
    leave[228:245]=False
    leave[-177:-145]=False
    pts,idx=pts[leave],idx[leave]
    rings=[(pts,idx,0)]
    for num,line in enumerate(g.interiors,1):
        a,b=edge(line)
        if len(a):rings.append((a,b,num))
    margin=np.vstack([p for p,_,_ in rings])
    ids=np.concatenate([ii for _,ii,_ in rings])
    types=np.concatenate([np.full(len(p),k) for p,_,k in rings])
    area=s.Polygon(np.loadtxt('mask.csv',skiprows=1,delimiter=','))
    mask=s.contains_xy(area,*margin.T)
    return margin[mask],ids[mask],types[mask],pts

def prepare():
    margin,ids,kind,pts=anchors()
    minx,miny=pts.min(axis=0)
    maxx,maxy=pts.max(axis=0)
    with rasterio.open('ice_thickness.tif') as src:
        assert src.crs.to_epsg()==3338 and src.res==(100.,100.)
        assert abs(src.bounds.left-minx)<1.e-5 and abs(src.bounds.top-maxy)<1.e-5
        assert (len(np.arange(minx,maxx,100.)),len(np.arange(miny,maxy,100.)))==(src.width,src.height)
        # Potential registration offset of node lattice relative to GeoTIFF pixels.
        dx=minx-src.xy(0,0)[0]
        dy=miny-src.xy(src.height-1,0)[1]
        print('node shift, metres',dx,dy)
        print('minmax',minx,miny,maxx,maxy)
        print('outline count',len(pts),'filtered anchors',len(margin))
    return margin,ids,kind,dx,dy

if __name__=='__main__':prepare()
