"""Optional independent decoder path preserving original JPEG2000 frame coordinates."""
from compare import band,CACHE
from patch import subset
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import numpy as np

def check(file):
    arr=band(file)
    with TemporaryDirectory() as folder:
        target=Path(folder)/'tile.pgm'
        source=Path(folder)/'subset.j2k'
        source.write_bytes(subset(file))
        for i in (28,29):
            subprocess.run(['opj_decompress','-i',str(source),'-o',str(target),'-t',str(i)],
                           check=True,stdout=subprocess.DEVNULL)
            with target.open('rb')as stream:
                assert stream.readline().strip()==b'P5'
                dims=stream.readline()
                while dims.startswith(b'#'):dims=stream.readline()
                assert dims.strip()==b'1024 1024' and stream.readline().strip()==b'32767'
                raw=np.frombuffer(stream.read(),dtype='>u2').reshape(1024,1024)
            direct=(raw[214:814].astype(float)-1000)/10000
            if i==28:assert np.array_equal(direct[:,606:],arr[:,:418])
            else:assert np.array_equal(direct[:,:302],arr[:,418:])
    print('Matched both tiles',file.name,flush=True)
if __name__=='__main__':
    files=sorted(CACHE.glob('*.j2k'))
    assert len(files)==20
    for file in files:check(file)
