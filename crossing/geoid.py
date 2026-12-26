import requests,tifffile,io,numpy as np,zlib
url='https://cdn.proj.org/us_nga_egm08_25.tif'
def part(x,n):
    r=requests.get(url,headers={'Range':f'bytes={x}-{x+n-1}'},timeout=20,stream=True)
    assert r.status_code==206 and len(r.content)==n
    return r.content
p=tifffile.TiffFile(io.BytesIO(part(0,65536))).pages[0]
assert (p.shape,p.predictor,p.compression,p.tilewidth,p.tilelength)==((4321,8640),3,8,256,256)
cache={}
for lat,lon in [(60.194820,-143.355676),(60.188396,-143.348376),(60.128096,-143.453083),(60.1081688,-143.6905371)]:
    x=(lon+180)*24;y=(90-lat)*24
    idx=int(y//256)*34+int(x//256)
    if idx not in cache:
        raw=part(p.dataoffsets[idx],p.databytecounts[idx])
        b=np.frombuffer(zlib.decompress(raw),np.uint8).reshape(256,-1)
        b=np.cumsum(b,axis=1,dtype=np.uint8).reshape(256,4,256)
        a=np.ascontiguousarray(b.transpose(0,2,1)).view('>f4').reshape(256,256)
        cache[idx]=a
    box=cache[idx][int(y)%256:int(y)%256+2,int(x)%256:int(x)%256+2]
    assert box.shape==(2,2)
    h=np.array([1-y%1,y%1])@box@np.array([1-x%1,x%1])
    print(lat,lon,round(h,5),box)
