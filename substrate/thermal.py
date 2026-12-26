"""Raw Landsat thermal radiance at fixed candidate locations. False precision and cloud flags matter."""
import csv
from pathlib import Path
import numpy as np
from pyproj import Transformer
HERE=Path(__file__).resolve().parent
TILES=Path('tiles')
SITES={r['label']:(float(r['x']),float(r['y'])) for r in csv.DictReader((HERE.parent/'all-candidates.csv').open()) if r['label'] and r['label']!='Tsitus'}
SITES.update({'open lake':(134.,348.),'bright glacier':(285.,88.),'Tsitus green':(535.,460.),'Tsitus grey':(496.,394.)})
def readout(path):
    d=dict(np.load(path))
    orig_x,orig_y=d['origin']
    epsg=int(d['epsg'])
    row,col=np.indices(d['trad'].shape)
    x,y=Transformer.from_crs(epsg,32607,always_xy=True).transform(orig_x+30*(col+.5),orig_y-30*(row+.5))
    x=(x-367500)/10-.5
    y=(6677400-y)/10-.5
    return d,x,y
def median(v,m):
    return round(float(np.median(v[m])),5) if m.any() else ''
def thermal(item):
    sid=item['scene']
    path=TILES/(sid+'-heat.npz')
    d,x,y=readout(path)
    # Retain flagged measurements separately to expose sensitivity to contamination.
    q=d['qa_pixel']
    available=(d['trad']>0)&(d['lwir11']>0)&(d['qa']>=0)&(d['cdist']>=0)&((q&1)==0)
    clear=available&((q&31)==0)
    radiance=.001*d['trad']
    temp=.00341802*d['lwir11']+149.-273.15
    red=.0000275*d['red']-.2
    nir=.0000275*d['nir08']-.2
    ndvi=(nir-red)/np.maximum(nir+red,1e-10)
    good=clear&(red>0)&(nir>0)&(red<=1)&(nir<=1)&((q&32)==0)&(d['qa_radsat']==0)
    aerosol=d['qa_aerosol']
    strict=good&((aerosol&1)==0)&((aerosol&2)!=0)&((aerosol&32)==0)&((aerosol>>6)<3)
    for label,(xc,yc) in sorted(SITES.items()):
        dist=10*np.hypot(x-xc,y-yc)
        small=dist<=50
        valid=small&available
        ok=small&clear
        ring=(dist>=300)&(dist<450)
        peak=(dist<=300)&available
        if peak.any():
            hottest=(radiance==radiance[peak].max())&peak
            peak_dist=median(dist,hottest)
        else:
            peak_dist=''
        yield dict(scene=sid,day=item['utc'][:10],site=label,grid_x=xc,grid_y=yc,
                   centers=int(small.sum()),valid=int(valid.sum()),clear=int(ok.sum()),
                   flagged_cloud=int((valid&((q&8)>0)).sum()),flagged_dilation=int((valid&((q&2)>0)).sum()),
                   flagged_shadow=int((valid&((q&16)>0)).sum()),flagged_snow=int((valid&((q&32)>0)).sum()),
                   refl_valid=int((good&small).sum()),median_ndvi=median(ndvi,good&small),
                   strict_valid=int((strict&small).sum()),strict_ndvi=median(ndvi,strict&small),
                   high_aerosol=int((small&good&((aerosol>>6)==3)).sum()),
                   interpolated_aerosol=int((small&good&((aerosol&32)>0)).sum()),
                   median_red=median(red,good&small),median_nir=median(nir,good&small),
                   radiance=median(radiance,valid),clear_radiance=median(radiance,ok),
                   ring_radiance=median(radiance,ring&available),ring_clear=int((ring&clear).sum()),
                   clear_ring_radiance=median(radiance,ring&clear),peak_distance_m=peak_dist,
                   surface_temp_c=median(temp,valid),st_uncertainty_k=median(.01*d['qa'],valid),
                   cloud_distance_km=median(.01*d['cdist'],valid),emissivity=median(.0001*d['emis'],valid))
def write(table,records):
    with (HERE/table).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=records[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(records)
if __name__=='__main__':
    data=[p for item in csv.DictReader((HERE/'thermal-scenes.csv').open()) for p in thermal(item)]
    assert len(data)==170
    write('thermal.csv',data)
