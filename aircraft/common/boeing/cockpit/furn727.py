"""Flight controls and seats of the 727-200: columns, wheels, pedals and pilots' seats as in furn737.py, swivel seat of the flight engineer (turned to his panel), observer's seat behind the captain."""
from lay727 import *
import furnish as fz,furn737 as F7
use(F7)
from furn737 import SDS,yoke,seat_arms,turned_by
def build():
    X=2.60; Z=FLOOR-.055
    for sd,sx in SDS:
        yoke(sd,sx)
        with moved(np.array([1.535-2.225,sd*(SEAT_Y-fz.SEAT_Y),FLOOR-fz.FLOOR])): n0=len(sc.nodes['Cockpit'].get('floor_metal',[])); fz.pedals(sd,sx); q=sc.nodes['Cockpit']['floor_metal']; sc.nodes['Cockpit'].setdefault('floor_studs',[]).extend(q[n0:]); del q[n0:]          # heel plate with a studded cover
        fz.seat(sd,sx,x0=X,y0=sd*SEAT_Y,full=False,z0=Z); seat_arms(sd,X,Z)
    def swivel():
        fz.seat(1,'e',x0=0.,y0=0.,full=False,z0=0.)
        for s in(-1,1): c=np.array([.045,s*.255,.60]); fz.cushion(c,.28,.050,.045,mat='leather_dark',tile=5.5,ex=(5.,4.,3.),n=36,m=16); add('metal_dark',cyl((.21,s*.225,.595),(.21,s*.282,.595),.019)); add('metal_dark',bbox(c+[.10,0,-.026],(.10,.022,.016),bev=.004))
    turned_by(rot((0,0,1),-90.),[FEYE[0],FEYE[1]-.11,FLOOR-.025],swivel)       # he looks to the right side of the airplane
    fz.seat(-1,'o',x0=3.45,y0=-.60,full=False,z0=FLOOR-.03)
