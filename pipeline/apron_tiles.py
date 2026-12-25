"""removes the baked files of SKY_OUT that show an apron cleaned by clean_aprons.py, so that bake_all.py makes them again:  apron_tiles.py ICAO..."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from bake import *; import clean_aprons as C
F=set()
for a in sys.argv[1:]:
    o,P,c,(H,W)=C.data(a); ys,xs=np.nonzero(cv2.resize(P[0],(W//40,H//40),interpolation=cv2.INTER_AREA)>8); E=o[0]+(xs+.5)*8; N=o[1]+(H//40-ys-.5)*8
    for dx in(-130,0,130):
        for dy in(-130,0,130):
            for k,L in(('b7',7),('f5',5)):
                T=tsize(L); q=np.unique(np.stack([(E+dx-OE)//T,(N+dy-ON)//T],1).astype(int),axis=0); F|={f'{OUT}/pak/{k}_{x}_{y}.pak' for x,y in q}
for f in sorted(F):
    for p in(f,f+'.idx.npy',f.replace('/pak/b7_','/mos/').replace('.pak','.npz') if '/b7_' in f else ''):
        if p and os.path.exists(p): print('remove',os.path.relpath(p,OUT)); os.remove(p)
