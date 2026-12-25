"""Longer members of the family: A350_VARIANT=1000 builds the A350-1000 into aircraft/a350-1000/model with the same generators.
Two kinds of x: 'design' = station on the A350-900, for which all numbers in these files were measured; 'real' = metres aft of the nose of the
aircraft that is being built.  The fuselage gets constant-section plugs (length, position: AC 2-2-0 of both types); wing, engines and main gear move aft by
WING, tail and rear fuselage by TAIL.  For the A350-900 both are the same."""
import os
import numpy as np
ID=os.environ.get('A350_VARIANT','900'); LONG=ID=='1000'
PLUGS=((17.0,3.81),(43.6,3.175)) if LONG else ()                            # (design station, length): 6 frames ahead of the wing, 5 behind it
WING=sum(l for x,l in PLUGS if x<30); TAIL=sum(l for _,l in PLUGS)
BAY=.635 if LONG else 0.                                                    # main-gear bay one frame longer for the six-wheel bogie
TEX=.41 if LONG else 0.                                                     # trailing edge drawn out along flaps and ailerons
LOGO=15.06 if LONG else 13.25                                               # middle between the first two doors
ROOT=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..',f'a350-{"1000" if LONG else "900"}')); MODEL=os.path.join(ROOT,'model')
_kr=[-1.];_kd=[-1.]; _o=0.
for _x,_l in PLUGS: _kr+=[_x+_o,_x+_o+_l]; _kd+=[_x,_x]; _o+=_l
_kr.append(100.+_o); _kd.append(100.); _real=[False]
def R(x):
    """design -> real station"""
    x=np.asarray(x,float); o=x.copy() if x.ndim else x*1.
    for a,l in PLUGS: o=o+l*(x>a)
    return o
def un(x):
    """station handed to a shape function -> design station"""
    return np.interp(x,_kr,_kd) if PLUGS and _real[0] else x
def out(x):
    """station handed to a shape function -> real station"""
    return x if _real[0] or not PLUGS else R(x)
class real:
    """with real(): stations given to the fuselage functions are real ones"""
    def __enter__(s): s.o=_real[0]; _real[0]=True
    def __exit__(s,*a): _real[0]=s.o
class design:
    def __enter__(s): s.o=_real[0]; _real[0]=False
    def __exit__(s,*a): _real[0]=s.o
def move(sc,A,dx):
    """moves a finished group (all meshes of a scene, its animations) aft"""
    if dx:
        for m in {id(m):m for d in sc.nodes.values() for l in d.values() for m,_ in l}.values(): m.P=m.P+[dx,0,0]
        for a in A:
            if 'pivot' in a: a['pivot']=[round(float(a['pivot'][0])+dx,5),*a['pivot'][1:]]
    return A
def spread(sc):
    """parts that are spread over the whole aircraft: every vertex with its own section"""
    if PLUGS:
        for n,d in sc.nodes.items():
            k=None if n in ('Fuselage','CockpitGlass','CabinWindows') or n.startswith('Wiper') else TAIL if n.startswith(('Fin','Rudder','Stab','Elev')) else WING
            for m in {id(m):m for l in d.values() for m,_ in l}.values(): m.P=np.c_[R(m.P[:,0]) if k is None else m.P[:,0]+k,m.P[:,1:]]
def merge(sc,t):
    for n in t.order:
        sc.node(n,t.parent[n])
        for mat,l in t.nodes[n].items(): sc.nodes[n].setdefault(mat,[]).extend(l)
