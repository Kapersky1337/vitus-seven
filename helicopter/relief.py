"""Use GPR and ship measurements as separate endpoints of a bed relief comparison."""
from pathlib import Path
import csv
import sys
import numpy as np
from flight import HERE, save, fmt

WORLD=Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent/'worldtest'
def read(path):
    with path.open() as f:return list(csv.DictReader(f))
def strict(r):
    return int(r['n'])>=20 and int(r['valid_5']) and float(r['nearest_m'])<=25 and float(r['nearest_tagged_point_m'])>1000

def main():
    flight=read(HERE/'flight.csv')
    sea=read(WORLD/'sonar/depth.csv')
    samples=read(WORLD/'cells.csv')
    summary=[]
    for site,key in [('Upsala','RGI60-17.00172'),('Viedma','RGI60-17.05076')]:
        radar=[r for r in flight if r['id']==key]
        sonar=[r for r in sea if r['id']==key]
        for cohort in ('all','restricted'):
            if cohort=='restricted':
                radar=[r for r in radar if strict(r)]
                sonar=[r for r in sonar if int(r['n'])>=5 and int(r['within25m_n']) and int(r['interior3x3'])]
            # Positive means measured bed is higher than predicted for both groups.
            a=np.array([float(p['radar_minus_model_b']) for p in radar])
            b=-np.array([float(p['survey_minus_model_m']) for p in sonar])
            summary.append(dict(site=site,cohort=cohort,radar_cells=len(a),sonar_cells=len(b),
                radar_bed_residual_m=fmt(np.median(a)),sonar_bed_residual_m=fmt(np.median(b)),
                contrast_m=fmt(np.median(a)-np.median(b))))
    save('cohort.csv',summary)
    # Retain the featured Viedma sonar cell from the earlier survey comparison.
    low=max(sonar,key=lambda r:float(r['survey_minus_model_m']))
    high=max(radar,key=lambda r:float(r['floor_b_5']))
    assert (high['row'],high['col'],low['row'],low['col'])==('400','217','518','345')
    i,j=[int(low[k]) for k in ['row','col']]
    with np.load(HERE/(key+'.npz')) as f:
        h,u,s=f['bands'].astype(float)
    water=next(r for r in samples if r['id']==key and int(r['row'])==i and int(r['col'])==j)
    geoid=float(water['geoid'])
    nominal=float(water['ref_m'])
    ell=nominal+geoid
    model=s-h
    depth=float(low['survey_median_m'])
    first=float(high['radar_b']); last=ell-depth
    m1=float(high['model_b']); m2=model[i,j]
    separation=100*np.hypot(i-int(high['row']),j-int(high['col']))
    assert abs(ell-m2-float(low['predicted_depth_m']))<.002
    contrast=[]
    for level in [nominal-10,nominal,252,nominal+10]:
        end=level+geoid-depth
        contrast.append(dict(water_reference_m=level,water_geoid_m=geoid,utm_distance_m=fmt(separation),
            observed_high_m=first,observed_low_m=fmt(end),observed_span_m=fmt(first-end),
            modeled_high_m=m1,modeled_low_m=fmt(m2),modeled_span_m=fmt(m1-m2),span_gap_m=fmt(first-end-m1+m2)))
    save('contrast.csv',contrast)
    stress=[]
    for k in (3,5,11):
        r=k//2
        window=np.s_[i-r:i+r+1,j-r:j+r+1]
        assert np.isfinite((model[window]-u[window])).all() and (h[window]>0).all()
        upper=float(high[f'floor_b_{k}'])
        lower=float((model[window]-u[window]).min()-(ell+10-.963*float(low['survey_min_m'])))
        stress.append(dict(side_cells=k,radar_remaining_m=upper,sonar_remaining_m=fmt(lower),
                           total_remaining_m=fmt(upper+lower)))
    save('stress.csv',stress)
if __name__=='__main__':main()
