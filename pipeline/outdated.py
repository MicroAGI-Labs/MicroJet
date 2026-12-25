"""removes the baked files in SKY_OUT that use data from outside the Swiss surveys, so that bake_all.py makes them again"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from bake import *
assert OUT.endswith('world_new'); H=have()['dtm2']; T=tsize(7); n=0
for x in range(64,128):
    for y in range(128,192):
        e0,n0=tile_origin(7,x,y); k=[(e,m) for e in range(int((e0-128)//1000),int((e0+T+128)//1000)+1) for m in range(int((n0-128)//1000),int((n0+T+128)//1000)+1)]
        if all(q in H for q in k): continue
        n+=1
        for p in(f'{OUT}/pak/b7_{x}_{y}.pak',f'{OUT}/pak/b7_{x}_{y}.pak.idx.npy',f'{OUT}/mos/{x}_{y}.npz'):
            if os.path.exists(p): os.remove(p)
for p in glob.glob(OUT+'/pak/a5_*')+glob.glob(OUT+'/pak/upper.pak*')+[OUT+'/index.bin']:
    if os.path.exists(p): os.remove(p)
print('blocks to make',n,flush=True)
