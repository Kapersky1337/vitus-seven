"""Read native Sentinel-2 B11 for passes selected by the scene classification layer."""
from select_scenes import *
def pack():
    obtain([(i,'q') for i in scenes])
    rows=create_selection()
    todo=[r['scene'] for r in rows if r['keep']]
    todo.sort(key=lambda k:(k!=REF,abs(20250101-int(k[9:17]))))
    obtain([(id,'s') for id in todo])
    compact={}
    for i in todo:
        assert scenes[i]['adjusted'] and scenes[i]['offset']==-.1
        q,s=read(i,'q'),read(i,'s')
        assert s.shape==q.shape==(300,360)
        levels=np.searchsorted([250,350,450,550,650],s,side='right')
        compact[i]=(q+16*levels).astype('uint8')
    np.savez_compressed(ROOT/'wet.npz',**compact)
    print('Packed',len(todo),'scenes')
if __name__=='__main__':pack()
