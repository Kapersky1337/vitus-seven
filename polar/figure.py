"""Render one checked Greenland cell and the measured neighborhood as vector art."""
from pathlib import Path
from html import escape
import csv
import numpy as np
root=Path(__file__).resolve().parent
field=next(r for r in csv.DictReader((root/'cells.csv').open()) if (r['i'],r['j'])==('3298','3392'))
with np.load(root/'survey.npz') as z:
    block=-z['bed'][20:25,210:215].copy()
assert round(float(block[2,2]),3)==-float(field['bed_m'])
assert abs(392-block.max()-float(field['gap_5x5_m']))<.001
out=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="800" viewBox="0 0 1120 800" role="img" aria-labelledby="title desc"><title id="title">A grid cell in southern Greenland</title><desc id="desc">The estimated depth is about 84 metres. In two summers a ship reported depths of 392 to 402 metres. The deepest of 25 nearby model cells is about 187 metres.</desc>']
ink='#10383b'
red='#a13b14'
teal='#006b70'
def rect(x,y,w,h,fill,stroke='none',sw=0):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
def t(x,y,s,size=20,color=ink,weight=400,align='start',face='Arial, sans-serif'):
    out.append(f'<text x="{x}" y="{y}" font-family="{face}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{align}">{escape(str(s))}</text>')
rect(0,0,1120,800,'#f8f7f0')
t(38,43,'SOUTH GREENLAND    /    61.25625° N, 45.86458° W',18,ink,700)
t(1080,43,'ZEEL PATEL',18,ink,700,'end')
t(38,108,'How deep is the fjord here?',51,ink,400,face='Georgia,serif')
t(38,151,'32 ship records from two summers fall in one grid cell. Depths in metres, positive down.',23)
rect(38,184,1042,1,'#99aaa4')
t(40,229,'01   /   Surrounding bed estimates',23,ink,700)
t(598,229,'02   /   Grid and echosounder',23,ink,700)
for i in range(5):
    for j in range(5):
        value=float(block[i,j])
        color='#d8e9e1' if value<70 else '#bdded6' if value<110 else '#93cbc5'
        col=ink
        if i==j==2:color,col='#a13b14','white'
        if value==block.max():color,col=teal,'white'
        x=40+95*j;y=262+64*i
        rect(x,y,92,61,color)
        t(x+46,y+40,f'{value:.0f}',27,col,700 if col=='white' else 400,'middle')
t(40,613,'North ↑    ·    5 × 5 cells    ·    Values rounded',18)
t(40,643,'Each cell spans about 224 m east–west',18)
t(40,666,'and 464 m north–south. Diagram not to scale.',18)
y=lambda v:265+v*.89
for v in range(0,401,100):
    rect(650,y(v),421,1.5,'#a3b7b0')
    t(637,y(v)+6,v,17,ink,400,'end')
for v,label,color in [(float(block[2,2]),'Centre estimate',red),(float(block.max()),'Deepest estimate in 5 × 5',teal)]:
    rect(650,y(v)-2,421,4,color)
    t(659,y(v)-11,f'{label}   {v:.1f}',20,color,700)
rect(650,y(392),421,y(402)-y(392),ink)
t(659,y(392)-16,'Ship range   392–402',21,ink,700)
t(659,y(402)+28,'Median 396 m   ·   2022 and 2024',18)
rect(38,694,1042,1,'#99aaa4')
t(40,730,'A 205 m gap remains even using the deepest nearby estimate and shallowest sounding.',22,ink,700)
t(40,762,'NOAA ETOPO 2022 (BedMachine source) and S. Rosier (2025), doi:10.5281/zenodo.15432859, CC BY 4.0.',16)
t(40,784,'The ship data lack tidal adjustment. Grid estimates and point observations describe different spatial scales.',16)
(root/'depth.svg').write_text(''.join(out)+'</svg>\n')
