"""Geoid sanity check. The NASA and modeled heights already use ellipsoidal metres."""
from scipy.interpolate import RegularGridInterpolator
import rasterio
import numpy as np
from rasterio.windows import Window
import csv,sys
from geometry import HERE,write

data=HERE/'geoid.csv'
if '--online' in sys.argv:
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='50',
                      CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',CPL_VSIL_CURL_USE_HEAD='NO'):
        with rasterio.open('/vsicurl/https://cdn.proj.org/us_nga_egm08_25.tif') as d:
            assert d.crs.to_epsg()==4979
            i,j=d.index(-143.355117,60.192147)
            a=d.read(1,window=Window(j-3,i-3,7,7))
            samples=[]
            for p,q in np.ndindex(a.shape):
                lon,lat=d.xy(i+p-3,j+q-3)
                samples.append(dict(lon=lon,lat=lat,separation_m=float(a[p,q])))
            write('geoid.csv',samples)

g=np.genfromtxt(data,names=True,delimiter=',')
y,x=g['lat'].reshape(7,7)[:,0],g['lon'].reshape(7,7)[0]
interp=RegularGridInterpolator((y,x),g['separation_m'].reshape(7,7))
out=[]
for r in csv.DictReader((HERE/'cells.csv').open()):
    v=float(interp((float(r['lat']),float(r['lon']))))
    out.append(dict(grid=r['grid'],id=r['id'],day=r['day'],beam=r['beam'],egm2008_m=round(v,3)))
write('datum.csv',out)
print('EGM2008 separation in metres',min(r['egm2008_m'] for r in out), max(r['egm2008_m'] for r in out))
