"""Audit the public tables and export optical footprints for independent comparison."""
from pathlib import Path
import csv
import json
from xml.etree import ElementTree as ET
from pyproj import Transformer
from shapely.geometry import shape
from shapely.geometry.polygon import orient
from shapely import transform
from prior.replay import footprints

def rows(file):
    with Path(file+'.csv').open() as f:
        return list(csv.DictReader(f))

def strict(r):
    return r['stable']==r['after_1']=='1' and float(r['snow_fraction'])==float(r['poor_fraction'])==0

points={r['label']:r for r in rows('all-candidates') if r['label']}
summary={r['site']:r for r in rows('separation/summary')}
passes=rows('separation/rings')
assert len(rows('separation/screen'))==294
assert len(points)==len(summary)==7
assert round(sum(float(p['base_ha']) for k,p in points.items() if k!='Tsitus'),2)==26.96
for key,z in summary.items():
    use=[r for r in passes if r['site']==key and r['clear']=='1']
    assert len(use)==int(z['clear']) and sum(strict(r) for r in use)==int(z['strict'])
    hits=[r['date'] for r in use if r['ring']=='1']
    assert len(hits)==int(z['ring']) and min(hits)==z['first']
    assert sum(float(r['class_only'])>=.5 for r in use)==int(z['class_only'])
    if key=='B':
        assert not any(strict(r) for r in use if r['date'].startswith('2026'))
    print(key,len(hits),len(use),sum(strict(r) for r in use))
c=rows('substrate/interior-c')
dates=sorted(set(r['day'] for r in c))
assert len(dates)==10 and len(c)==2280
sets=[{(r['x'],r['y']) for r in c if r['day']==d and float(r['ndvi'])>.3} for d in dates]
assert list(map(len,sets))==[0,0,0,63,83,89,86,90,92,97]
assert len(set.intersection(*sets[3:]))==52
assert all(int(r['over_30'])==0 for r in rows('substrate/optical') if r['site'] in ('A','B','D','E','F'))
for r in rows('prior/map-overlap'):
    assert float(r['pct_inside_island_ring'])==(97.065 if r['site']=='Tsitus' else 0)
for r in rows('prior/older'):
    if r['site']!='Tsitus' and r['included']=='1':
        assert int(r['half_overlap'])==int(r['date'][:4]>'2010')
to_geo=Transformer.from_crs(32607,4326,always_xy=True)
to_grid=Transformer.from_crs(4326,32607,always_xy=True)
kml=ET.Element('kml',xmlns="http://www.opengis.net/kml/2.2")
doc=ET.SubElement(kml,'Document')
ET.SubElement(doc,'name').text='Vitus Lake · 1 September 2026 · Zeel Patel'
features=[]
for name,p in footprints():
    z=summary[name]
    props=dict(site=name,reference='2026-09-01',grid_ha=p.area/1e4,
               role='known control' if name=='Tsitus' else 'unverified spectral footprint',
               usable=int(z['clear']),rings=int(z['ring']),strict=int(z['strict']),
               credit='Zeel Patel · Contains modified Copernicus Sentinel data (2026)')
    assert p.is_valid and props['grid_ha']==float(points[name]['base_ha'])
    wgs=orient(transform(p,to_geo.transform,interleaved=False))
    def ring(q):
        return [[round(x,8),round(y,8)] for x,y in q.coords]
    geo=dict(type='Polygon',coordinates=[ring(q) for q in [wgs.exterior,*wgs.interiors]])
    back=transform(shape(geo),to_grid.transform,interleaved=False)
    assert back.is_valid and back.symmetric_difference(p).area/p.area<.0001
    features.append(dict(type='Feature',id=name,properties=props,geometry=geo))
    item=ET.SubElement(doc,'Placemark')
    ET.SubElement(item,'name').text='Tsitus Island (control)' if name=='Tsitus' else 'Site '+name
    ET.SubElement(item,'description').text=f"{props['role']} · {p.area/1e4:g} ha on the grid. Not a surveyed shore. Unsuitable for navigation. {props['credit']}."
    style=ET.SubElement(item,'Style')
    ET.SubElement(ET.SubElement(style,'PolyStyle'),'color').text='6000f7ff' if name!='Tsitus' else '60ffffff'
    polygon=ET.SubElement(item,'Polygon')
    for i,coords in enumerate(geo['coordinates']):
        bound=ET.SubElement(polygon,'outerBoundaryIs' if i==0 else 'innerBoundaryIs')
        ET.SubElement(ET.SubElement(bound,'LinearRing'),'coordinates').text=' '.join(f'{x},{y},0' for x,y in coords)
Path('vitus.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features),separators=(',',':'),ensure_ascii=False)+'\n')
ET.ElementTree(kml).write('vitus.kml',encoding='utf-8',xml_declaration=True)
assert len(ET.parse('vitus.kml').findall('.//{*}Placemark'))==7
print('Passed. Seven geometries in both formats.')
