"""Inspect all six local cells matched in 2022 and 2024 on a single depth scale."""
import csv
from pathlib import Path
from html import escape

here=Path(__file__).resolve().parent
with (here/'contrast.csv').open() as f:
    rows=[{k:float(v) for k,v in r.items()} for r in csv.DictReader(f) if float(r['distance_m'])<=2500]
assert len(rows)==6
grid='grid_depth_m'
y22='depth_2022_m'
y24='depth_2024_m'
s=['''<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="800" viewBox="0 0 1120 800" role="img" aria-labelledby="title desc">
<title id="title">A 302 metre difference on the grid and 21 metres by ship</title>
<desc id="desc">Six cells in southern Greenland were sampled in two summers. Over 2.36 kilometres the grid deepens by 302 metres, but ship medians deepen by only 21 in 2022 and 21.5 in 2024.</desc>''']
ink='#11383b'
gridink='#ad4419'
teal='#006970'
sub='#3b5755'
bg='#f8f7f0'
def line(a,b,c,d,color='#c5d0c8',weight=1):
    s.append(f'<path d="M{a} {b}L{c} {d}" stroke="{color}" stroke-width="{weight}"/>')
def t(x,y,label,size=20,color=ink,bold=400,align='start',family='Arial,sans-serif'):
    s.append(f'<text x="{x}" y="{y}" fill="{color}" font-family="{family}" font-size="{size}" font-weight="{bold}" text-anchor="{align}">{escape(str(label))}</text>')
s.append(f'<rect width="1120" height="800" fill="{bg}"/>')
t(42,43,'SOUTH GREENLAND    /    61.25625° N, 45.86458° W',18,ink,700)
t(1078,43,'ZEEL PATEL',18,ink,700,'end')
t(42,110,'How quickly does the fjord deepen?',51,family='Georgia,serif')
t(42,154,'Across 2.36 km the grid deepens by 302 m. The ship measured 21 m in 2022 and 21.5 m in 2024.',22)
X=lambda v:104+v/2500*653
Y=lambda v:234+v*.834
t(42,203,'Depth in metres',18,sub)
for v in range(0,401,100):
    line(X(0),Y(v),X(2500),Y(v))
    t(92,Y(v)+6,v,17,sub,400,'end')
for v in range(0,2501,500):
    t(X(v),638,f'{v/1000:.1f}',17,sub,400,'middle')
line(X(0),610,X(2500),610)
t(427,668,'Straight-line distance from first cell centre (km)',18,sub,400,'middle')
for key,color in [(grid,gridink),(y22,teal),(y24,teal)]:
    pts=[(X(r['distance_m']),Y(r[key])) for r in rows]
    for (a,b),(c,d) in zip(pts,pts[1:]):
        line(a,b,c,d,color,2.5)
    for a,b in pts:
        if key==y24:
            s.append(f'<circle cx="{a}" cy="{b}" r="2.7" fill="{bg}"/>')
        else:
            s.append(f'<circle cx="{a}" cy="{b}" r="5.8" fill="{color}"/>')
t(136,296,'ETOPO 2022 bed grid',20,gridink,700)
t(121,542,'Ship medians, both years',20,teal,700)
t(798,204,'Depth by cell, in metres',18,sub)
for x,val,color in [(858,'Grid',gridink),(966,'2022',teal),(1073,'2024',teal)]:
    t(x,260,val,21,color,700,'end')
for h,r in enumerate(rows):
    y=305+44*h
    line(790,y-29,1078,y-29)
    for x,key,color in [(858,grid,gridink),(966,y22,teal),(1073,y24,teal)]:
        t(x,y,f'{r[key]:.1f}',21,color,400,'end')
line(790,540,1078,540,ink,2)
t(790,571,'Change from first to last',18,sub)
for x,key,color in [(858,grid,gridink),(966,y22,teal),(1073,y24,teal)]:
    t(x,606,f"+{rows[-1][key]-rows[0][key]:.1f}",21,color,700,'end')
line(42,695,1078,695)
t(42,730,'A constant vertical offset cancels when comparing depths within each series.',23,ink,700)
t(42,759,'Six cells sampled in both summers within 2.5 km, ≥90% water in three Sentinel-2 classifications. Lines guide the eye.',17,sub)
t(42,783,'NOAA ETOPO 2022 · S. Rosier (2025), doi:10.5281/zenodo.15432859, CC BY 4.0 · Modified Copernicus Sentinel data.',17,sub)
(here/'profile.svg').write_text(''.join(s)+'</svg>\n')
