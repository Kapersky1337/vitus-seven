"""Read two native tiles per public Sentinel-2 L1C band via JPEG2000 tile-part lengths."""
from pathlib import Path
import csv
HERE=Path(__file__).resolve().parent
CACHE=Path('toa-tiles')

from concurrent.futures import ThreadPoolExecutor
import requests,struct,time
def partial(s,url,a,n):
 b=a+n-1
 r=s.get(url,headers={'Range':f'bytes={a}-{b}'},stream=True,timeout=24)
 assert r.status_code==206 and r.headers['Content-Range'].startswith(f'bytes {a}-{b}/'),(r.status_code,r.headers.get('Content-Range'))
 body=r.content
 assert len(body)==n
 return body
def read(job):
 day,band=job
 p=CACHE/(day+'-'+band)
 if p.with_suffix('.j2k').exists():return
 y,m,d=int(day[:4]),int(day[4:6]),int(day[6:])
 url=f'https://sentinel-s2-l1c.s3.eu-central-1.amazonaws.com/tiles/7/V/CG/{y}/{m}/{d}/0/{band}.jp2'
 with requests.Session() as s:
  start=time.time()
  header=partial(s,url,0,4096)
  soc=header.index(b'\xff\x4f\xff\x51');ptr=header.index(b'\xff\x90',soc)
  main=header[soc:ptr]
  assert struct.unpack_from('>IIIIII',main,8)==(10980,10980,0,0,1024,1024)
  body=[]
  for i in range(30):
   tag=header[ptr:ptr+12] if i==0 else partial(s,url,ptr,12)
   mark,length,idx,size,part,ntiles=struct.unpack('>HHHIBB',tag)
   assert (mark,length,idx,part,ntiles)==(65424,10,i,0,1)
   if i>=28:
    body.append(b''.join(partial(s,url,ptr+j,min(280000,size-j)) for j in range(0,size,280000)))
   ptr+=size
  data=main+b''.join(body)+b'\xff\xd9'
  p.with_suffix('.j2k').write_bytes(data)
  print(day,band,len(data),round(time.time()-start,1),flush=True)

def run():
 CACHE.mkdir(exist_ok=True)
 jobs=[]
 for row in csv.DictReader((HERE/'scenes.csv').open()):
  for key,band in [('red','B04'),('nir','B08')]:
   day=row['day']
   y,m,d=int(day[:4]),int(day[4:6]),int(day[6:])
   assert row[key]==f's3://sentinel-s2-l1c/tiles/7/V/CG/{y}/{m}/{d}/0/{band}.jp2'
   jobs.append((day,band))
 with ThreadPoolExecutor(4) as pool:
  list(pool.map(read,jobs))
if __name__=='__main__':run()
