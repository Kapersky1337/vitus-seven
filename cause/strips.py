"""Sample fixed grid locations and candidate edge points on the study's ArcticDEM strips."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
BASE=HERE.parent if len(sys.argv)==1 else Path(sys.argv[1]).resolve()
sys.path.insert(0,str(BASE/'history'))
import history
# Frozen before looking at stereophotogrammetry at these positions.
history.POINTS={
    'R36C26': (-143.355117,60.192147),
    'R38C27': (-143.353909,60.190239),
    'R40C32': (-143.345556,60.187759),
    'edge1033':(-143.3453014527108, 60.18651306166449),
    'edge1034':(-143.3525130859948,60.18921528665134),
    'edge1035':(-143.3578909387396,60.1899143263873)
}
history.xy=[history.project.transform(*p) for p in history.POINTS.values()]
history.ROOT=HERE
