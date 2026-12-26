"""An independent graph check of minimum northward water crossings, including a witness path."""
from collections import deque
from neck import *

def witness(wet):
    h,w=wet.shape
    distance=np.full((h,w),h*w,dtype=np.int32)
    parent={}
    distance[SEED]=0
    queue=deque([SEED])
    done=set()
    while queue:
        cell=queue.popleft()
        if cell in done:continue
        done.add(cell)
        r,c=cell
        if r==0:
            path=[cell]
            while path[-1]!=SEED:path.append(parent[path[-1]])
            crossing=[(rr,cc) for rr,cc in path if wet[rr,cc]]
            assert len(crossing)==distance[cell]
            return crossing
        for dr in (-1,0,1):
            for dc in (-1,0,1):
                new=r+dr,c+dc
                if new in done or not(0<=new[0]<h and 0<=new[1]<w):continue
                cost=distance[cell]+int(wet[new])
                if cost<distance[new]:
                    distance[new]=cost
                    parent[new]=cell
                    (queue.append if wet[new] else queue.appendleft)(new)
    raise ValueError('No route')

def verify():
    with (ROOT/'neck.csv').open() as f,np.load(ROOT/'wet.npz') as archive:
        rows=[]
        for row in csv.DictReader(f):
            i=row['scene']
            c=archive[i]
            w=(c%16==6)&(c//16<=2)
            if w[SEED]:assert not row['breach_450']; continue
            path=witness(w)
            assert len(path)==int(row['breach_450'])
            for r,col in path:w[r,col]=False
            assert breach(w)==0
            rows.append(dict(date=row['date'],n=len(path),row_col=' '.join(f'{r}_{col}' for r,col in path)))
    save('witness.csv',rows)
    print(len(rows),'paths verified')
if __name__=='__main__':verify()
