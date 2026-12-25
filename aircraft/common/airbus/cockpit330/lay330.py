"""A330 / A340 flight deck: which aircraft is built (VARIANT=a330 | a340), key dimensions (aircraft frame, metres) and the reuse of the A350 cockpit kit.
Import this module first: it puts the A350 generator (ck, shell, furnish ...) and the nose of this family (ty, fuselage) on the path."""
import os,sys
VARIANT=os.environ.get('VARIANT','a330'); assert VARIANT in('a330','a340'),VARIANT
TYPE={'a330':'a330-300','a340':'a340-300'}[VARIANT]; NE=4 if VARIANT=='a340' else 2; os.environ['AC_TYPE']=TYPE
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,'../../../..')); A350=os.path.join(ROOT,'aircraft/a350-900/cockpit/src')
sys.path.insert(0,A350)
import ck,geom as _gm,numpy as _np
_gn0=_gm.grid_normals
def _grid_normals(P,cu=False,cv=False):
    """normals of a grid; where the rows are unevenly spaced around a bend the difference formula can point to the wrong side: those take the mean of the faces around them"""
    n=_gn0(P,cu,cv); Q=_np.concatenate([P,P[:1]],0) if cu else P; Q=_np.concatenate([Q,Q[:,:1]],1) if cv else Q; f=_np.cross(Q[1:,1:]-Q[:-1,:-1],Q[:-1,1:]-Q[1:,:-1]); w=_np.zeros(Q.shape)
    for a in(slice(None,-1),slice(1,None)):
        for b in(slice(None,-1),slice(1,None)): w[a,b]+=f
    if cu: w[0]+=w[-1]; w=w[:-1]
    if cv: w[:,0]+=w[:,-1]; w=w[:,:-1]
    if not cu and _np.abs(P[0]-P[-1]).max()<1e-7: w[0]+=w[-1]; w[-1]=w[0]
    if not cv and _np.abs(P[:,0]-P[:,-1]).max()<1e-7: w[:,0]+=w[:,-1]; w[:,-1]=w[:,0]
    L=_np.linalg.norm(w,axis=2,keepdims=True); w=w/(L+1e-30); k=((w*n).sum(2)<.92)&(L[...,0]>1e-12); n=n.copy(); n[k]=w[k]; return n
_gm.grid_normals=_grid_normals
ck.PAN=0x71879A; ck.PAN_D=0x5C7184                                          # Airbus blue-grey of the A330/A340 panels
sys.path.insert(0,os.path.join(ROOT,'aircraft/common/airbus/model'))
import fuselage as fu; assert 'common' in fu.__file__
from ck import *
from contextlib import contextmanager
S,C=lambda d: float(np.sin(np.radians(d))),lambda d: float(np.cos(np.radians(d)))
EYE=np.array([2.30,-.53,1.05]); SEAT_Y=.53; FLOOR=-.20; REAR=3.88
D350=np.array([-.74,0.,.16])                                                # A350 eye point -> this eye point: whatever is bought from the A350 kit is moved by this
TILT=17.; MP_TOP=(1.600,.705)                                               # main instrument panel: tilt from the vertical, upper edge
FCU_TILT=12.; FCU_TOP=(1.685,.812); FCU_H=82.; FCU_W=293.; EFIS_W=151.      # glareshield control panels (their upper edge hides the view below 20 deg)
PED_TILT=5.; PED_O=(1.735,-.2715,.325); PED_W=543.; PED_H=930.; PED_V=np.array([C(PED_TILT),0,-S(PED_TILT)])
OVH_W=651.; OVH_H=1225.; OVH_TILT=23.4; OVH_F=(2.045,1.292); OVH_V=np.array([-C(OVH_TILT),0,-S(OVH_TILT)]); OVH_O=(OVH_F[0]-OVH_V[0]*OVH_H*.001,-OVH_W/2000,OVH_F[1]-OVH_V[2]*OVH_H*.001)
class P3(Panel):
    """control panel in the A330 colour"""
    def __init__(s,name,o,u,v,w,h,ppmm=6.,**k): k.setdefault('bg',ck.PAN); super().__init__(name,o,u,v,w,h,ppmm,**k)
@contextmanager
def moved(D=D350):
    """everything added to the scene inside this block is built with A350 coordinates and shifted by D"""
    n0={(n,m):len(l) for n,d in sc.nodes.items() for m,l in d.items()}; a0=len(anims); yield
    for n,d in sc.nodes.items():
        for m,l in d.items():
            for i in range(n0.get((n,m),0),len(l)): g,fx=l[i]; q=g.copy(); q.P=q.P+D; l[i]=(q,fx)
    for a in anims[a0:]:
        if 'pivot' in a: a['pivot']=[round(float(v+w),5) for v,w in zip(a['pivot'],D)]
O=lambda n: f'controls/ovhd/{n}'
OFF=lambda pr: ('b','OFF','WHITE',pr,.5,2)
FLT=lambda pr: ('t','FAULT','AMBER',pr,.5,2)
def disc(p,x,y,w,h,z=.0,screws=True):
    """blank cover plate"""
    p.module(x-w/2,y-h/2,w,h,screws,z=z)
