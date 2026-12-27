"""A deliberately one-sided test. The two reported uncertainty products differ."""
from pathlib import Path
import sys
import json
import numpy as np
from compare import HERE,WORLD,read,write,key

base=Path(sys.argv[1]) if len(sys.argv)>1 else WORLD
adj={key(r):r for r in read(HERE/'adjacent.csv')}
survey={key(r):r for r in read(base/'sonar/depth.csv')}
sites={v['id']:v for v in json.loads((base/'sites.json').read_text())}
rows=[]
for rid in sorted(set(v[0] for v in survey),reverse=True):
    area=sites[rid]
    ri,cj=area['native_origin_rc']
    with np.load(base/'tiles'/(rid+'.npz')) as f:
        w,n,t,e=[f[k].astype(float) for k in ('w','n','t','e')]
        ice=np.where(t>0,area['water_m']-w+n+t+e,np.nan)
    for loc,r in survey.items():
        if loc[0]!=rid:continue
        low=float(r['survey_min_m'])*.963
        out=dict(id=rid,row=r['row'],col=r['col'],interior3x3=r['interior3x3'],survey_lower_m=round(low,3))
        i,j=loc[1]-ri,loc[2]-cj
        for k in [1,2]:
            side=2*k+1
            window=ice[i-k:i+k+1,j-k:j+k+1]
            full=window.size==side**2 and np.isfinite(window).all()
            far=adj[loc][f'far_max_{side}_m']
            high_ice=float(window.max())+10 if full else None
            high_far=float(far)+10 if far else None
            out[f'iceboost_{side}_m']=round(high_ice,3) if full else ''
            out[f'farinotti_{side}_m']=round(high_far,3) if far else ''
            out[f'both_miss_{side}']=int(low>500 and max(high_far,high_ice)<500) if full and far else ''
        rows.append(out)
write('stress.csv',rows)
for side in [3,5]:
    for rid in ['05076','00172','']:
        full=[r for r in rows if r['id'].endswith(rid) and r[f'both_miss_{side}']!='' and int(r['interior3x3'])]
        print(side,rid,len(full),sum(v['survey_lower_m']>500 for v in full),sum(v[f'both_miss_{side}'] for v in full))
