"""Compare published points against public catalog services. Re-run results can change."""
import csv
from datetime import datetime, timezone
from pathlib import Path
import sys

from pyproj import Geod, Transformer
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from shapely.geometry import Point, Polygon

HERE = Path(__file__).resolve().parent
BASE = HERE.parent if len(sys.argv) == 1 else Path(sys.argv[1])
OSM = 'https://api.openstreetmap.org/api/0.6/'
GNIS = 'https://carto.nationalmap.gov/arcgis/rest/services/geonames/MapServer/'
NHD = 'https://hydro.nationalmap.gov/arcgis/rest/services/'
GLIMS = 'https://www.glims.org/geoserver/ows'
xy = Transformer.from_crs(4326, 32607, always_xy=True).transform
session = requests.Session()
session.headers.update({'User-Agent':'Vitus Lake research / https://github.com/Kapersky1337/vitus-seven'})
session.mount('https://', HTTPAdapter(max_retries=Retry(total=2, backoff_factor=1, status_forcelist=[429,500,502,503,504])))
geod = Geod(ellps='WGS84')


def get(url, **params):
    response = session.get(url, params=params, timeout=60)
    response.raise_for_status()
    data = response.json()
    if data.get('error') or data.get('exceededTransferLimit'):
        raise ValueError('Incomplete query response: '+url)
    return data


def write(file, rows):
    with (HERE/file).open('w', newline='') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def osm():
    """Retrieve the entire multipolygon rather than inferring holes from names."""
    full = get(OSM+'relation/1553424/full.json')['elements']
    glacier = get(OSM+'way/461990960/full.json')['elements']
    rel = next(x for x in full if x['type']=='relation' and x['id']==1553424)
    outlines = {}
    for src in [full,glacier]:
        nodes = {x['id']:xy(x['lon'],x['lat']) for x in src if x['type']=='node'}
        for row in src:
            if row['type']!='way':
                continue
            coords = [nodes[k] for k in row['nodes']]
            assert coords[0]==coords[-1], 'Map changed, check ring assembly'
            poly = Polygon(coords)
            assert poly.is_valid, 'Map changed, check invalid geometry'
            outlines[row['id']] = poly
    inner = {m['ref']:outlines[m['ref']] for m in rel['members'] if m['role']=='inner'}
    outer, = [outlines[m['ref']] for m in rel['members'] if m['role']=='outer']
    assert len(inner)+1==len(rel['members'])
    print('Vitus Lake relation', rel['version'], 'inner rings',len(inner),flush=True)
    return outer, inner, outlines[461990960], rel


def nearest(layer):
    data = get(GNIS+str(layer)+'/query',f='json',geometry='-143.7,60.07,-143.1,60.30',
               geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,
               spatialRel='esriSpatialRelIntersects',outFields='*',returnGeometry='true')
    return [(r['attributes'],dict(x=x,y=y)) for r in data['features'] for x,y in r['geometry']['points']
            if -143.7<=x<=-143.1 and 60.07<=y<=60.30]


def hydro(service,lon,lat):
    return [x['attributes'] for x in get(NHD+service+'/query', f='json',geometry=f'{lon},{lat}',
                geometryType='esriGeometryPoint',inSR=4326,spatialRel='esriSpatialRelIntersects',
                outFields='*',returnGeometry='false')['features']]


def ice(lon,lat):
    q = f'INTERSECTS(entity_geom, POINT({lon} {lat}))'
    data = get(GLIMS, service='WFS',request='GetFeature',version='1.0.0',
               typeName='GLIMS:GLIMS_Glacier_Outlines',outputFormat='application/json',
               cql_filter=q, propertyName='glac_id,anlys_id,line_type,glac_name,src_date,chief_affl,subm_id',
               maxFeatures=50)
    assert len(data['features'])==data['numberMatched']
    return sorted([r['properties'] for r in data['features']],key=lambda t:t['src_date'])


def main():
    sites = [r for r in csv.DictReader((BASE/'all-candidates.csv').open()) if r['label']]
    land = nearest(5)
    historical = nearest(14)
    islands = [(r,p) for r,p in land if r['gaz_featureclass']=='Island']
    names = []
    for layer,records in [(5,land),(14,historical)]:
        for r,p in records:
            names.append(dict(layer=layer,gnis=r['gaz_id'],name=r['gaz_name'],kind=r['gaz_featureclass'],
                              lon=round(p['x'],6),lat=round(p['y'],6)))
    write('names.csv', sorted(names,key=lambda r:r['gnis']))
    outer, inner, glacier, rel = osm()
    display, tables = [], []
    for s in sorted(sites,key=lambda r:r['label']):
        label = s['label']
        lon, lat = float(s['lon']), float(s['lat'])
        point = Point(xy(lon,lat))
        dist, ring = min((v.distance(point),k) for k,v in inner.items())
        display.append(dict(site=label,lon=lon,lat=lat,osm_lake_version=rel['version'],outer=int(outer.covers(point)),
                            glacier=int(glacier.covers(point)),to_lake_exterior_m=round(outer.boundary.distance(point),1),
                            nearest_lake_inner_id=ring,to_inner_polygon_m=round(dist,1),inside_inner=int(dist==0)))
        match, near_id = min((geod.inv(lon,lat,p['x'],p['y'])[2],r['gaz_id']) for r,p in islands)
        old = hydro('nhd/MapServer/12',lon,lat)
        new = hydro('3DHP_all/MapServer/60',lon,lat)
        older = ice(lon,lat)
        row = dict(site=label,nearest_island_gnis=near_id,distance_to_gnis_point_m=round(match),
                   legacy_nhd='|'.join(x['GNIS_NAME'] or 'unnamed' for x in old),
                   nhd_code='|'.join(str(x['FCODE']) for x in old),
                   nhd_record_date='|'.join(datetime.fromtimestamp(x['FDATE']/1000,timezone.utc).date().isoformat() for x in old),
                   modern_3dhp='|'.join(x['featuretypelabel'] for x in new),
                   glims_glacier_ids='|'.join(x['glac_id'] for x in older),glims_analysis='|'.join(str(x['anlys_id']) for x in older),
                   glims_source_dates='|'.join(x['src_date'][:10] for x in older))
        print(row,flush=True)
        tables.append(row)
    write('map-points.csv',display)
    write('catalogs.csv',tables)


if __name__=='__main__':
    main()
