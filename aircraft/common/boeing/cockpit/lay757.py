"""757-200 and 767-300ER flight deck (one kit: the two types share their flight deck and the type rating): key dimensions in metres.  FAM = 757 | 767, from the environment variable BO_FAM (set by build757.py and build767.py).
The nose of the 767 is that of the 777 within 1 cm and stands .20 m higher in its frame; the 757 has the same nose .38 m lower, narrower towards the rear.  Everything is therefore built in the frame of the 777 (lay777.py, eyes at 2.26 / .85) round the
skin of the type, which is shifted into that frame here, and moved to its place at the end (SHIFT).  Eye point x, y: airport planning documents (data/b757-200.json, b767-300er.json).  Places of the panels are estimates fitted between eye point, windows and skin."""
import os,sys,types; FAM=os.environ.get('BO_FAM','757'); Z7=FAM=='757'; TYPE='b757-200' if Z7 else 'b767-300er'; os.environ['AC_TYPE']=TYPE
from gkit import *
import skin                                                                 # (keeps the skin at its real place for the check at the end)
import lay777 as L7; os.environ['AC_TYPE']=TYPE
from lay777 import *
PAN,PAN_D=0x78644F,0x574738; ck.PAN,ck.PAN_D=PAN,PAN_D                      # brown of the panels
SHIFT=np.array([-.02,0.,-.38] if Z7 else [0.,0.,.20]); REALEYE=L7.EYE+SHIFT; DX,DY,DZ_=SHIFT; REAR=3.93 if Z7 else 4.05
_r=sys.modules['fuselage']
if not hasattr(_r,'REAL'):
    q=types.ModuleType('fuselage'); q.__dict__.update({k:v for k,v in _r.__dict__.items() if k[:2]!='__'}); q.__file__=_r.__file__; q.REAL=_r; _S=np.array(SHIFT)
    q.F=lambda U,V,*a,**k: _r.F(U,V,*a,**k)-_S; q.Fx=lambda x,V,*a,**k: _r.Fx(np.asarray(x,float)+DX,V,*a,**k)-_S; q.Ux=lambda x: _r.Ux(np.asarray(x,float)+DX); q.xU=lambda U: _r.xU(U)-DX
    q.phi_at_z=lambda x,z,*a,**k: _r.phi_at_z(np.asarray(x,float)+DX,np.asarray(z,float)+DZ_,*a,**k); q.phi_at_y=lambda x,y,*a,**k: _r.phi_at_y(np.asarray(x,float)+DX,y,*a,**k); q.z_top=lambda x: _r.z_top(np.asarray(x,float)+DX)-DZ_; q.z_mid=lambda x: _r.z_mid(np.asarray(x,float)+DX)-DZ_
    def _no(*a,**k): raise RuntimeError('not shifted')
    q.y_side=q.radius=q.side_poly=q.plan_poly=_no; sys.modules['fuselage']=q; fu=q
MIP_H=385.                                                                  # the main panel reaches lower than on the 777: two picture tubes above each other
MCP_W=480.; ROW_W=MCP_W; GS_Y=.440                                          # only the mode control panel in the middle; the straight face beside it reaches out to GS_Y
BAY_TILT=67.; BAY_TOP=np.array([1.690,0.,.165]); BAY_W=524.; BAY_H=232.
STAND_X0,STAND_Z=1.907,.072; PED_O=np.array([2.198,0.,.018])
OVH_F=np.array([1.965,0.,1.068] if Z7 else [2.015,0.,1.056]); OVH_TILT=20.; OVH_W=640.; OVH_H=560.; OVH_CUT=(44.,11.)
AFT_TILT=18.; AFT_W=640.; AFT_H=360.
OVH_V=np.array([-C(OVH_TILT),0,-S(OVH_TILT)]); OVH_O=OVH_F-OVH_V*OVH_H*.001+np.array([0,-OVH_W/2000,0])
AFT_V=np.array([-C(AFT_TILT),0,-S(AFT_TILT)]); AFT_F=OVH_F-OVH_V*OVH_H*.001+np.array([.007,0,.001]); AFT_O=AFT_F-AFT_V*AFT_H*.001+np.array([0,-AFT_W/2000,0])
NAMES=('EYE','SEAT_Y','FLOOR','REAR','TILT','MIP_TOP','MIP_W','MIP_H','YD','MCP_TILT','MCP_TOP','EFIS_W','MCP_W','DSP_W','MCP_H','MCP_G','ROW_W','BAY_TILT','BAY_TOP','BAY_W','BAY_H','STAND_X0','STAND_Z','STAND_L','STAND_HW','PED_O','PED_W','PED_H','PED_TILT','OVH_F','OVH_TILT','OVH_W','OVH_H','OVH_CUT','AFT_TILT','AFT_W','AFT_H','OVH_V','OVH_O','AFT_V','AFT_F','AFT_O')
def use(mod,**k):
    """gives a module of the 777 the dimensions of this flight deck"""
    for n in NAMES:
        if hasattr(mod,n): setattr(mod,n,globals()[n])
    for n,v in k.items(): setattr(mod,n,v)
    ck.PAN,ck.PAN_D=PAN,PAN_D; return mod
