"""737NG flight deck: key dimensions in the aircraft frame (metres).  The eye point is from the airport planning document; the places of the panels are estimates fitted between that eye point,
the window openings of the outside skin and the proportions seen on public photographs."""
from bkit import *
EYE=np.array([2.49,-.51,.69]); SEAT_Y=.51; FLOOR=-.48; REAR=3.47
TILT=15.; MIP_TOP=np.array([1.695,0.,.405]); MIP_W=1344.; MIP_H=345.                       # main instrument panel: tilt from the vertical, upper edge
MCP_TILT=9.; MCP_TOP=np.array([1.858,0.,.515]); MCP_W=540.; MCP_H=82.; EFIS_W=138.          # mode control panel and EFIS panels on the glareshield
BAY_TILT=57.; BAY_TOP=np.array([1.800,0.,.070]); BAY_W=524.; BAY_H=232.                     # forward electronics bay: two CDUs and the lower display unit
KICK_H=104.                                                                              # narrow panels left and right of the bay, same plane
STAND_X0,STAND_X1,STAND_Z=1.998,2.368,-.060; STAND_W=256.                                # control stand (thrust levers)
PED_O=np.array([2.374,0.,-.062]); PED_W=452.; PED_H=560.; PED_TILT=88.                      # aft electronics panel
OVH_F=np.array([2.168,0.,.812]); OVH_TILT=20.; OVH_W=690.; OVH_H=572.                       # forward overhead panel: front edge, rise towards the tail (deg)
AFT_TILT=9.; AFT_W=690.; AFT_H=372.
OVH_V=np.array([-C(OVH_TILT),0,-S(OVH_TILT)]); OVH_O=OVH_F-OVH_V*OVH_H*.001+np.array([0,-OVH_W/2000,0])
AFT_V=np.array([-C(AFT_TILT),0,-S(AFT_TILT)]); AFT_F=OVH_F-OVH_V*OVH_H*.001+np.array([.007,0,.001]); AFT_O=AFT_F-AFT_V*AFT_H*.001+np.array([0,-AFT_W/2000,0])
