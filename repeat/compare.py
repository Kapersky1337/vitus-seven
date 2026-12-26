"""Time check on eight original cells. Segment centers can represent a larger footprint."""
from pathlib import Path
import sys,csv
from pyproj import Transformer
import rasterio
here=Path(__file__).resolve().parent
base=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else here.parent
t=Transformer.from_crs(4326,3338,always_xy=True).transform
with (base/'triangulate/results.csv').open() as f:
    cells={r['id']:r for r in csv.DictReader(f) if float(r['original_m'])>50}
matches=[]
with rasterio.open(base/'radar/bed-window.tif') as d,(here/'segments.csv').open() as f:
    for s in csv.DictReader(f):
        i,j=d.index(*t(float(s['lon']),float(s['lat'])))
        key=f'R{i}C{j}'
        if key not in cells:continue
        z=float(d.read(1)[i,j])
        assert abs(z-float(cells[key]['bed_m']))<.001
        matches.append(dict(id=key,**s,bed_m=round(z,3),gap_m=round(z-float(s['h']),3)))
matches.sort(key=lambda x:(x['id'],x['day']))
with (here/'matches.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=matches[0],lineterminator='\n')
    w.writeheader()
    w.writerows(matches)
print(len(matches),'segments in',len(set(m['id'] for m in matches)),'cells')
