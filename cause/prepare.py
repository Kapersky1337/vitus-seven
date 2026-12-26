"""Prepare compact data for the Vitus Lake boundary test from the Tober et al. release."""
from pathlib import Path
from geometry import HERE, albers, geographic, prepare, write
import sqlite3, sys
import shapely as s
import numpy as np
import rasterio
from rasterio.windows import Window

BASE=HERE.parent if len(sys.argv)==1 else Path(sys.argv[1])
margin,ids,kind,dx,dy=prepare()
with rasterio.open(BASE/'radar/bed-window.tif') as src:
    grid=src.transform
    bed,spread=src.read().astype(float)
    left,bottom,right,top=src.bounds
    r,c=np.indices(src.shape)
    x,y=grid*(c+.5,r+.5)

# Include only anchors and measured points less than 8 km from the area of interest.
def local(a):
    ex=np.maximum(np.maximum(a[:,0]-right,left-a[:,0]),0)
    ny=np.maximum(np.maximum(a[:,1]-top,bottom-a[:,1]),0)
    return ex**2+ny**2<8000**2

with rasterio.open('ice_thickness.tif') as src:
    win=Window(*src.index(*grid*(.5,.5))[::-1],bed.shape[1],bed.shape[0])
    assert src.window_transform(win).almost_equals(grid)
    h=src.read(1,window=win)
    assert np.array_equal(np.isfinite(h),np.isfinite(bed))

with sqlite3.connect('file:IRUAFHF2_IRARES2_50m_mean.gpkg?mode=ro',uri=True) as conn:
    [(epsg,)]=conn.execute('SELECT srs_id FROM gpkg_geometry_columns').fetchall()
    assert epsg==4326
    rows=conn.execute('SELECT fid,geom,bed_height_m,surface_height_m,fname FROM IRUAFHF2_IRARES2_50m_mean ORDER BY fid').fetchall()
    assert all(r[1][:4]==b'GP\0\1' for r in rows)
lonlat=s.get_coordinates(s.from_wkb([r[1][8:] for r in rows]))
position=np.column_stack(albers(*lonlat.T))
use=np.flatnonzero(local(position))
soundings=np.column_stack((position[use],np.array([[rows[i][2],rows[i][3],rows[i][0]] for i in use])))
assert np.isfinite(soundings).all()
flights=np.array([rows[i][4] for i in use])
assert all(f.startswith(('IRARES2_', 'IRUAFHF2_')) for f in flights)
np.savez_compressed(HERE/'lattice.npz', x=x,y=y,dx=dx,dy=dy,h=h,bed=bed,spread=spread,
                    soundings=soundings,flights=flights)
print('grid',grid,'n picks',len(soundings), flush=True)
use=local(margin)
pts,ids,kind=margin[use],ids[use],kind[use]
print('n edge samples',len(pts))
anchors=[]
for p,i,t in zip(pts,ids,kind):
    lon,lat=geographic(*p)
    anchors.append(dict(id=int(i),ring=int(t),x=round(float(p[0]),6),y=round(float(p[1]),6),
                        lon=round(lon,7),lat=round(lat,7)))
write('edge.csv',anchors)
with rasterio.open('COP30_h3338_v4326_sic.tif') as src:
    assert src.crs.to_epsg()==3338
    # The archived notebook uses centre grid indices but linearly spaces them to both outside corners.
    gx=np.linspace(src.bounds.left,src.bounds.right,src.width)
    gy=np.linspace(src.bounds.top,src.bounds.bottom,src.height)
    a,b=src.index(left-550,top+550)
    c,d=src.index(right+550,bottom-550)
    dem=src.read(1,window=Window(b,a,d-b,c-a))
    gx,gy=gx[b:d],gy[a:c]
    print('source',src.res,src.bounds,src.shape,src.nodata)
    print('DEM crop statistics',dem.shape,np.nanmin(dem),np.nanmax(dem),np.sum(~np.isfinite(dem)))
    assert np.isfinite(dem).all()
    edgeZ=np.array([z[0] for z in src.sample(pts)])
    assert np.isfinite(edgeZ).all() and edgeZ.min()>-100
    for z,v in zip(edgeZ,anchors):v['source_m']=float(z)
    write('edge.csv',anchors)
    np.savez_compressed(HERE/'surface.npz', gx=gx, gy=gy, dem=dem, dx=src.res[0], dy=src.res[1])
