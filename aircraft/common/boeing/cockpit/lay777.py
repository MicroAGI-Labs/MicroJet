"""777-300ER flight deck: key dimensions in the aircraft frame (metres).  Eye point x, y: airport planning document (data/b777-300er.json); its height from the vision angles of the same document (21 deg down, 32 deg up)
through the measured windshield openings.  The places of the panels are estimates fitted between eye point, windows, outside skin and the proportions seen on public photographs."""
import os; os.environ['AC_TYPE']='b777-300er'
from gkit import *
ck.PAN=0x7A6C5D; ck.PAN_D=0x5A4E43                                                         # grey-brown of the panels
EYE=np.array([2.26,-.53,.85]); SEAT_Y=.53; FLOOR=-.35; REAR=4.05
TILT=16.; MIP_TOP=np.array([1.575,0.,.535]); MIP_W=1400.; MIP_H=345.; YD=198.              # main panel; YD = middle of the display units below its upper edge
MCP_TILT=9.; MCP_TOP=np.array([1.735,0.,.638]); EFIS_W=140.; MCP_W=480.; DSP_W=112.; MCP_H=96.; MCP_G=1.2; ROW_W=2*EFIS_W+MCP_W+DSP_W+3*MCP_G      # glareshield row: EFIS, MCP, display select panel, EFIS
BAY_TILT=57.; BAY_TOP=np.array([1.683,0.,.203]); BAY_W=524.; BAY_H=232.                      # two CDUs and the lower display unit
STAND_X0,STAND_Z=1.881,.074; STAND_L=.284; STAND_HW=.146                                    # control stand: front edge, height of its base plane, length, half width of the raised middle
PED_O=np.array([2.172,0.,.020]); PED_W=452.; PED_H=500.; PED_TILT=88.                         # aft aisle stand
OVH_F=np.array([1.955,0.,1.065]); OVH_TILT=20.; OVH_W=600.; OVH_H=540.; OVH_CUT=(56.,14.)    # forward overhead panel: front edge at the middle, rise towards the tail; its front edge runs back by OVH_CUT[0] at the corners and OVH_CUT[1] at the inner columns
AFT_TILT=18.; AFT_W=600.; AFT_H=400.
OVH_V=np.array([-C(OVH_TILT),0,-S(OVH_TILT)]); OVH_O=OVH_F-OVH_V*OVH_H*.001+np.array([0,-OVH_W/2000,0])
AFT_V=np.array([-C(AFT_TILT),0,-S(AFT_TILT)]); AFT_F=OVH_F-OVH_V*OVH_H*.001+np.array([.007,0,.001]); AFT_O=AFT_F-AFT_V*AFT_H*.001+np.array([0,-AFT_W/2000,0])
SIDES=((-1,'l',1),(1,'r',2)); SDS=((-1,'l'),(1,'r'))
