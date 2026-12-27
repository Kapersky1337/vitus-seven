"""Compare GPR observations with the IceBoost v2.0 grids at native resolution."""
import csv
from pathlib import Path
import numpy as np
from pyproj import Transformer
from scipy.spatial import cKDTree
HERE=Path(__file__).resolve().parent
KEYS={'Upsala':'00172','Perito Moreno':'00312','Viedma':'05076'}
utm=Transformer.from_crs(4326,32718,always_xy=True).transform
geo=Transformer.from_crs(32718,4326,always_xy=True).transform

def save(name,rows):
    with (HERE/name).open('w',newline='') as out:
        writer=csv.DictWriter(out,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def fmt(v):return round(float(v),3) if np.isfinite(v) else ''

def measure(glacier,values,indices):
    key='RGI60-17.'+KEYS[glacier]
    with np.load(HERE/(key+'.npz')) as z:
        x0,y0=z['corner']
        t,e,s=z['bands'].astype(float)
        gt=cKDTree(np.column_stack(utm(z['lon'],z['lat'])))
    x,y,surf,h,bed,geoid,u=values.T
    assert np.max(abs(surf-h-bed))<.01
    measured=bed+geoid
    model=s-t
    ii=((y0-y)//100).astype(int)
    jj=((x-x0)//100).astype(int)
    assert min(ii)>=1 and min(jj)>=1 and max(ii)<t.shape[0]-1 and max(jj)<t.shape[1]-1
    dist=gt.query(np.column_stack((x,y)))[0]
    rows=[]
    for i,j in sorted(set(zip(ii,jj))):
        if not t[i,j]>0 or not np.isfinite(model[i,j]): continue
        k=(ii==i)&(jj==j)
        cx,cy=x0+100*j+50,y0-100*i-50
        sep=np.hypot(x[k]-cx,y[k]-cy)
        lon,lat=geo(cx,cy)
        index=np.flatnonzero(k)
        best=index[sep.argmin()]
        est_h=t[i,j]
        obs_h=np.median(h[k])
        est_b=model[i,j]
        obs_b=np.median(measured[k])
        obs_delta=np.median(surf[k]+geoid[k])-s[i,j]
        row=dict(glacier=glacier,id=key,row=i,col=j,lon=round(lon,7),lat=round(lat,7),n=int(k.sum()),nearest_m=fmt(sep.min()),
                 nearest_line=int(indices[best])+2,nearest_h=fmt(h[best]),nearest_b=fmt(measured[best]),nearest_tagged_point_m=fmt(min(dist[k])),
                 radar_h=fmt(obs_h),model_h=fmt(est_h),model_minus_radar_h=fmt(est_h-obs_h),
                 radar_b=fmt(obs_b),model_b=fmt(est_b),radar_minus_model_b=fmt(obs_b-est_b),gpr_minus_model_s=fmt(obs_delta),
                 min_rad_b=fmt(min(measured[k])),max_rad_b=fmt(max(measured[k])),min_rad_h=fmt(min(h[k])),max_rad_h=fmt(max(h[k])))
        for r in (1,2,5):
            ns=np.s_[i-r:i+r+1,j-r:j+r+1]
            m=2*r+1
            inside=i>=r and j>=r and t[ns].shape==(m,m) and (t[ns]>0).all() and np.isfinite(model[ns]+e[ns]).all()
            row[f'valid_{m}']=int(inside)
            row[f'floor_b_{m}']=fmt(min(measured[k]-u[k])-np.max(model[ns]+e[ns])) if inside else ''
            row[f'floor_h_{m}']=fmt(np.min(t[ns]-e[ns])-max(h[k]+u[k])) if inside else ''
        rows.append(row)
    return rows

def main():
    path=HERE/'survey.csv.gz'
    glacier=np.char.strip(np.loadtxt(path,skiprows=1,delimiter=',',usecols=2,dtype=str,encoding='utf-8-sig'))
    values=np.loadtxt(path,skiprows=1,delimiter=',',usecols=(0,1,4,6,7,8,9),encoding='utf-8-sig')
    assert set(glacier)==set(KEYS)
    summary=[];full=[]
    for name in KEYS:
        idx=np.flatnonzero(glacier==name)
        rows=measure(name,values[idx],idx)
        full.extend(rows)
        for level in ('all','core','strict'):
            keep=rows if level=='all' else [r for r in rows if r['n']>=20 and r['valid_3']]
            if level=='strict':keep=[r for r in keep if r['valid_5'] and r['nearest_m']<=25 and r['nearest_tagged_point_m']>1000]
            def median(key):return fmt(np.median([r[key] for r in keep]))
            line=dict(glacier=name,subset=level,source_picks=len(idx),matched_picks=sum(r['n'] for r in keep),cells=len(keep),
                      median_h_gap=median('model_minus_radar_h'),median_b_gap=median('radar_minus_model_b'),
                      above100=sum(r['radar_minus_model_b']>100 for r in keep),
                      below_neg100=sum(r['radar_minus_model_b']< -100 for r in keep),
                      floor_b_3_over100=sum(r['floor_b_3']>100 for r in keep) if level!='all' else '',
                      floor_b_5_over100=sum(r['floor_b_5']>100 for r in keep) if level=='strict' else '')
            summary.append(line)
    save('flight.csv',full)
    save('summary.csv',summary)
if __name__=='__main__':main()
