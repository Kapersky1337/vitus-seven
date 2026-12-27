"""Offline replay in a temporary copy. Does not rewrite the source tree."""
import csv
import os
from pathlib import Path
from statistics import median
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parent
if not __debug__: raise RuntimeError('Assertions must be enabled')
def read(path):
    with path.open(encoding='utf8') as f:return list(csv.DictReader(f))

def replay(folder):
    def table(path):return read(folder/(path+'.csv'))
    def run(path):
        f=folder/(path+'.py')
        print('Rebuilding',path,flush=True)
        proc=subprocess.run([sys.executable,f.name],cwd=f.parent,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        if proc.returncode:raise RuntimeError(proc.stdout[-2500:])
    for task in ('crossing/compare','crossing/cells','cause/registration','cause/profiles','cause/datum',
                 'cause/counterfactual','cause/omit','triangulate/check','repeat/compare','worldtest/replay','worldtest/compare',
                 'worldtest/sonar/depth','worldtest/sonar/center','viedma/profile','viedma/outline',
                 'polar/audit','polar/contrast','polar/surface','blind/check',
                 'othermodel/compare','othermodel/stress','othermodel/geometry','distance/depth500','helicopter/flight',
                 'helicopter/relief','atlas/prepare'):
        run(task)
    original=table('triangulate/results')
    alt={f"R{v['row']}C{v['col']}":float(v['gap_m']) for v in table('blind/alaska') if int(v['selected'])}
    assert len(alt)==len(original)==36
    assert all(abs(float(v['original_m'])-alt[v['id']])<.0011 for v in original)
    assert sum(x>50 for x in alt.values())==8 and abs(alt['R38C27']-85.215)<.001
    assert len(table('repeat/matches'))==12
    for grid,n,k in [('native',36,8),('node',33,7)]:
        a=[r for r in table('cause/cells') if r['grid']==grid]
        assert len({r['id'] for r in a})==n
        assert len({r['id'] for r in a if float(r['gap_m'])>50})==k
    assert float(next(r for r in table('cause/alignment') if r['rule']=='node')['p100_abs_m'])<.00003
    trials=table('cause/sensitivity')
    assert len(trials)==80 and max(abs(float(v['distant_drop_m'])) for v in trials)<.91
    assert abs(median(float(v['peak_drop_m']) for v in trials)-85.047)<.001
    assert max(float(v['peak_after_m']) for v in trials)<13.336
    subsets=table('cause/subsets')
    assert len(subsets)==2560
    assert [sum(int(v['removed'])==n and float(v['after_m'])<13.336 for v in subsets) for n in range(6)]==[0,0,0,5,61,80]
    sweep=table('cause/deletion')
    assert len(sweep)==240 and max(float(v['omit5_peak_m']) for v in sweep)<5.37
    assert max(abs(float(v['all_peak_m'])-float(v['next5_peak_m'])) for v in sweep)<4.21
    world=table('worldtest/summary')
    def counts(key):return sum(int(v[key] or 0) for v in world)
    assert len(world)==20 and (counts('eligible'),counts('gt50'),counts('interior3x3'),counts('interior3x3_gt50'))==(6292,9,3771,0)
    vs=table('viedma/pairs')
    for year in ['2022','2026']:
        compare=table('blind/viedma_'+year)
        for r in compare:
            m=next(v for v in vs if v['id']==f"R{r['row']}C{r['col']}" and r['beam']==v['day']+'-'+v['beam'])
            assert abs(float(m['gap_m'])-float(r['gap_m']))<.0001
    assert not any(int(v['n'])>=100 and float(v['p10_p90_m'])<=.5 and float(v['gap_m'] or 0)>50 for v in vs)
    depths=table('worldtest/sonar/depth')
    assert len(depths)==488
    s=next(v for v in depths if v['id'].endswith('05076') and v['row']=='518' and v['col']=='345')
    assert int(s['n'])==13 and float(s['stress_m'])==319.44 and float(s['survey_minus_model_m'])==450.427
    assert float(table('worldtest/sonar/neighbourhood')[-1]['stress_gap_m'])==305.48
    p=next(v for v in table('polar/contrast') if v['i']=='3303' and v['j']=='3390')
    assert [float(p[k]) for k in ('grid_change_m','change_2022_m','change_2024_m')]==[302.346,21,21.5]
    comparison=table('atlas/comparison')
    assert len(comparison)==475 and sum(int(v['n']) for v in comparison)==11316
    assert all(float(v['far'])<500 and float(v['ice'])<500 for v in comparison)
    assert sum(float(v['sonar'])>=500 for v in comparison)==121
    assert sum(float(v['max'])>=500 for v in comparison)==146
    assert sum(float(v['min'])>=500 for v in comparison)==103
    track=[v for v in table('distance/sequences') if v['site']=='Upsala']
    assert [int(v['line']) for v in track]==list(range(7521,8499))
    assert min(float(v['sonar_m']) for v in track)==501.06
    cells={(v['row'],v['col']):v for v in comparison if v['site']=='Upsala'}
    pairs={(v['row'],v['col']) for v in track}
    assert len(pairs)==27 and pairs<=set(cells)
    assert max(float(cells[k]['far']) for k in pairs)<210
    assert max(float(cells[k]['ice']) for k in pairs)<409
    geometry=table('othermodel/geometry')
    assert len(geometry)==475 and sum(float(v['gap2'])>0 for v in geometry)==302
    deep=[v for v in geometry if float(v['sonar'])>=500]
    assert len(deep)==121 and all(float(v['gap2'])>86 for v in deep)
    assert sum(float(v['gap3'])>0 for v in deep)==115
    assert {v['site'] for v in deep if float(v['gap3'])<=0}=={'Upsala'}
    assert sum(float(v['stress'])>25 for v in deep)==86
    checks=[v for v in table('othermodel/stress') if v['interior3x3']=='1' and v['both_miss_3']!='']
    assert len(checks)==324 and sum(int(v['both_miss_3']) for v in checks)==70
    assert sum(float(v['survey_lower_m'])>500 and max(float(v['iceboost_3_m']),float(v['farinotti_3_m']))+25<500 for v in checks)==57
    assert abs(float(next(v for v in table('helicopter/contrast') if float(v['water_reference_m'])==250)['span_gap_m'])-791.758)<.002
    assert len(table('helicopter/flight'))==2717
    print('PASS • Alaska, global screen, Greenland, two-model sonar comparison and helicopter test')

if __name__=='__main__':
    os.environ['PROJ_NETWORK']='OFF'
    with TemporaryDirectory() as tmp:
        runroot=Path(tmp)/'study'
        shutil.copytree(ROOT,runroot,ignore=shutil.ignore_patterns('.git','__pycache__','.venv','venv','node_modules'))
        replay(runroot)
