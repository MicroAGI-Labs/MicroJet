"""Paint schemes of the Boeing types: the baking code of the A350 generator (livery.py there) on the shapes of this type.  Schemes: liveries/<name>.py, same interface as for the other types.
to_art()/inv() convert to and from "art coordinates", the metres of the A350 fin and rear body, so that one tail design fits every type."""
import os, sys, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[p for p in (HERE,) if p not in sys.path]
import kit, textures as TX, ty, wing as W, tail as T, engine as E, fuselage as fus
def _nac(w,h,Texels,_up,_cent):
    m=1024; X,TH=np.meshgrid(-.1+(E.XE+.25)*_cent(0,m),2*np.pi*_cent(0,m)); r=E.rout(np.clip(X,.02,E.XE),TH); return Texels(*[_up(np.asarray(v,np.float32),w,h) for v in (X,r*np.sin(TH),r*np.cos(TH))],th=_up(TH.astype(np.float32),w,h))
E.nac_texels=_nac; B=kit.a350('livery'); mix,edge,noise,bake,Texels=B.mix,B.edge,B.noise,B.bake,B.Texels; sys.path.insert(0,os.path.join(HERE,'liveries'))
KF=(T.V1-T.ZF)/8.55; XF=float(T.vle(T.ZF+.36*(T.V1-T.ZF)))-.36*8.55*KF*.86; XT=float(W.le(W.YT)+.5*(W.te(W.YT)-W.le(W.YT)))                        # the dorsal fin is left out: line of the leading edge carried on down to the crown
art=lambda X,Z: (54.52+(X-XF)/KF,2.95+(Z-T.ZF)/KF); inv=lambda x,z: (XF+(x-54.52)*KF,T.ZF+(z-2.95)*KF)
NAME=ty.TYPENAME
if __name__=='__main__': import livery; livery.bake(sys.argv[1],sys.argv[2:] or ('fuselage','wing','tail','nacelle','decals'))
