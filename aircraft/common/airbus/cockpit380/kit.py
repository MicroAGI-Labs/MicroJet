"""A380 flight deck: paths, dimensions and the construction kit of the A350 deck (aircraft/a350-900/cockpit/src, never changed from here).
The A350 deck was derived from this one: sidesticks, pedals, seats, window frames and compass come from its modules, moved by SHIFT and seated in the A380's nose (family model, AC_TYPE=a380-800)."""
import sys,os,importlib.util
HERE=os.path.dirname(os.path.abspath(__file__)); AIR=os.path.abspath(HERE+'/../../..'); SRC350=AIR+'/a350-900/cockpit/src'; OUT=AIR+'/a380-800'
os.environ['AC_TYPE']='a380-800'; sys.dont_write_bytecode=True
sys.path[:0]=[HERE,AIR+'/common/airbus/model',AIR+'/a350-900/model/src']
import ty,fuselage as fu                                                                  # the A380's; must be loaded before ck, which puts the A350 model folder in front
def _load(name,alias=None):
    s=importlib.util.spec_from_file_location(alias or name,f'{SRC350}/{name}.py'); m=importlib.util.module_from_spec(s); sys.modules[alias or name]=m; s.loader.exec_module(m); return m
ck=_load('ck'); ck.PAN,ck.PAN_D=0x8493A1,0x687684                                                    # the A380's panels are bluer than the A350's
_l350=_load('layout'); furnish=_load('furnish','furnish350'); shell350=_load('shell','shell350'); skin=_load('skin'); tiles=_load('tiles'); del sys.modules['layout']
from ck import *
from fuselage import F,Ux,xU,pane,side_poly,plan_poly,phi_at_z,phi_at_y,y_side,z_top,z_mid,offset_uvphi,radius
PAN,PAN_D=ck.PAN,ck.PAN_D; NAVY=0x2A3037
# ------------------------------------------------------------------ key dimensions (aircraft frame, m)
EYE=np.array([2.86,-.53,.74]); SHIFT=EYE-_l350.EYE; FLOOR=float(_l350.FLOOR+SHIFT[2]); SEAT_Y=.53; REAR=4.545
S,C=lambda d: float(np.sin(np.radians(d))),lambda d: float(np.cos(np.radians(d)))
TILT=17.; ROW_X,ROW_Z=2.180,.250; ROW_W,ROW_H=1490.,248.                                      # main panel: PFD ND | SFD SND | E/WD | gear | ND PFD
YAW=34.; OIT_W,OIT_H=352.,262.; OIT_O=(2.170,.752,.262)                                           # side panel with the onboard information terminal: inboard edge, height of its middle
FCU_TILT=12.; FCU_TOP=(2.232,.505); FCU_W,FCU_H=646.,88.
LOW_TILT=46.; LOW_O=(2.222,-.283,.108); LOW_W,LOW_H=566.,248.
PED_W,PED_H=536.,790.; PED_O=(2.408,-PED_W/2000,-.066); PED_V=np.array([C(4),0,-S(4)]); AFT_Y=452.; AFT_X=42.  # pedestal top, its narrower rear part starts at AFT_Y
OVH_W,OVH_H=860.,926.; OVH_A=29.; OVH_F=np.array([2.872,0.,1.135]); OVH_V=np.array([-C(OVH_A),0,-S(OVH_A)]); OVH_O=tuple(OVH_F-OVH_V*OVH_H/1000+[0,-OVH_W/2000,0])   # overhead panel: middle of its front edge; origin at the rear left
CEIL=1.60; WALL=1.86                                                                           # ceiling height behind the overhead panel and half width of the lining behind the windows
def moved(mod,d=SHIFT):
    """lets a module of the A350 deck build at its own coordinates, moved by d"""
    I=np.eye(3); d=np.asarray(d,float); mod.add=lambda mat,m,node=None,parent=None: add(mat,m.xf(I,d),node,parent); mod.tadd=lambda mat,m,scale=1.,node=None,parent=None: tadd(mat,m.xf(I,d),scale,node,parent); mod.anim=lambda node,type,axis=None,pivot=None,prop=None,**k: anim(node,type,axis,None if pivot is None else np.asarray(pivot)+d,prop,**k); return mod
moved(furnish); moved(shell350)
O=lambda n: f'controls/ovhd/{n}'
UNBOUND=[]                                                                                     # switches that move and light up but have no counterpart in the simulation
def free(node): UNBOUND.append(node); return node
