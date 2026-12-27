"""747-400 flight deck: key dimensions (metres).  The nose of the 747 stands 3.28 m further back and 2.07 m higher than that of the 777, its windows and the room between them are nearly the same.
The whole flight deck is therefore built in the frame of the 777 (lay777.py, eyes at 2.26 / .85) round the 747 skin, which is shifted into that frame here, and moved to its place at the end (build747.py: SHIFT).
Eye point x, y: airport planning document (data/b747-400.json); its height from the 18.4 deg view over the nose.  Places of the panels are estimates fitted between eye point, windows and skin."""
import os,sys,types; os.environ['AC_TYPE']='b747-400'
from gkit import *
import skin                                                                 # (keeps the skin at its real place for the check at the end)
import lay777 as L7; os.environ['AC_TYPE']='b747-400'
from lay777 import *
PAN,PAN_D=0x7D6F5E,0x5C5146; ck.PAN,ck.PAN_D=PAN,PAN_D                      # brown-grey of the panels
REALEYE=np.array([5.54,-.53,2.92]); SHIFT=REALEYE-L7.EYE; DX,DY,DZ_=SHIFT
_r=sys.modules['fuselage']
if not hasattr(_r,'REAL'):
    q=types.ModuleType('fuselage'); q.__dict__.update({k:v for k,v in _r.__dict__.items() if k[:2]!='__'}); q.__file__=_r.__file__; q.REAL=_r; _S=np.array(SHIFT)
    q.F=lambda U,V,*a,**k: _r.F(U,V,*a,**k)-_S; q.Fx=lambda x,V,*a,**k: _r.Fx(np.asarray(x,float)+DX,V,*a,**k)-_S; q.Ux=lambda x: _r.Ux(np.asarray(x,float)+DX); q.xU=lambda U: _r.xU(U)-DX
    q.phi_at_z=lambda x,z,*a,**k: _r.phi_at_z(np.asarray(x,float)+DX,np.asarray(z,float)+DZ_,*a,**k); q.phi_at_y=lambda x,y,*a,**k: _r.phi_at_y(np.asarray(x,float)+DX,y,*a,**k); q.z_top=lambda x: _r.z_top(np.asarray(x,float)+DX)-DZ_; q.z_mid=lambda x: _r.z_mid(np.asarray(x,float)+DX)-DZ_
    def _no(*a,**k): raise RuntimeError('not shifted')
    q.y_side=q.radius=q.side_poly=q.plan_poly=_no; sys.modules['fuselage']=q; fu=q
OVH_F=np.array([1.970,0.,1.066]); OVH_TILT=20.; OVH_W=640.; OVH_H=560.; OVH_CUT=(40.,10.)
AFT_TILT=18.; AFT_W=640.; AFT_H=380.
OVH_V=np.array([-C(OVH_TILT),0,-S(OVH_TILT)]); OVH_O=OVH_F-OVH_V*OVH_H*.001+np.array([0,-OVH_W/2000,0])
AFT_V=np.array([-C(AFT_TILT),0,-S(AFT_TILT)]); AFT_F=OVH_F-OVH_V*OVH_H*.001+np.array([.007,0,.001]); AFT_O=AFT_F-AFT_V*AFT_H*.001+np.array([0,-AFT_W/2000,0])
NAMES=('EYE','SEAT_Y','FLOOR','REAR','TILT','MIP_TOP','MIP_W','MIP_H','YD','MCP_TILT','MCP_TOP','EFIS_W','MCP_W','DSP_W','MCP_H','MCP_G','ROW_W','BAY_TILT','BAY_TOP','BAY_W','BAY_H','STAND_X0','STAND_Z','STAND_L','STAND_HW','PED_O','PED_W','PED_H','PED_TILT','OVH_F','OVH_TILT','OVH_W','OVH_H','OVH_CUT','AFT_TILT','AFT_W','AFT_H','OVH_V','OVH_O','AFT_V','AFT_F','AFT_O')
def use(mod,**k):
    """gives a module of the 777 the dimensions of this flight deck"""
    for n in NAMES:
        if hasattr(mod,n): setattr(mod,n,globals()[n])
    for n,v in k.items(): setattr(mod,n,v)
    ck.PAN,ck.PAN_D=PAN,PAN_D; return mod
