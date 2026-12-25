# finds bay lining, structure and gear parts of the fuselage and wing that come out of the skin (gear down)
import os,sys
t=sys.argv[1]; os.environ['AC_TYPE']=t; H='aircraft/common/airbus/model'; os.chdir(H); sys.path[:0]=['.','../../../a350-900/model/src']
import numpy as np, geom; geom.Q=.5; from geom import *
import check, gear, ty
sc=Scene(); gear.build_main(sc,1); gear.build_nose(sc) if hasattr(gear,'build_nose') else None
if ty.CB_F: gear.build_centre(sc)
if ty.A380: gear.build_body(sc,1)
for n in ('Fuselage','WingR'):
    for k,ms in sc.nodes.get(n,{}).items():
        m=join([a for a,_ in ms]); a,b,c=(m.P[m.F[:,i]] for i in range(3)); u,v=np.meshgrid(np.linspace(0,1,9),np.linspace(0,1,9)); kk=(u+v)<=1.0001; u,v=u[kk],v[kk]; m.P=np.concatenate([a+(b-a)*i+(c-a)*j for i,j in zip(u,v)]); o=check.outside(m.P)
        # ground side openings do not count: only points above the lower quarter of the body
        i=np.argsort(-o)[:400]
        if o[i[0]]>.004:
            Q=m.P[o>.004]; [print('   ',np.round(m.P[j],2),round(float(o[j]),3)) for j in i[:240:24]]; print(t,n,k,'out by',round(float(o[i[0]]),3),'at',np.round(m.P[i[0]],2),'n',int((o>.004).sum()),'x',np.round([Q[:,0].min(),Q[:,0].max()],1),'y',np.round([Q[:,1].min(),Q[:,1].max()],1),'z',np.round([Q[:,2].min(),Q[:,2].max()],1))
