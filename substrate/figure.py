"""Plot classified interior grid cells from the published CSV, with one fixed color key."""
import csv
from pathlib import Path
from datetime import datetime
import xml.etree.ElementTree as ET
from collections import defaultdict
from decimal import Decimal as D

here=Path(__file__).resolve().parent
observations=defaultdict(dict)
for row in csv.DictReader((here/'interior-c.csv').open()):
    observations[row['day']][int(row['x']),int(row['y'])]=D(row['ndvi'])
assert len(observations)==10 and all(len(m)==228 for m in observations.values())
counts={row['day']:int(row['over_30']) for row in csv.DictReader((here/'optical.csv').open()) if row['site']=='C'}
palette=['#536a74','#86aaa8','#bbd2c1','#98cf82','#dcf573','#ffdc72']
out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 824" width="1080" height="824" role="img" aria-labelledby="title desc">',
     '<title id="title">Site C · Sentinel-2 greenness index at 228 fixed grid cells</title>',
     '<desc id="desc">None exceeded 0.30 on three 2024 and 2025 dates. In seven 2026 images between July and September the count ranged from 63 to 97. The same 52 cells exceeded 0.30 in all seven.</desc>',
     '<rect width="1080" height="824" fill="#122c30"/>']
def text(x,y,label,size=18,color='#f5f5ee',align='start',font='Helvetica,Arial,sans-serif'):
    out.append(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" text-anchor="{align}" fill="{color}">{label}</text>')
text(36,56,'Site C    /    A patch of rising near-infrared contrast',38,font='Georgia,serif')
text(36,94,'Same 228 interior cells each time. The number below each map counts cells with NDVI above 0.30.',20,'#c1d5ce')
for i,(day,values) in enumerate(sorted(observations.items())):
    x0,y0=72+(i%5)*202,158+286*(i//5)
    date=datetime.strptime(day,'%Y%m%d')
    text(x0+64,y0-18,f'{date.day} {date:%b %Y}',20,align='middle')
    paths=defaultdict(list)
    for (x,y),v in values.items():
        j=sum(v>D(k)/10 for k in range(1,6))
        paths[j].append(f'M{x0+8*(x-220)} {y0+8*(y-258)}h7.5v7.5h-7.5z')
    for j,moves in sorted(paths.items()):
        out.append(f'<path fill="{palette[j]}" d="{"".join(moves)}"/>')
    assert counts[day]==sum(v>D('.30') for v in values.values())
    text(x0+64,y0+210,str(counts[day]),26,align='middle',color='#dcf573' if counts[day] else '#bbd2c1')
out.append('<path d="M36 684H1044" stroke="#536a74"/>')
text(36,731,'NDVI',19)
for i,(color,label) in enumerate(zip(palette,['≤ .10','≤ .20','≤ .30','≤ .40','≤ .50','> .50'])):
    x=123+i*132
    out.append(f'<rect x="{x}" y="710" width="24" height="24" fill="{color}"/>')
    text(x+32,730,label,19)
text(1044,731,'10 m grid',18,align='end')
text(36,788,'Zeel Patel  ·  Vitus Lake  ·  Contains modified Copernicus Sentinel data (2024–2026)',17,'#c1d5ce')
out.append('</svg>')
s='\n'.join(out)+'\n'
ET.fromstring(s)
(here/'signal.svg').write_text(s)
