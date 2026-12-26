"""Replay the older Landsat test using the parent project's window fetcher."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import csv
import sys
import json
import numpy as np
from scipy import ndimage as nd

HERE = Path(__file__).resolve().parent
BASE = HERE.parent if len(sys.argv) == 1 else Path(sys.argv[1])
REF = 'S2B_7VCG_20260901_0_L2A'


def setup():
    sys.path.insert(0, str(BASE.resolve()))
    import fetch
    old = json.loads((HERE/'early.json').read_text())
    known = json.loads((BASE/'scenes.json').read_text())
    selected = {**old, **{k:v for k,v in known.items() if k.startswith('L')}}
    for _ in range(3):
        with ThreadPoolExecutor(3) as pool:
            list(pool.map(fetch.fetch, selected.items()))
        if all((Path('tiles')/(k+'.npz')).exists() for k in selected):
            return selected
    raise RuntimeError('Some tiles did not download. Retry missing tiles or review the manifest.')


def reference():
    """Find the closed components matching all published site centers and sizes."""
    with np.load(BASE/'laser/site_b.npz') as archive:
        water = archive['20260901'][1].astype(bool)
    raw = Path('tiles')/(REF+'.npz')
    if raw.is_file():
        with np.load(raw) as d:
            g,n,s,q = [d[k] for k in 'gnsq']
        assert np.array_equal(water,(s<450)&(g>=400)&(n<g)&(q>1)&(q<=7))
    labels, _ = nd.label(~water, np.ones((3,3)))
    edge = set(np.r_[labels[0],labels[-1],labels[:,0],labels[:,-1],0])
    source = [r for r in csv.DictReader((BASE/'all-candidates.csv').open()) if r['label']]
    masks = {}
    for row in sorted(source,key=lambda r:r['label']):
        n = round(float(row['base_ha'])*100)
        matches = []
        for k in np.flatnonzero(np.bincount(labels.ravel())==n):
            if k in edge:
                continue
            mask = labels==k
            y,x = nd.center_of_mass(mask)
            if abs(x-float(row['x']))<.006 and abs(y-float(row['y']))<.006:
                matches.append(mask)
        assert len(matches)==1
        masks[row['label']] = matches[0]
    assert len(masks)==7
    return masks


def footprints():
    """Convert the native reference cells to polygons on the UTM 7N grid."""
    from rasterio.features import shapes
    from rasterio.transform import from_origin
    from shapely.geometry import shape
    from shapely.ops import unary_union
    grid = from_origin(367500,6677400,10,10)
    for label,mask in reference().items():
        cells = shapes(mask.astype('uint8'),mask=mask,transform=grid)
        poly = unary_union([shape(s) for s,v in cells])
        assert poly.area==int(mask.sum())*100
        yield label,poly


def inspect(file, masks):
    with np.load(file) as d:
        g,n,s,q = [d[k] for k in 'gnsq']
    assert n.shape==(200,240)
    valid = (q&1)==0
    assert valid.all()
    qa_water = float(((q&128)>0).mean())
    for cut in [9600,10900,12500]:
        water = (s>0)&(s<8200)&(n<cut)&(g>n)
        b, _ = nd.label(~water, np.ones((3,3)))
        origin = np.unique(b[0])
        north = np.isin(b,origin[origin>0])
        sizes = np.bincount(b.ravel())
        edge = np.unique(np.r_[b[0],b[-1],b[:,0],b[:,-1],0])
        for key, region in masks.items():
            m = region[1::3,1::3]
            overlap = np.bincount(b[m],minlength=len(sizes))
            overlap[edge] = 0
            best = (overlap/(m.sum()+sizes-overlap)).max()
            yield dict(scene=file.stem,date=file.stem[17:25],qa_water_frac=round(qa_water,6),
                       included=int(qa_water>=.10),near_ir_below=cut,site=key,
                       footprint_cells=int(m.sum()),linked_to_north=int(north[m].sum()),
                       closed_iou=round(float(best),5),half_overlap=int(best>=.5))


if __name__=='__main__':
    selected = setup()
    masks = reference()
    results = [r for k in sorted(selected,key=lambda k:selected[k]['day']) if k.startswith('L')
               for r in inspect(Path('tiles')/(k+'.npz'),masks)]
    with (HERE/'older.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(results[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(results)
    for year in ['LT05','LC0']:
        for cut in (9600,10900,12500):
            rows = [r for r in results if r['site']!='Tsitus' and r['included']
                    and r['near_ir_below']==cut and r['scene'].startswith(year)]
            print(year, cut, len(rows), 'half overlaps', sum(r['half_overlap'] for r in rows),
                  'north range', min(r['linked_to_north']/r['footprint_cells'] for r in rows),
                  max(r['linked_to_north']/r['footprint_cells'] for r in rows),
                  'IoU range', min(r['closed_iou'] for r in rows),max(r['closed_iou'] for r in rows))
