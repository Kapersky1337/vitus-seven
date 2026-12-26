"""Fetch *only* the study windows for the matched 20:58 UTC passes."""
from acquire import scenes,obtain,read,ROOT
import numpy as np

dates=['20240921','20250901','20260911','20250708','20250728','20260901']
ids={i[9:17]:i for i,v in scenes.items() if i[9:17] in dates and v['date'][11:16]=='20:58'}
assert len(ids)==len(dates)
if __name__=='__main__':
    obtain([(ids[d],b) for b in 'gn' for d in dates])
    print('data ready')
