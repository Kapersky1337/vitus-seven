"""Recreate the southern Greenland measurement archive from open sources."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import csv, io, tempfile, hashlib
import numpy as np
import requests
import tifffile
import rasterio
from rasterio.windows import Window
from pyproj import Transformer
from optical import here, part, cache

survey='https://zenodo.org/api/records/15432859/files/bathymetry_comma_delimited.csv/content'
root='https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/data/15s/'
tile='ETOPO_2022_v1_15s_N75W060_'

def get_survey():
    cache.mkdir(exist_ok=True)
    path=cache/'bathy.csv'
    if not path.is_file():
        r=requests.get(survey,timeout=120)
        r.raise_for_status()
        path.write_bytes(r.content)
    assert hashlib.md5(path.read_bytes()).hexdigest()=='c864ffffaf685771c75173bf4468e6b3'
    with path.open() as stream:
        rows=list(csv.DictReader(stream))
    assert len(rows)==34899
    result={k:np.array([float(r[k]) for r in rows]) for k in ('x','y','lat','lon','depth')}
    result['year']=np.array([int(r['year']) for r in rows],np.uint16)
    assert all((int(r['year'])==2024 and r['method']=='automated') or (int(r['year']) in (2022,2023) and r['method']=='manual') for r in rows)
    lon,lat=Transformer.from_crs(3413,4326,always_xy=True).transform(result['x'],result['y'])
    assert max(abs(lon-result['lon']).max(),abs(lat-result['lat']).max())<.000051
    return result

def get_bed(layer='bed'):
    prefix=root+'15s_'+layer+'_elev_gtif/'+tile+layer+'.tif'
    sid=root+'15s_'+layer+'_sid_gtif/'+tile+layer+'_sid.tif'
    # Keep 3 native TIFF tiles. No survey or comparison window touches the omitted NW tile.
    keys=[(12,13),(13,12),(13,13)]
    header=part(prefix,0,8192)
    with tifffile.TiffFile(io.BytesIO(header)) as f:
        page=f.pages[0]
        assert page.tilewidth==page.tilelength==256 and page.shape==(3600,3600)
        def job(ij):
            i,j=ij
            k=i*15+j
            start,n=page.dataoffsets[k],page.databytecounts[k]
            return start,part(prefix,start,n)
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'clip.tif'
            with out.open('wb') as b,ThreadPoolExecutor(3) as pool:
                b.write(header)
                for offset,buf in pool.map(job,keys):
                    b.seek(offset);b.write(buf)
            ids=Path(d)/'source.tif'
            reply=requests.get(sid,timeout=45);reply.raise_for_status()
            ids.write_bytes(reply.content)
            return crop(out,ids)

def crop(out,ids):
    a=np.full((144,260),np.nan,np.float32)
    b=np.zeros_like(a,np.uint8)
    with rasterio.open(out) as bed,rasterio.open(ids) as source:
        assert bed.transform==source.transform
        assert bed.res==(1/240,1/240) and bed.bounds.left==-60 and bed.bounds.top==75
        for i,j in [(12,13),(13,12),(13,13)]:
            lo=max(3276,i*256);hi=min(3420,(i+1)*256)
            le=max(3180,j*256);ri=min(3440,(j+1)*256)
            win=Window(le,lo,ri-le,hi-lo)
            sl=np.s_[lo-3276:hi-3276,le-3180:ri-3180]
            a[sl]=bed.read(1,window=win)
            b[sl]=source.read(1,window=win)
    return dict(bed=a,sid=b)

if __name__=='__main__':
    np.savez_compressed(here/'survey.npz',**get_survey(),**get_bed())
    np.savez_compressed(here/'surface.npz',**get_bed('surface'))
