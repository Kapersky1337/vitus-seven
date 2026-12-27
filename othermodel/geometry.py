"""Compare sonar depths and thicknesses without using a surface height or geoid."""
from statistics import median
from compare import HERE, WORLD, read, write, key

grids = {key(row): row for row in read(HERE / 'inputs.csv')}
ice = {key(row): row for row in read(WORLD / 'cells.csv')}
rows = []
for r in read(WORLD / 'sonar/depth.csv'):
    k = key(r)
    grid = grids[k]
    if not grid['far_ice_m']:
        continue
    base = ice[k]
    depth = float(r['survey_median_m'])
    low = float(r['survey_min_m']) * 0.963
    ib = float(base['ice'])
    unc = float(base['ice_unc'])
    far = float(grid['far_ice_m'])
    mil = float(grid['mil_thickness_mean_m']) if grid['mil_thickness_mean_m'] else None
    assert ib > 0 and far > 0 and unc >= 0
    assert (mil is not None) == (int(grid['mil_count']) == 4)
    two = depth - max(ib, far)
    three = depth - max(ib, far, mil) if mil is not None else None
    stress = low - max(ib + unc, far, mil) if mil is not None else None
    rows.append(dict(site='Upsala' if k[0].endswith('00172') else 'Viedma',
                     row=k[1], col=k[2], n=int(r['n']), sonar=depth,
                     minimum=float(r['survey_min_m']), iceboost=ib,
                     uncertainty=unc, farinotti=far, millan=mil if mil is not None else '',
                     gap2=round(two, 6), gap3=round(three, 6) if three is not None else '',
                     stress=round(stress, 6) if stress is not None else ''))
write('geometry.csv', rows)
assert len(rows) == 475
deep = [r for r in rows if r['sonar'] >= 500]
assert len(deep) == 121 and min(r['gap2'] for r in deep) > 86
assert sum(r['gap3'] > 0 for r in deep) == 115
assert sum(r['stress'] > 25 for r in deep) == 86
full = [r for r in rows if r['millan'] != '']
assert len(full) == 472 and sum(r['gap3'] > 0 for r in full) == 218
for cohort in [rows, deep]:
    for test in ['gap2', 'gap3', 'stress']:
        values = [r[test] for r in cohort if r[test] != '']
        print(len(cohort), test, len(values), min(values), median(values), max(values),
              [sum(v > m for v in values) for m in (0, 25, 50, 100, 200)])
