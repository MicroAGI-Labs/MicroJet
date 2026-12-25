"""Flight controls and seats of the A330 / A340 (A350 kit, moved to this flight deck), jump seats."""
from lay330 import *
import furnish as fz
from contextlib import contextmanager
@contextmanager
def turned_by(R,o0,o1):
    """meshes added inside are rotated about o0 and moved to o1"""
    n0={(n,m):len(l) for n,d in sc.nodes.items() for m,l in d.items()}; yield
    for n,d in sc.nodes.items():
        for m,l in d.items():
            for i in range(n0.get((n,m),0),len(l)): g,fx=l[i]; l[i]=(g.xf(R,np.asarray(o1,float)-R@np.asarray(o0,float)),fx)
def folding_seat(o,yaw):
    """fourth occupant's seat, folded up: tall back with head rest, raised pan, harness"""
    R=rot((0,0,1),yaw); T=lambda m: m.xf(R,o); A=lambda mat,m,t=None: tadd(mat,T(m),t) if t else add(mat,T(m))
    A('seat_shell',bbox((.060,0,.60),(.045,.46,1.00),bev=.015),11.); A('seat_shell',bbox((.075,0,.06),(.10,.40,.12),bev=.012),11.); [A('metal_dark',cyl((.03,s*.235,.20),(.03,s*.235,1.02),.012)) for s in(-1,1)]
    with turned_by(R,(0,0,0),o):
        fz.cushion(np.array([.020,0,.80]),.080,.43,.56,mat='fabric',tile=16.7,ex=(3.,4.6,5.)); fz.cushion(np.array([.022,0,1.20]),.085,.30,.20,mat='fabric',tile=16.7,ex=(3.,3.6,3.4)); fz.cushion(np.array([-.035,0,.36]),.075,.42,.40,mat='fabric',tile=16.7,ex=(3.,4.6,5.))
    A('seat_shell',bbox((-.079,0,.36),(.012,.40,.38),bev=.006),11.); A('black_plastic',bbox((-.086,0,.50),(.006,.10,.03),bev=.002)); A('metal_dark',cyl((.0,-.225,.155),(.0,.225,.155),.013))
    for s in(-1,1): A('belt',sweep([np.array([(x,s*.075+w,z) for x,w in((a,-.022),(a,.022),(a-.0025,.022),(a-.0025,-.022))]) for z,a in((1.09,-.022),(.95,-.026),(.80,-.026),(.62,-.026),(.585,-.030))],None),16.7); A('metal',bbox((-.032,s*.075,.572),(.006,.050,.034),bev=.002))
def build():
    with moved():
        for sd,sx in((-1,'l'),(1,'r')): fz.sidestick(sd,sx); fz.pedals(sd,sx); fz.seat(sd,sx)
    fz.seat(1,'o',x0=3.17,y0=.045,full=False,z0=FLOOR)
    folding_seat(np.array([3.52,1.06,FLOOR]),-32.)
