"""Draw the August 2026 GT2R segment estimates and the 100 m cells containing their centers."""
from pathlib import Path
import csv, math
from html import escape
root=Path(__file__).resolve().parent
rows=list(csv.DictReader((root/'segments.csv').open()))[5:17]
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 560" width="1160" height="560" role="img" aria-labelledby="title"><title id="title">The modeled bed rises above the 2026 lake surface south of B</title><rect width="1160" height="560" fill="#fcfbf4"/>']
def text(x,y,s,size=20,color='#113639',weight='400',align='start'):
    svg.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{align}">{escape(str(s))}</text>')
def line(x,y,a,b,c,w=1):
    svg.append(f'<path d="M{x} {y} L{a} {b}" stroke="{c}" stroke-width="{w}"/>')
def X(d):return round(93+(d+500)*.825,1)
def Y(v):return round(347-v*2.35,1)
text(36,39,'13 AUG 2026     /     VITUS LAKE     /     TRACK 929 • GT2R',18,weight='700')
text(1124,39,'ZEEL PATEL',18,align='end')
teal='#006f75'
rust='#ac390d'
text(36,77,'Height in metres above WGS84 ellipsoid',21)
text(590,77,'■  Bed model ± 2σ',22,rust,'700')
text(865,77,'●  Laser surface',22,teal,'700')
x=X(300)
svg.append(f'<rect x="{x-36}" y="92" width="72" height="364" fill="#e4eac6"/>')
for v in [-40,-20,0,20,40,60,80,100]:
    line(78,Y(v),1110,Y(v),'#d1d9cd')
    text(61,Y(v)+6,v,18,align='end')
path=[]
for row in rows:
    d=float(row['along_m'])
    p=X(d)
    h=Y(float(row['terrain_m']))
    bed=float(row['bed_m'])
    sigma=float(row['two_sigma_m'])
    path.append(f'{p},{h}')
    if math.isfinite(bed):
        line(p,Y(bed-sigma),p,Y(bed+sigma),rust,3)
        svg.append(f'<rect x="{p-6}" y="{Y(bed)-6}" width="12" height="12" fill="{rust}"/>')
    if round(d/100)%2==0 or d<-450:
        text(p,481,round(d/100)*100,18,align='middle')
svg.append(f'<polyline points="{" ".join(path)}" stroke="{teal}" stroke-width="3.5" fill="none"/>')
for pt in path:
    a,b=pt.split(',')
    svg.append(f'<circle cx="{a}" cy="{b}" r="6" fill="{teal}"/>')
text(x-19,Y(83)+7,'83.03',22,rust,'700','end')
text(x,Y(13)+36,'13.37',22,teal,'700','middle')
text(X(50),Y(15)-23,'Site B',20,teal,'700','middle')
text(594,515,'Distance along the laser track (m)    ·    South →',20,align='middle')
text(580,546,'ICESat-2 ATL08 • Bed grid adapted from Tober et al. (2026), CC BY 4.0 • 10.25422/azu.data.22223923',16,align='middle')
(root/'profile.svg').write_text(''.join(svg)+'</svg>\n')
