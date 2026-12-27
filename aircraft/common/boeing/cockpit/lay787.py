"""787-9 flight deck: key dimensions in the aircraft frame (metres).  Eye point x, y: airport planning document (data/b787-9.json); its height from the vision angles of the same document (21 deg down, 25 deg up)
through the windshield openings of the outside model.  Seats, control stand, aisle stand and glareshield keep the distances from the eyes of lay777.py; places and sizes of the panels are estimates fitted between eye point, windows and skin."""
import os; os.environ['AC_TYPE']='b787-9'
from gkit import *
import lay777 as L7; os.environ['AC_TYPE']='b787-9'
ck.PAN=0x4C5054; ck.PAN_D=0x33373B                                                         # dark neutral grey of the panels
EYE=np.array([2.77,-.53,.93]); SEAT_Y=.53; FLOOR=-.27; REAR=4.13; SHIFT=EYE-L7.EYE         # SHIFT: from the 777 to this deck
DUW,DUH=344.,226.; DUA,DUB=325.,203.1                                                      # wide display unit: frame, picture (15.1 in, 16:10)
TILT=16.; MIP_TOP=np.array([2.145,0.,.612]); MIP_W=922.; MIP_H=298.; YD=178.; CEN=115.      # middle of the main panel; YD = middle of the displays below its upper edge; CEN = half width of the strip between them
OB_A=13.; OB_W=352.; AUX_A=47.; AUX_W=112.; AUX_Y=44.                                                  # outboard displays turned towards the pilots, narrow panel beside them
EFB_C=np.array([2.445,1.005,.392]); EFB_A=50.; EFB_T=42.; EFB_W=292.; EFB_H=222.             # flight bag display: middle, turn, tilt, frame
MCP_TILT=9.; MCP_TOP=np.array([2.245,0.,.718]); EFIS_W=140.; MCP_W=480.; DSP_W=92.; MCP_H=96.; MCP_G=1.2; ROW_W=2*EFIS_W+MCP_W+2*DSP_W+4*MCP_G
BAY_TILT=48.; BAY_TOP=np.array([2.240,0.,.325]); BAY_W=572.; BAY_H=234.                      # lower display between two keypads
STAND_X0,STAND_Z=2.4175,.166; STAND_L=.284; STAND_HW=.146
PED_O=np.array([2.7085,0.,.112]); PED_W=452.; PED_H=500.; PED_TILT=88.
OVH_F=np.array([2.468,0.,1.142]); OVH_TILT=22.; OVH_W=600.; OVH_H=540.; OVH_CUT=(56.,14.)
AFT_TILT=20.; AFT_W=600.; AFT_H=212.
OVH_V=np.array([-C(OVH_TILT),0,-S(OVH_TILT)]); OVH_O=OVH_F-OVH_V*OVH_H*.001+np.array([0,-OVH_W/2000,0])
AFT_V=np.array([-C(AFT_TILT),0,-S(AFT_TILT)]); AFT_F=OVH_F-OVH_V*OVH_H*.001+np.array([.007,0,.001]); AFT_O=AFT_F-AFT_V*AFT_H*.001+np.array([0,-AFT_W/2000,0])
SIDES=((-1,'l',1),(1,'r',2)); SDS=((-1,'l'),(1,'r'))
def use(mod,**k):
    """gives a module of the 777 the dimensions of this flight deck (its functions then draw at the new place)"""
    for n in('EYE','SEAT_Y','FLOOR','REAR','TILT','MIP_TOP','MIP_W','MIP_H','YD','MCP_TILT','MCP_TOP','EFIS_W','MCP_W','DSP_W','MCP_H','MCP_G','ROW_W','BAY_TILT','BAY_TOP','BAY_W','BAY_H','STAND_X0','STAND_Z','STAND_L','STAND_HW','PED_O','PED_W','PED_H','PED_TILT','OVH_F','OVH_TILT','OVH_W','OVH_H','OVH_CUT','AFT_TILT','AFT_W','AFT_H','OVH_V','OVH_O','AFT_V','AFT_F','AFT_O'):
        if hasattr(mod,n): setattr(mod,n,globals()[n])
    for n,v in k.items(): setattr(mod,n,v)
    return mod
def wide_du(s,x,y,screen,px=(1920,1200),w=DUW,h=DUH,a=DUA,b=DUB,z=4.6):
    """wide display unit: frame with a sloping inner edge, glass"""
    s.put(flat_rect(a,b,.5),x,y,'screen_'+screen,'DU_'+screen); s.rect(x-w/2-1,y-h/2-1,w+2,h+2,0x0C0E10,4); s.put(prism(rr(w,h,6.,n=5),-5.,z,bev=1.2,holes=[rr(a+6,b+6,3.)]),x,y,'du_frame'); p,q=rr(a+6.2,b+6.2,3.,n=5),rr(a-.4,b-.4,1.,n=5); s.put(up(grid(np.stack([np.c_[p,np.full(len(p),z-.7)],np.c_[q,np.full(len(q),.65)]],1),cu=True)),x,y,'black_plastic'); scr(screen,px)
BP.wide_du=wide_du
