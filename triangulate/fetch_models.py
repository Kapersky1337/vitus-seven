"""Retrieve and verify selected members of Tober et al.'s public data archive."""
from pathlib import Path
import sys,struct,zlib,requests,time
from concurrent.futures import ThreadPoolExecutor
import tempfile
import os
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'radar'))
from partial import archive
def extract(z,member,out):
    f=z.getinfo(member)
    z.fp.seek(f.header_offset)
    h=z.fp.read(30)
    offset=f.header_offset+30+sum(struct.unpack('<HH',h[26:]))
    url=z.fp.url
    assert f.compress_type==8 and f.file_size<140000000
    size=1048576
    def get(start):
        a=offset+start
        b=min(offset+f.compress_size,a+size)
        temp=out.with_suffix(f'.part-{start}')
        if temp.is_file() and temp.stat().st_size==b-a:
            return temp
        for attempt in range(5):
            try:
                with requests.get(url,headers={'Range':f'bytes={a}-{b-1}'},stream=True,timeout=35) as r:
                    if r.status_code!=206 or r.headers.get('Content-Range')!=f'bytes {a}-{b-1}/{z.fp.size}':
                        raise IOError(f'Invalid range response: {r.status_code}')
                    data=r.content
                if len(data)!=b-a: raise IOError('Short range')
                temp.write_bytes(data)
                return temp
            except (requests.RequestException,IOError):
                if attempt==4:raise
                time.sleep(2**attempt)
    with ThreadPoolExecutor(4) as pool:
        blocks=list(pool.map(get,range(0,f.compress_size,size)))
    dec=zlib.decompressobj(-15)
    crc=0
    with tempfile.NamedTemporaryFile(dir=out.parent,delete=False) as target:
        for b in blocks:
            data=dec.decompress(b.read_bytes())
            crc=zlib.crc32(data,crc)
            target.write(data)
        assert dec.eof and target.tell()==f.file_size and crc==f.CRC
    os.replace(target.name,out)
    for b in blocks:b.unlink()
if __name__=='__main__':
    z=archive()
    for marker,name in [('FARINOTTI2019_THICKNESS','farinotti'),('MILLAN2022_THICKNESS','millan'),('ice_thickness.tif','tober')]:
        selection=[p for p in z.namelist() if marker in p]
        assert len(selection)==1
        path=Path(name+'.tif')
        if not path.exists():extract(z,selection[0],path)
        print(name,path.stat().st_size,flush=True)
