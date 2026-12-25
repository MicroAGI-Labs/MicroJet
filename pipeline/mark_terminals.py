"""Marks the buildings of airports in <world>/bld/*.bin: kind bit 8 = near the stands, bit 16 = terminal (taxi.json "term"). The facade shader draws them as glass, cladding and halls instead of flats. Repeatable."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from bake import *; import shapely, json
from bake_buildings import DT
def main(w):
    A=json.load(open(w+'/taxi.json')); T=tsize(5); n=0
    for ap,a in A.items():
        te=shapely.union_all([shapely.make_valid(shapely.Polygon(t)) for t in a['term'] if len(t)>2]).buffer(4) if a['term'] else shapely.Polygon()
        nd=np.array([[a['nodes'][k][0],a['nodes'][k][1]] for e in a['edges'] for k in e[:2]],float) if a['edges'] else np.zeros((0,2))
        st=np.array([[s['e'],s['n']] for s in a['stands']],float).reshape(-1,2)
        ar=shapely.union_all([te.buffer(25)]+([shapely.union_all(shapely.points(st)).buffer(150)] if len(st) else []))
        if ar.is_empty: continue
        shapely.prepare(te); shapely.prepare(ar); b=ar.bounds
        for x in range(int((b[0]-OE)//T),int((b[2]-OE)//T)+1):
            for y in range(int((b[1]-ON)//T),int((b[3]-ON)//T)+1):
                p=f'{w}/bld/{x}_{y}.bin'
                if not os.path.exists(p): continue
                d=open(p,'rb').read(); h=d[:32]; c=struct.unpack('<4sI2d2f',h); v=np.frombuffer(d[32:],DT).copy(); X=v['x']/32.+c[2]; Y=v['y']/32.+c[3]; k=v['kind']&~np.array(24,v['kind'].dtype)
                # a building = the vertices with the same seed next to each other in the file
                i=np.concatenate([[0],np.nonzero(np.diff(v['seed'].astype(np.int64)))[0]+1,[len(v)]]); r=np.diff(i); cx=np.add.reduceat(X,i[:-1])/r; cy=np.add.reduceat(Y,i[:-1])/r
                m=np.where(shapely.contains_xy(ar,cx,cy),8,0)|np.where(shapely.contains_xy(te,cx,cy),24,0); v['kind']=k|np.repeat(m,r).astype(k.dtype); n+=int((m>0).sum())
                with open(p+'.t','wb') as f: f.write(h); f.write(v.tobytes())
                os.replace(p+'.t',p)
        print(ap,n,flush=True)
if __name__=='__main__':
    for w in sys.argv[1:]: main(w)
