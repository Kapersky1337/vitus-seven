"""Draw the Vitus Lake map comparison. No web basemap tiles."""
from shapely.geometry import box
from shapely.ops import unary_union
from html import escape
from maps import HERE, osm, write
from replay import footprints

frame = box(367500,6671400,374700,6677400)
outer, holes, glacier, rel = osm()
if rel['version'] != 10:
    raise RuntimeError('The relation version has changed. Reassess the comparison and labels.')
interior = unary_union(list(holes.values()))
lake = outer.difference(interior)
region = dict(footprints())
measurements = []
for label,poly in region.items():
    measurements.append(dict(site=label,area_ha=round(poly.area/10000,2),
                             pct_inside_island_ring=round(poly.intersection(interior).area/poly.area*100,3),
                             pct_inside_glacier=round(poly.intersection(glacier).area/poly.area*100,3),
                             pct_inside_lake=round(poly.intersection(lake).area/poly.area*100,3),
                             min_gap_to_any_inner_m=round(poly.distance(interior),1)))
write('map-overlap.csv',measurements)

# A north-up UTM grid. One SVG unit = six metres in the map.
def screen(x,y):
    return 48+(x-367500)/6, 188+(6677400-y)/6
def curve(geometry):
    if geometry.is_empty:
        return ''
    if geometry.geom_type=='Polygon':
        rings = [geometry.exterior,*geometry.interiors]
        return ' '.join('M'+' '.join('%.2f,%.2f'%screen(*p) for p in ring.coords)+'Z' for ring in rings)
    return ' '.join(curve(g) for g in geometry.geoms)
ink = '#102d39'
lakeblue = '#25617a'
ice = '#ddedef'
earth = '#b4c4aa'
amber = '#ffc558'
paper = '#faf8ef'
out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1296 1370" width="1296" height="1370" role="img" aria-labelledby="t d">',
       '<title id="t">Six patches at Vitus Lake</title>',
       '<desc id="d">OpenStreetMap version 10 shows the known island Tsitus. None of the six candidate shapes overlap mapped island holes. Five centroids are on the lake side and one on the glacier side.</desc>',
       '<rect width="100%" height="100%" fill="'+paper+'"/>']
def text(x,y,s,size=24,color=ink,anchor='start',weight=400,family='Arial, sans-serif',tracking=0):
    out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}" font-family="{family}" letter-spacing="{tracking}">{escape(s)}</text>')
def area(g,fill,stroke='none',width=1):
    out.append(f'<path d="{curve(g.intersection(frame))}" fill="{fill}" fill-rule="evenodd" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round"/>')
def segment(x,y,a,b,color,width=2):
    out.append(f'<path d="M{x},{y} L{a},{b}" stroke="{color}" stroke-width="{width}"/>')
text(48,44,'VITUS LAKE    /    ALASKA',19,ink,weight=700,tracking=2)
text(1248,44,'ZEEL PATEL     /     26 DEC 2026',18,ink,'end',600,tracking=1.5)
text(48,103,'Where the six patches fall on a map',52,ink,family='Georgia,serif')
text(48,151,'No candidate overlaps an island outline in the September 2026 OpenStreetMap lake record.',24)
area(frame,earth)
area(lake,lakeblue)
area(glacier,ice)
area(region['Tsitus'],'none',ink,3)
for label,g in region.items():
    if label!='Tsitus':area(g,amber,ink,2)
text(648,278,'B E R I N G    G L A C I E R',24,'#436574','middle',600)
text(375,872,'V I T U S    L A K E',25,'#e2f1f6','middle',600)
for key,(xoff,yoff) in {'A':(-33,-46),'B':(59,-48),'C':(-66,18),'D':(-66,12),'E':(5,61),'F':(54,44)}.items():
    p=region[key].centroid
    x,y=screen(p.x,p.y)
    segment(x,y,x+xoff,y+yoff,ink,2.5)
    out.append(f'<circle cx="{x+xoff}" cy="{y+yoff}" r="22" fill="{ink}" stroke="{amber}" stroke-width="2"/>')
    text(x+xoff,y+yoff+8,key,23,paper,'middle',700)
x,y=screen(region['Tsitus'].centroid.x,region['Tsitus'].centroid.y)
text(x+16,y,'Tsitus',25,ink,'middle',700)
text(x+16,y+28,'Island',25,ink,'middle',700)
text(88,240,'N',20,ink,'middle',600)
segment(88,251,88,320,ink,3)
out.append('<path d="M88,245 L80,266 L96,266 Z" fill="#102d39"/>')
segment(86,1142,86+1000/6,1142,paper,5)
text(86,1126,'1 km',20,paper)
for x,c,s in [(48,amber,'2026 candidate'),(354,ice,'Mapped ice'),(604,lakeblue,'Mapped water'),(903,earth,'Outside ice and water')]:
    out.append(f'<rect x="{x}" y="1219" width="22" height="22" fill="{c}" stroke="{ink}"/>')
    text(x+34,1238,s,21)
text(48,1280,'The edit date does not establish the imagery date. Black outline at Tsitus gives the optical control.',21)
text(48,1316,'Map data © OpenStreetMap contributors, ODbL 1.0 · openstreetmap.org/copyright · Lake relation 1553424 v10',18)
text(48,1346,'Contains modified Copernicus Sentinel data (1 September 2026) via Element 84. UTM zone 7N. No field verification.',18)
(HERE/'overlay.svg').write_text('\n'.join(out+['</svg>'])+'\n')
