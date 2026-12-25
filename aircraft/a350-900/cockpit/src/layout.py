"""Key dimensions of the A350 flight deck in the aircraft frame (m)."""
import numpy as np
EYE=np.array([3.04,-.53,.89]); FLOOR=-.36; SEAT_Y=.53; REAR=4.50
S,C=lambda d: float(np.sin(np.radians(d))),lambda d: float(np.cos(np.radians(d)))
TILT=17.; ROW_X,ROW_Z=2.36,.40                                            # display row: tilt of the panel from vertical, centre point
YAW=22.; OIS_C=(2.433,.811,.40)
FCU_TILT=12.; FCU_TOP=(2.425,.652)
LOW_TILT=47.5; LOW_O=(2.392,-.31,.270)
PED_O=(2.585,-.26,.100); PED_V=np.array([C(3),0,-S(3)])
OVH_O=(3.55,-.42,1.655); OVH_V=np.array([-.72,0,-.375])/np.hypot(.72,.375)
