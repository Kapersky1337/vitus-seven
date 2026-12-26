"""Compare shapefile lake outlines to 2026 footprints in UTM zone 7N."""
from pathlib import Path
import csv
import sys
from pyproj import CRS, Transformer
import shapefile
from shapely.geometry import Polygon, shape
from shapely.ops import unary_union
from shapely import make_valid, transform
from replay import footprints


def polygons(geom):
    if geom.geom_type=='Polygon':
        yield geom
    elif hasattr(geom, 'geoms'):
        for geom_part in geom.geoms:
            yield from polygons(geom_part)


def evaluate(path, regions):
    crs = CRS.from_wkt(path.with_suffix('.prj').read_text())
    to_local = Transformer.from_crs(crs,32607,always_xy=True).transform
    area = unary_union(list(regions.values())).envelope.buffer(10000)
    epochs = {}
    rick = path.stem=='AllLakes_AK'
    with (shapefile.Reader(str(path)) if rick else shapefile.Reader(shp=str(path))) as reader:
        for item in (reader.iterShapeRecords() if rick else reader.iterShapes()):
            if rick:
                # The same identifier also appears on small polygons nearby.
                info = item.record
                if info.LakeID!='RGI60-01.13635n325' or info.AREA_GEO<80:
                    continue
                group = str(info.YearStart)+'-'+str(info.YearEnd)
                record = item.shape
            else:
                group = path.stem
                record = item
            if record.shapeType==0:
                continue
            obj = transform(shape(record.__geo_interface__),to_local,interleaved=False)
            if not area.intersects(obj.envelope):
                continue
            parts, count = epochs.setdefault(group, ([],0))
            if not obj.is_valid:
                fixed = make_valid(obj)
                if rick:
                    assert fixed.symmetric_difference(obj.buffer(0)).area < 0.01
                obj = fixed
                count += 1
            parts.extend(polygons(obj))
            epochs[group] = parts,count
    if not epochs:
        raise ValueError('No local polygon features in '+path.name)
    if rick:
        assert len(epochs)==4
    for group,(parts,repaired) in sorted(epochs.items()):
        yield from compare(group, parts, repaired, regions)


def compare(group, parts, repaired, regions):
    water = unary_union(parts)
    shell = unary_union([Polygon(part.exterior) for part in parts])
    holes = shell.difference(water)
    for label,region in regions.items():
        water_pct = 100*region.intersection(water).area/region.area
        hole_pct = 100*region.intersection(holes).area/region.area
        yield dict(layer=group,site=label,parts=len(parts),repaired=repaired,
                   lake_pct=round(water_pct,3),hole_pct=round(hole_pct,3),
                   outside_pct=round(100-water_pct-hole_pct,3),
                   distance_to_water_m=round(region.distance(water),1),
                   nearest_hole_m='' if holes.is_empty else round(region.distance(holes),1))


if __name__=='__main__':
    if len(sys.argv)<3:
        raise SystemExit('Usage: python prior/inventory.py PROJECT_ROOT FILE.shp [FILE2.shp ...]')
    regions = dict(footprints())
    rows = [row for value in sys.argv[2:] for row in evaluate(Path(value),regions)]
    out = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(rows)
