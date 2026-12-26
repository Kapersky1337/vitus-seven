"""Cancel a common vertical offset by comparing distances between two depths."""
import csv
import numpy as np
from pyproj import Geod, Transformer
from audit import here, write

def contrast():
    with np.load(here/'survey.npz') as f:
        t={k:f[k] for k in f.files}
    geo=Geod(ellps='WGS84')
    lon,lat=Transformer.from_crs(3413,4326,always_xy=True).transform(t['x'],t['y'])
    ii,jj=np.floor(240*(75-lat)).astype(int),np.floor(240*(60+lon)).astype(int)
    a,b=3298,3392
    def center(i,j):
        return ((j+.5)/240-60,75-(i+.5)/240)
    def dist(i,j):
        return geo.inv(*center(a,b),*center(i,j))[2]
    with (here/'cells.csv').open() as f:
        cells=[(int(r['i']),int(r['j'])) for r in csv.DictReader(f)
               if float(r['min_water'])>=.90 and int(r['n_years'])>=2]
    assert len(cells)==27
    def bed(i,j,radius=0):
        y,x=i-3276,j-3180
        return -t['bed'][y-radius:y+radius+1,x-radius:x+radius+1].astype('float64')
    def indices(i,j,y):
        return np.flatnonzero((ii==i)&(jj==j)&(t['year']==y))
    def nearest_pair(i,j):
        x,z=indices(i,j,2022),indices(i,j,2024)
        if not len(x) or not len(z):
            return None
        u,v=np.meshgrid(x,z)
        u,v=u.ravel(),v.ravel()
        d=geo.inv(lon[u],lat[u],lon[v],lat[v])[2]
        idx=d.argmin()
        return d[idx],-t['depth'][u[idx]],-t['depth'][v[idx]]
    out=[]
    for i,j in sorted(cells,key=lambda p:dist(*p)):
        row=dict(i=i,j=j,distance_m=round(dist(i,j),2),grid_depth_m=round(bed(i,j).item(),3))
        pair=nearest_pair(i,j)
        if pair is None:continue
        delta=bed(i,j).item()-bed(a,b).item()
        row.update(grid_change_m=round(delta,3),pair_separation_m=round(pair[0],2))
        refpair=nearest_pair(a,b)
        for idx,y in enumerate([2022,2024],1):
            q=-t['depth'][indices(i,j,y)]
            ref=-t['depth'][indices(a,b,y)]
            observed=np.median(q)-np.median(ref)
            row.update({f'n_{y}':len(q),f'depth_{y}_m':np.median(q),f'change_{y}_m':observed,
                        f'excess_{y}_m':round(delta-observed,3),
                        f'excess_pair_{y}_m':round(delta-(pair[idx]-refpair[idx]),3)})
            for r in (0,1,2):
                # Worst case for a positive change by allowing both endpoints to move.
                least=bed(i,j,r).min()-bed(a,b,r).max()-(q.max()-ref.min())
                row[f'lower_{y}_{2*r+1}x{2*r+1}_m']=round(least,3) if (i,j)!=(a,b) else 0.
        out.append(row)
    write('contrast.csv',out)
    local=[r for r in out if r['distance_m']<=2500]
    assert len(local)==6
    print('Matched cells',len(out),'within 2.5 km',len(local))
    print(local[-1])
    return out

if __name__=='__main__':contrast()
