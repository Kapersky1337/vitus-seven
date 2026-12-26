"""Open selected public Figshare ZIP members without downloading the full archive."""
import requests
from io import RawIOBase
from zipfile import ZipFile
import sys
class Remote(RawIOBase):
    def __init__(self,url,size):
        self.session=requests.Session()
        self.url=url
        self.size=size
        self.i=self.total=0
        self.blocks=[]
    def seekable(self): return True
    def readable(self):return True
    def tell(self):return self.i
    def seek(self,n,whence=0):
        self.i=[0,self.i,self.size][whence]+n
        return self.i
    def read(self,n=-1):
        i=self.i
        j=min(self.size,i+n) if n>=0 else self.size
        if i>=j:return b''
        for a,b,buf in self.blocks:
            if i>=a and j<=b:
                self.i=j
                return buf[i-a:j-a]
        a=max(0,min(self.size-65536,i))
        b=min(self.size,max(i+32768,j))
        if self.total+b-a>92_000_000:raise ValueError('Size guard')
        with self.session.get(self.url,headers={'Range':f'bytes={a}-{b-1}'},stream=True,timeout=45) as r:
            print('range',a,b-a,r.status_code,r.headers.get('Content-Range'),file=sys.stderr,flush=True)
            if r.status_code!=206 or r.headers.get('Content-Range')!=f'bytes {a}-{b-1}/{self.size}':
                raise IOError('download does not support ranges')
            data=r.content
        assert len(data)==b-a
        self.total+=len(data)
        self.blocks.append((a,b,data))
        self.i=j
        return data[i-a:j-a]

def archive():return ZipFile(Remote('https://ndownloader.figshare.com/files/64458186',17783748142))
if __name__=='__main__':
    z=archive()
    for f in z.infolist():print(f.compress_size,f.file_size,f.filename)
