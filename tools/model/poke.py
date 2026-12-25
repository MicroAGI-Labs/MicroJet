# finds gear parts that stick out above the upper wing skin (gear down)
import os,sys,re
t=sys.argv[1]; os.environ['AC_TYPE']=t; H='aircraft/common/airbus/model'; os.chdir(H); sys.path[:0]=['.','../../../a350-900/model/src']
import numpy as np, geom; geom.Q=.5; from geom import *
import wing as W, gear
sc=Scene(); gear.build_main(sc,1)
print(t,'nodes',len(sc.order))
def up(x,y):
    return float(np.ravel(W.L.zq(y,x,1.))[0])
for n in sc.order:
    for k,ms in sc.nodes[n].items() if isinstance(sc.nodes,dict) and isinstance(sc.nodes[n],dict) else []:
        m=join([a for a,_ in ms])
        P=m.P; i=P[:,2].argmax(); x,y,z=P[i]
        try: u=up(x,y)
        except Exception as e: u=float('nan')
        d=[]
        for p in P[P[:,2]>np.quantile(P[:,2],.9)]:
            if W.le(p[1])<p[0]<W.te(p[1]): d.append(p[2]-up(p[0],p[1]))
        print(f'  {n:18s} {k:16s} top z {z:6.2f} at x {x:6.2f} y {y:5.2f}  wing top {u:6.2f}  max over skin {max(d) if d else float("nan"):6.2f}')
