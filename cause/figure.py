"""Draw the fixed-site comparison as a self-contained SVG with no extrapolation."""
import csv
from pathlib import Path
from datetime import date
from xml.sax.saxutils import escape
here=Path(__file__).resolve().parent
def rows(name):
    with (here/name).open() as file:return list(csv.DictReader(file))
points=[r for r in rows('historical.csv') if r['point']=='R38C27' and int(r['valid_cells'])==121]
[r]=[a for a in rows('cells.csv') if a['id']=='R38C27' and a['grid']=='native']
v=float(r['bed_m'])
h=float(r['laser_m'])
def x(d):
    return 94+938*(date.fromisoformat(d[:10])-date(2011,1,1)).days/((date(2027,1,1)-date(2011,1,1)).days)
def y(z):
    return 500-2.76*z
out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 638" role="img" aria-labelledby="title desc">',
     '<title id="title">Vitus Lake, Alaska, R38C27</title>',
     f'<desc id="desc">Local stereo surface heights fall below the released bed of {v:.2f} metres. In August 2026 the water-like laser returns have a median height of {h:.2f} metres. The mismatch is {v-h:.2f} metres.</desc>',
     '<rect width="1100" height="638" rx="12" fill="#fcfbf7"/>',
     '<g font-family="Helvetica Neue,Arial,sans-serif">']
def label(cx,cy,s,size=17,color='#223646',weight=400,anchor='start'):
    out.append(f'<text x="{cx:.2f}" y="{cy:.2f}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{escape(s)}</text>')
def line(x1,y1,x2,y2,color,width=1,dash=''):
    out.append(f'<path d="M{x1:.2f},{y1:.2f} L{x2:.2f},{y2:.2f}" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash or "none"}"/>')
def dot(cx,cy,r,fill):
    out.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r}" fill="{fill}" stroke="#fcfbf7" stroke-width="1.3"/>')
navy='#123850'
red='#b64824'
blue='#1664b4'
gray='#536a78'
teal='#00796f'
label(54,44,'VITUS LAKE    /    ALASKA     •     CELL R38C27',15,teal,700)
label(1046,44,'ZEEL PATEL',15,gray,600,'end')
label(54,94,'The laser reads 85 metres below the mapped bed',36,navy,700)
label(54,130,'Height above the WGS84 ellipsoid, metres',18,gray)
for val in (0,20,40,60,80,100):
    line(94,y(val),1032,y(val),'#d9dfdf')
    label(77,y(val)+6,str(val),17,gray,400,'end')
for yr in range(2011,2027,3):
    xpos=x(f'{yr}-01-01')
    label(xpos,531,str(yr),17,gray,400,'middle')
line(94,y(v),1032,y(v),red,2.6,'8 5')
label(1032,y(v)-15,f'Modelled bed   {v:.2f} m',20,red,600,'end')
for point in points:dot(x(point['utc']),y(float(point['patch_p50_m'])),5.7,teal)
label(132,180,'March 2013   104.00 m',18,teal,600)
line(x('2013-03-19'),186,x('2013-03-19'),y(104)-8,teal)
label(465,360,'December 2018   36.66 m',18,teal,600)
line(x('2018-12-23'),369,x('2018-12-23'),y(36.656)-9,teal)
px=x(r['day'])
for val in [v,h]:line(px-8,y(val),px+8,y(val),navy,2)
line(px,y(v),px,y(h),navy,2)
label(px-22,(y(v)+y(h))/2+8,f'{v-h:.2f} m',30,navy,700,'end')
label(px-20,y(h)+6,'August 2026   13.34 m',19,blue,600,'end')
dot(px,y(h),8,blue)
dot(59,570,6,teal)
label(75,576,'ArcticDEM, 22 m patch at pixel centre',17,teal,600)
dot(460,570,6,blue)
label(476,576,'ICESat-2, laser median in 100 m cell',17,blue,600)
label(54,609,'Sources   PGC ArcticDEM v4.1   /   Tober et al. (2026)   /   NASA ATL03     •     Strip heights lack common ground control.',16,gray)
out.append('</g></svg>')
(here/'time.svg').write_text('\n'.join(out)+'\n')
