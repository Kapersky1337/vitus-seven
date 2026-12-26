"""Read selected public data.zip members. Validate all compressed streams against central ZIP directory."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys, time, zlib, struct, requests
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'radar'))
from partial import archive
paths=['vector/gp/mask.csv','raster/ice_thickness.tif',
       'vector/01_rgi60_Alaska/01_rgi60_Alaska_bering_dissolve.gpkg',
       'vector/01_rgi60_Alaska/01_rgi60_Alaska_bering.gpkg',
       'vector/IRUAFHF2_IRARES2_50m_mean.gpkg','raster/COP30/COP30_h3338_v4326_sic.tif']

def acquire(z,path):
    f=z.getinfo(path)
    dst=Path(f.filename).name
    if Path(dst).exists() and (zlib.crc32(Path(dst).read_bytes())==f.CRC):
        return
    print('loading',path,flush=True)
    z.fp.seek(f.header_offset)
    hdr=z.fp.read(30)
    pos=f.header_offset+30+sum(struct.unpack('<HH',hdr[26:]))
    span=1048576
    def read(start):
        a,b=pos+start,pos+min(start+span,f.compress_size)
        for t in range(4):
            try:
                with requests.get(z.fp.url,headers={'Range':f'bytes={a}-{b-1}'},timeout=45,stream=True) as r:
                    if r.status_code!=206 or r.headers.get('Content-Range')!=f'bytes {a}-{b-1}/{z.fp.size}':raise IOError(r.status_code)
                    block=r.content
                    if len(block)==b-a:return block
            except (requests.exceptions.RequestException,IOError):
                if t==3:raise
            time.sleep(1+t)
        raise IOError(path)
    with ThreadPoolExecutor(4) as pool:
        raw=b''.join(pool.map(read,range(0,f.compress_size,span)))
    data=zlib.decompress(raw,-15)
    assert len(data)==f.file_size and zlib.crc32(data)==f.CRC
    Path(dst).write_bytes(data)
    print('ok',dst,flush=True)
if __name__=='__main__':
    with archive() as z:
        for path in paths:acquire(z,path)
