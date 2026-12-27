"""727-200 flight deck: key dimensions in the aircraft frame (metres).  The nose is that of the 737 (same skin within 1 cm, same eye point: airport planning documents), so the pilots' places and the overhead panel use the frame of lay737.py;
the flight deck is longer (rear wall at REAR), for the flight engineer's station on the right behind window 3.  Places of the panels are estimates fitted between eye points, windows and skin."""
import os; os.environ['AC_TYPE']='b727-200'
from gkit import *
import lay737 as L7
from lay737 import *
LIT.__init__(2560,5120,10.)                                                 # (the engineer's panels need more room on the sheet of the lit legends)
PAN,PAN_D=0x647780,0x4A5960; ck.PAN,ck.PAN_D=PAN,PAN_D                      # light blue-grey of the panels
REAR=4.02
MCP_H=76.                                                                    # (lower than in the 737, so that less of the instrument panel is hidden)
AFT_H=250.; AFT_O=AFT_F-AFT_V*AFT_H*.001+np.array([0,-AFT_W/2000,0])        # the rear overhead panel is short: most systems are at the flight engineer's station
# flight engineer: lower panel upright on the right wall, upper panel leaning towards him, table, small panel on the rear wall
FX0=3.250; FW=740.; FY=1.045; FLZ=.560; FLH=425.; FTILT=36.; FUH=556.; TZ=.112; TD=.300
FEYE=np.array([3.585,.33,.72])
FUV=np.array([0.,S(FTILT),-C(FTILT)]); FUO=np.array([FX0,FY,FLZ+.006])-FUV*FUH*.001                # direction down the upper panel, its upper left corner as seen by the engineer (he looks to the right, his left hand is towards the nose)
NAMES=('EYE','SEAT_Y','FLOOR','REAR','TILT','MIP_TOP','MIP_W','MIP_H','MCP_TILT','MCP_TOP','MCP_W','MCP_H','EFIS_W','BAY_TILT','BAY_TOP','BAY_W','BAY_H','KICK_H','STAND_X0','STAND_X1','STAND_Z','STAND_W','PED_O','PED_W','PED_H','PED_TILT','OVH_F','OVH_TILT','OVH_W','OVH_H','AFT_TILT','AFT_W','AFT_H','OVH_V','OVH_O','AFT_V','AFT_F','AFT_O')
def use(mod,**k):
    """gives a module of the 737 the dimensions of this flight deck"""
    for n in NAMES:
        if hasattr(mod,n): setattr(mod,n,globals()[n])
    for n,v in k.items(): setattr(mod,n,v)
    ck.PAN,ck.PAN_D=PAN,PAN_D; return mod
# three times as many small parts as in the other types: screws, caps and rings with fewer triangles
import gauges,bkit; gauges.CN,gauges.CC=3,40
_slab=ck.slab
def _plain(*a,n=2,**k): return _slab(*a,n=n,**k)
ck.slab=bkit.slab=_plain
def _screw(s,x,y,r=2.4,z=0.):
    s.rect(x-r-.5,y-r-.5,2*r+1,2*r+1,0x2A3036,r+.5); s.put(turned([(r,-.2),(r,.35),(0,.62)],10),x,y,'metal_dark'); s.put(flat_rect(2*r-.5,.6,.66),x,y,'black_plastic',rot=hash((round(x),round(y)))%180)
ck.Panel.screw=_screw
TEST={'b/lights-test':1.}
def lt(*q):
    """lamp that follows the properties q and the lamp test; an item (name,-1) counts as 'lit while it is 0' together with a constant"""
    return {'sum':[[a,1.] if isinstance(a,str) else [a[0],float(a[1])] for a in q]+[['b/lights-test',9.]]}
def off(q,on='sys/elec/dc'):
    """lamp of something that does not run: lit while the property q is 0 and there is power"""
    return {'sum':[[on,1.],[q,-1.],['b/lights-test',9.]]}
