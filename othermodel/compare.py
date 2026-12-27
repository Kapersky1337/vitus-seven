"""Reproduce two paired-model comparisons and two non-native sensitivity experiments."""
import csv
import json
import sys
from pathlib import Path
from statistics import median

import numpy as np

HERE=Path(__file__).resolve().parent
WORLD=Path(sys.argv[1]) if __name__=='__main__' and len(sys.argv)>1 else HERE.parent/'worldtest'

def read(file):
    with file.open() as src:
        return list(csv.DictReader(src))

def write(file,items):
    with (HERE/file).open('w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=items[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(items)

def key(v):return v['id'],int(v['row']),int(v['col'])

def join():
    table={key(v):v for v in read(HERE/'inputs.csv')}
    survey=read(WORLD/'sonar'/'depth.csv')
    assert set(table)==set(map(key,survey)) and len(table)==len(survey)==488
    sites={v['id']:v for v in json.loads((WORLD/'sites.json').read_text())}
    output=[]
    for rid in sorted({k[0] for k in table},reverse=True):
        site=sites[rid]
        lake=float(site['water_m'])
        row0,col0=site['native_origin_rc']
        with np.load(WORLD/'tiles'/(rid+'.npz')) as f:
            h,n,t=[f[k].astype(float) for k in ('w','n','t')]
        for row in survey:
            if row['id']!=rid:continue
            r,c=int(row['row']),int(row['col'])
            i,j=r-row0,c-col0
            a=table[key(row)]
            surface=h[i,j]-n[i,j]
            boost=lake-surface+t[i,j]
            assert abs(boost-float(row['predicted_depth_m']))<0.00051
            obs=float(row['survey_median_m'])
            far_surface=float(a['far_surface_m'])
            far=float(a['far_ice_m']) if a['far_ice_m'] else None
            mil=float(a['mil_thickness_mean_m']) if a['mil_thickness_mean_m'] else None
            paired=lake-far_surface+far if far else None
            def fmt(v):return round(float(v),3) if v is not None else ''
            output.append(dict(id=rid,row=r,col=c,lon=row['lon'],lat=row['lat'],n=row['n'],
                interior3x3=row['interior3x3'],ref_m=fmt(lake),survey_m=fmt(obs),iceboost_m=fmt(boost),
                farinotti_m=fmt(paired),survey_minus_iceboost_m=fmt(obs-boost),
                survey_minus_farinotti_m=fmt(obs-paired if far else None),
                iceboost_surface_m=fmt(surface),iceboost_ice_m=fmt(t[i,j]),
                farinotti_surface_m=fmt(far_surface),farinotti_ice_m=fmt(far),
                hybrid_millan_m=fmt(lake-surface+mil if mil else None),
                hybrid_farinotti_m=fmt(lake-surface+far if far else None)))
    return output

def summary(rows):
    out=[]
    for name,rid in [('Viedma','RGI60-17.05076'),('Upsala','RGI60-17.00172'),('Both','')]:
        area=[v for v in rows if not rid or v['id']==rid]
        paired=[v for v in area if v['farinotti_m']!='']
        for label,items in [
            ('paired',paired),
            ('interior',[v for v in paired if int(v['interior3x3'])]),
            ('hybrid',[v for v in paired if v['hybrid_millan_m']!=''])
        ]:
            def count(field):return sum(r[field]>500 for r in items)
            def med(field):return round(median(r[field] for r in items),3)
            out.append(dict(area=name,sample=label,cells=len(items),soundings=sum(int(v['n']) for v in items),
                survey_gt500=count('survey_m'),iceboost_gt500=count('iceboost_m'),farinotti_gt500=count('farinotti_m'),
                iceboost_max_m=max(v['iceboost_m'] for v in items),farinotti_max_m=max(v['farinotti_m'] for v in items),
                median_survey_minus_iceboost_m=med('survey_minus_iceboost_m'),
                median_survey_minus_farinotti_m=med('survey_minus_farinotti_m'),
                hybrid_farinotti_gt500=count('hybrid_farinotti_m') if label=='hybrid' else '',
                hybrid_millan_gt500=count('hybrid_millan_m') if label=='hybrid' else '',
                hybrid_millan_and_survey_gt500=sum(v['survey_m']>500 and v['hybrid_millan_m']>500 for v in items) if label=='hybrid' else ''))
    return out

if __name__=='__main__':
    rows=join()
    stats=summary(rows)
    write('comparison.csv',rows)
    write('summary.csv',stats)
    print((HERE/'summary.csv').read_text())
