"""Paint schemes of the family: the baking code of the A350 generator (livery.py there) on the shapes of this type.  Schemes: liveries/<name>.py, same interface as the A350 ones.
art()/inv() convert to and from "art coordinates", the metres of the A350 fin and rear body, so that one tail design fits every type."""
import os, sys, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'../../../a350-900/model/src')]
import textures as TX, ty, wing as W, tail as T, engine as E, fuselage as fus; from details import load350
def _nac(w,h,Texels,_up,_cent):
    m=1024; X,TH=np.meshgrid(-.1+(E.XE+.25)*_cent(0,m),2*np.pi*_cent(0,m)); X_=np.clip(X,0,E.XE); a=E._xs(E.XH,TH); q=np.sqrt(np.clip((X_-a)/(E.XE-a),0,1)); r=E._bl(E._O,q,TH); return Texels(*[_up(v.astype(np.float32),w,h) for v in (X,r*np.sin(TH),r*np.cos(TH))],th=_up(TH.astype(np.float32),w,h))
E.nac_texels=_nac; B=load350('livery'); mix,edge,noise,bake,Texels=B.mix,B.edge,B.noise,B.bake,B.Texels; sys.path.insert(0,os.path.join(HERE,'liveries'))
KF=(T.V1-T.ZF)/8.55; XF=float(T.vle(T.ZF+.05*KF)); XT=float(W.le(W.YT)+.5*(W.te(W.YT)-W.le(W.YT)))
art=lambda X,Z: (54.52+(X-XF)/KF,2.95+(Z-T.ZF)/KF); inv=lambda x,z: (XF+(x-54.52)*KF,T.ZF+(z-2.95)*KF)
_t=('a330-200','a330-300','a330-800','a330-900','a340-200','a340-300','a340-500','a340-600','a380-800')
NAME=dict(zip(_t,('A330-200','A330-300','A330-800neo','A330-900neo','A340-200','A340-300','A340-500','A340-600','A380-800')))[ty.T]
if __name__=='__main__': import livery; livery.bake(sys.argv[1],sys.argv[2:] or ('fuselage','wing','tail','nacelle','decals'))
