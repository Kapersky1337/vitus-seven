"""Offline audit. One grid cell per row, no independent-vote interpretation of pings."""
import csv
import numpy as np
from pyproj import Transformer
from optical import samples, scenes, here

def write(name,rows):
    with (here/name).open('w',newline='') as file:
        w=csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def audit():
    with np.load(here/'survey.npz') as f:
        t={k:f[k] for k in f.files}
    dep,year=t['depth'],t['year']
    assert len(dep)==34899 and (dep<0).all()
    geo=Transformer.from_crs(3413,4326,always_xy=True)
    lon,lat=geo.transform(t['x'],t['y'])
    i,j=np.floor(240*(75-lat)).astype(int),np.floor(240*(60+lon)).astype(int)
    il,jl=np.floor(240*(75-t['lat'])).astype(int),np.floor(240*(60+t['lon'])).astype(int)
    cells=np.unique(np.stack((i,j),axis=1),axis=0)
    k,r,c=samples(cells)
    with np.load(here/'masks.npz') as q:
        masks={key:q[key] for key in scenes}
    wet={key:np.bincount(k,a==6) for key,a in masks.items()}
    total=np.bincount(k)
    rows,annual=[],[]
    for h,(a,b) in enumerate(cells):
        keep=(i==a)&(j==b)
        years=np.unique(year[keep])
        data=dep[keep]
        cy,cx=a-3276,b-3180
        bed=float(t['bed'][cy,cx])
        source=t['sid'][cy,cx]
        assert source==12 and np.isfinite(bed)
        row=dict(i=a,j=b,center_lat=round(75-(a+.5)/240,7),center_lon=round(-60+(b+.5)/240,7),
                 sid=source,bed_m=round(bed,3),pings=len(data),n_years=len(years),
                 ship_min_m=round(data.min(),3),ship_median_m=round(np.median(data),3),ship_max_m=round(data.max(),3),
                 grid_minus_ship_m=round(bed-np.median(data),3),scl_pixels=total[h],
                 **{'water_'+key.split('_')[2]:int(wet[key][h]) for key in scenes})
        row['min_water']=round(min(wet[key][h] for key in scenes)/total[h],6)
        for size in (1,3,5,7):
            d=size//2
            region=np.s_[cy-d:cy+d+1,cx-d:cx+d+1]
            grid=t['bed'][region].astype('float64')
            assert grid.shape==(size,size) and np.all(np.isfinite(grid)) and (t['sid'][region]==12).all()
            # Most conservative distance between the two observed ranges.
            above=grid.min()-data.max()
            below=grid.max()-data.min()
            gap=above if above>0 else below if below<0 else 0.
            row[f'gap_{size}x{size}_m']=round(gap,3)
        row['changed_if_rounded']=int(np.count_nonzero(keep&((i!=il)|(j!=jl))))
        rows.append(row)
        for y in years:
            z=keep&(year==y)
            annual.append(dict(i=a,j=b,year=y,method='automated' if y==2024 else 'manual',pings=z.sum(),
                               min_m=dep[z].min(),median_m=np.median(dep[z]),max_m=dep[z].max(),
                               mean_lat=round(lat[z].mean(),7),mean_lon=round(lon[z].mean(),7)))
    write('cells.csv',rows);write('annual.csv',annual)
    filters=[]
    for fraction in (0,.8,.9,.95,.99,1):
        for y in (1,2,3):
            sub=[row for row in rows if row['min_water']>=fraction and row['n_years']>=y]
            info=dict(water_fraction=fraction,years_required=y,cells=len(sub),above_zero=sum(r['bed_m']>0 for r in sub),
                      above_50=sum(r['bed_m']>50 for r in sub))
            for size in (1,3,5,7):
                v=[r[f'gap_{size}x{size}_m'] for r in sub]
                for threshold in (50,150,250):
                    info[f'shallower_{threshold}m_{size}x{size}']=sum(x>threshold for x in v)
                    info[f'deeper_{threshold}m_{size}x{size}']=sum(x<-threshold for x in v)
            filters.append(info)
    write('filters.csv',filters)
    assert len(rows)==679 and sum(r['pings'] for r in rows)==34899
    assert len([r for r in rows if r['bed_m']>0])==5
    for lim in (0,.9,1):
        f=[r for r in rows if r['min_water']>=lim]
        print(lim,len(f),sum(r['bed_m']>0 for r in f),sum(r['gap_5x5_m']>150 for r in f))
    print('Changed under rounded lat/lon',sum(r['changed_if_rounded'] for r in rows))
    print('Pass with 2 years, water >=90%, 5x5, gap > 150')
    print([r for r in rows if r['n_years']>=2 and r['min_water']>=.9 and r['gap_5x5_m']>150])
    return rows,annual
if __name__=='__main__':audit()
