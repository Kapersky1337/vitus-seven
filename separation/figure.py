"""Plot the June and July 2025 native-grid classifications and example paths."""
from trace import *

o=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1296 610" width="1296" height="610" role="img" aria-labelledby="title desc">',
   '<title id="title">How many classified water cells separate site B from the north?</title>',
   '<desc id="desc">At a fixed 20 m resolution the fewest water cells along a route to the north edge were zero on 18 June, one on 1 July and three on 28 July 2025. The cells in one minimum path are pink.</desc>',
   '<rect width="1296" height="610" fill="#f5f5ee"/>']
def label(x,y,t,sz=20,col='#102d32',strong=False):
    o.append(f'<text x="{x}" y="{y}" font-size="{sz}" fill="{col}" font-family="Arial,sans-serif" font-weight="{700 if strong else 400}">{t}</text>')
def rect(x,y,w,h,col):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}"/>')
def circle(x,y):
    o.append(f'<circle cx="{x}" cy="{y}" r="8" stroke="white" stroke-width="3" fill="#132c33"/>')
colors=('#114e55','#efbd78','#ccdae0','#9b0d51')
with np.load(ROOT/'wet.npz') as a:
    for panel,(date,name) in enumerate([('20250618','18 June'),('20250701','1 July'),('20250728','28 July')]):
        c=a['S2B_7VCG_'+date+'_0_L2A']
        q=c%16
        water=(q==6)&(c//16<=2)
        path=witness(water)
        n=len(path)
        assert n==[0,1,3][panel] and n==breach(water)
        x=24+panel*424
        label(x,40,name+' 2025',27,strong=True)
        label(x,76,f'Minimum crossing · {n} water cell'+('s' if n!=1 else ''),21)
        region=np.where(water,0,np.where(q==11,2,1))
        for r,k in path:region[r,k]=3
        y0,x0=73,75
        for j,row in enumerate(region[y0:y0+40,x0:x0+40]):
            edges=np.flatnonzero(np.r_[True,row[1:]!=row[:-1],True])
            for low,high in zip(edges,edges[1:]):
                rect(x+low*10,96+j*10,(high-low)*10,10,colors[row[low]])
        circle(x+(SEED[1]-x0)*10+5,96+(SEED[0]-y0)*10+5)
        rect(x+20,466,50,4,'white')
        label(x+18,457,'100 m',16,'white',True)
        for r,k in path:
            assert y0<=r<y0+40 and x0<=k<x0+40
            o.append(f'<rect x="{x+(k-x0)*10-1}" y="{96+(r-y0)*10-1}" width="12" height="12" fill="none" stroke="white" stroke-width="1.5"/>')
for x,message,color in zip([24,205,420,580],['Water','Other or uncertain','Snow or ice','Water cells on one minimum path'],colors):
    rect(x,524,22,22,color)
    label(x+31,542,message,19)
circle(952,535)
label(970,542,'Fixed starting cell at B',19)
label(24,586,'800 m squares, north up. Sentinel-2B classifications at 20 m. Contains modified Copernicus Sentinel data (2025).',18)
o.append('</svg>')
(ROOT/'neck.svg').write_text('\n'.join(o)+'\n')
