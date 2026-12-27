"""Flight controls and seats of the 777: control columns with yokes, adjustable pedals, pilots' seats, two observers' seats.  Yoke, folded seat and arm rests from furn737.py, seat and cushion shapes from the A350 kit."""
from lay777 import *
import furnish as fz,furn737 as U7
def yoke(sd,sx):
    """the wheel of furn737 (hub, grips, trim, disconnect and microphone switches) placed for this flight deck; the checklist switch is added"""
    a0,c0,n0=len(anims),len(controls),{(n,m):len(l) for n,d in sc.nodes.items() for m,l in d.items()}; hub7,piv7=np.array([2.085,sd*U7.SEAT_Y,.215]),np.array([1.905,sd*U7.SEAT_Y,U7.FLOOR+.03]); hub,piv=np.array([1.885,sd*SEAT_Y,.350]),np.array([1.735,sd*SEAT_Y,FLOOR+.03])
    U7.yoke(sd,sx); D_=hub-hub7; k=(hub[2]-piv[2])/(hub7[2]-piv7[2]); sh=(hub-piv)[0]-(hub7-piv7)[0]*k                # the column is sheared and stretched between its new ends, the wheel only shifted
    for n,d in sc.nodes.items():
        for m,l in d.items():
            for i in range(n0.get((n,m),0),len(l)):
                g,fx=l[i]; q=g.copy()
                if n in('Column_'+sx,'Cockpit') : t=np.clip((q.P[:,2]-piv7[2])/(hub7[2]-piv7[2]),0,1)[:,None]; q.P=q.P+(piv-piv7)*(1-t)+D_*t
                else: q.P=q.P+D_
                l[i]=(q,fx)
    for a in anims[a0:]:
        if 'pivot' in a: a['pivot']=[round(float(v),5) for v in (piv if a['node']=='Column_'+sx else np.array(a['pivot'])+D_)]
    for c in controls[c0:]: c['tooltip']=c['tooltip'].replace('Main electric stabiliser trim','Pitch trim switches')
    tilt=18.; f=np.array([C(tilt),0,S(tilt)]); u=np.array([0,1.,0]); v=np.array([-S(tilt),0,C(tilt)]); R=np.stack([u,v,f],1)*.001; o=-sd; nm='Pb_Ecl_'+sx; W=lambda m,mat,n: add(mat,m.xf(R,hub),n,'Yoke_'+sx); W(slab(18,24,8,16,5,2.,cx=o*164,cy=112),'lever_black','EclBase_'+sx); W(slab(10,10,16,19,3,1.,cx=o*164,cy=114),'knob_grey',nm); anim(nm,'translate',-f,None,'controls/press/'+nm,factor=.0014); ctl(nm,'b/ecl/yoke','push','Checklist switch: ticks the current line of the checklist')
def build():
    X=2.375; Z=FLOOR-.025
    for sd,sx in SDS:
        yoke(sd,sx); a0=len(anims)
        with moved(np.array([1.425-2.225,sd*(SEAT_Y-fz.SEAT_Y),FLOOR-fz.FLOOR])): n0=len(sc.nodes['Cockpit'].get('floor_metal',[])); fz.pedals(sd,sx); q=sc.nodes['Cockpit']['floor_metal']; sc.nodes['Cockpit'].setdefault('floor_studs',[]).extend(q[n0:]); del q[n0:]
        for a in anims[a0:]:
            if a['type']=='translate' and a['prop']=='controls/yaw': k=a.pop('factor'); a['prop']={'sum':[['controls/yaw',k],[f'b/x/pedal-adj-{sx}',.05]]}; a['factor']=1.
        fz.seat(sd,sx,x0=X,y0=sd*SEAT_Y,full=False,z0=Z); U7.turned_by(np.eye(3),(0,sd*(SEAT_Y-U7.SEAT_Y),0),lambda: U7.seat_arms(sd,X,Z))
        for s in(-1,1): tadd('seat_shell',bbox((X+.03,sd*SEAT_Y+s*.262,Z+.335),(.44,.030,.10),bev=.012),11.)                  # high side rails of these seats
    fz.seat(1,'obs',x0=3.18,y0=.12,full=False,z0=FLOOR-.045); U7.folded_seat(np.array([3.56,-1.02,FLOOR+.02]),180.)
