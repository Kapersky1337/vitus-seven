"""Offline comparison. Substitution changes one component at a time and never treats estimates as field data."""
import csv
from pathlib import Path
root=Path(__file__).resolve().parent
with (root/'samples.csv').open() as fp:inputs=list(csv.DictReader(fp))
assert len({r['id'] for r in inputs})==len(inputs)==36
variants=['iceboost','f_thick']+(['millan'] if 'millan_m' in inputs[0] else [])
def fmt(n):return round(n,3)
rows=[]
for r in inputs:
    laser=float(r['laser_m'])
    bed=float(r['bed_m'])
    modeled=float(r['tober_m'])
    surface=bed+modeled
    needed=surface-laser
    row=dict(id=r['id'],laser_m=laser,bed_m=fmt(bed),surface_m=fmt(surface),thickness_m=fmt(modeled),minimum_for_zero_depth_m=fmt(needed),original_m=fmt(bed-laser))
    for name in variants:
        given=r[name+'_m']
        row['swap_'+name+'_m']=fmt(needed-float(given)) if given else ''
    if r['iceboost_m']:
        difference=float(r['iceboost_surface_m'])-surface
        row.update(iceboost_surface_change_m=fmt(difference),iceboost_thickness_change_m=fmt(float(r['iceboost_m'])-modeled),
                   iceboost_native_m=fmt(float(r['iceboost_surface_m'])-float(r['iceboost_m'])-laser))
    else:
        row.update(iceboost_surface_change_m='',iceboost_thickness_change_m='',iceboost_native_m='')
    rows.append(row)
assert sum(r['original_m']>50 for r in rows)==8
with (root/'results.csv').open('w',newline='') as f:
    out=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
    out.writeheader();out.writerows(rows)
print('Tested, above laser, more than 50 m above, by method')
for label in ('original_m',*['swap_'+k+'_m' for k in variants],'iceboost_native_m'):
    v=[r[label] for r in rows if r[label]!='']
    print(label,len(v),sum(x>0 for x in v),sum(x>50 for x in v))
for r in rows:
    if r['original_m']>50:
        print(r['id'],*[r[k] for k in ('original_m','iceboost_native_m','swap_f_thick_m','iceboost_surface_change_m','iceboost_thickness_change_m')])
paired=[r for r in rows if all(r['swap_'+k+'_m']!='' for k in variants)]
assert len(paired)==32
for label in ('original_m',*['swap_'+k+'_m' for k in variants],'iceboost_native_m'):
    print('Matched',label,len(paired),sum(r[label]>0 for r in paired),sum(r[label]>50 for r in paired))
