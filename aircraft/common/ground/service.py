"""Ground service equipment for an aircraft package:  service.py aircraft/<id>   -> model/service.glb and model/service.json (merged into aircraft.json by tools/merge_aircraft.py)
Every vehicle has its own frame: origin on the ground near the rear axle, x forward, y left, z up. The game shows one kind at a time (ground/gse = its number) and drives it (Service.mm);
where each one works around the aircraft is written in package.json ("service"). Heights of the raised platforms come from the door sills given there.
ground/gse-lift 0..1 raises platforms. The people come from crew.py."""
import sys,os,json; R=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(R,'../../a350-900/model/src')); from geom import *; import numpy as np
d=sys.argv[1]; pk=json.load(open(f'{d}/package.json')); H=pk['poses']['parked']['height_m']; sv=pk['service']; PAX=H+pk['poses']['parked']['door']['sill_z']; CARGO=H+sv['cargo_sill_z']; BULK=H+sv.get('bulk_sill_z',sv['cargo_sill_z'])
import crew; s=Scene(); anim=[]; kinds={}; USED=set()
def kind(name,front,lift=0):
    i=len(kinds)+1; n='Gse_'+name; s.node(n); kinds[name]=dict(index=i,front=front,lift=lift); anim.append(dict(node=n,type='visible',prop='ground/gse',min=i-.5,max=i+.5)); return n
A=lambda node,t,prop,**k:anim.append(dict(node=node,type=t,prop=prop,**k))
box=lambda n,mat,x0,x1,y0,y1,z0,z1,bev=.02: s.add(n,mat,prism([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,bev=min(bev,(z1-z0)*.4,(x1-x0)*.4,(y1-y0)*.4)))
side=lambda n,mat,o,y0,y1,bev=.02: s.add(n,mat,prism(o,-y1,-y0,ex=(1,0,0),ey=(0,0,1),ez=(0,-1,0),bev=min(bev,(y1-y0)*.4)))          # outline in x and height
rnd=lambda n,mat,x0,x1,y0,y1,z0,z1,r,bev=.02: s.add(n,mat,prism(rrect((x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0,r,n=5,ne=2),z0,z1,bev=bev))
C=lambda n,mat,a,b,r,r1=None,k=16: s.add(n,mat,cyl(a,b,r,r1,k))
bar=lambda n,mat,a,b,w=.05,h=None,up=(0,0,1): s.add(n,mat,beam(a,b,w,h or w,up=up))
pipe=lambda n,mat,pts,r=.02,k=6: s.add(n,mat,tube(pts,r,k))
def wheel(n,x,y,r=.42,w=.26):
    k=1 if y>0 else -1; s.add(n,'gse_tyre',lathe((x,y-w/2*k,r),(x,y+w/2*k,r),[(0,r*.6),(0,r*.88),(w*.12,r*.98),(w*.25,r),(w*.75,r),(w*.88,r*.98),(w,r*.88),(w,r*.6)],28)); s.add(n,'gse_rim',lathe((x,y-w/2*k,r),(x,y+w/2*k,r),[(0,0),(0,r*.6),(w*.95,r*.6),(w*.9,r*.5),(w*.6,r*.42),(w*.55,r*.2),(w*.8,r*.18),(w*.8,0)],20))
def lamps(n,xf,xr,w,zf=.75,zr=.8):
    for k in(-1,1): box(n,'gse_lamp',xf-.02,xf+.02,*sorted((k*w,k*(w-.24))),zf,zf+.15,.008); box(n,'gse_red',xr-.02,xr+.02,*sorted((k*w,k*(w-.2))),zr,zr+.12,.008)
def beacon(n,x,y,z): C(n,'gse_dark',(x,y,z),(x,y,z+.05),.09); C(n,'gse_beacon',(x,y,z+.05),(x,y,z+.18),.07,.055)
def rail(n,pts,h=1.05,mat='gse_yellow',step=1.2):
    for a,b in zip(pts[:-1],pts[1:]):
        a=np.array(a,float); b=np.array(b,float); L=np.linalg.norm(b-a); m=max(1,int(round(L/step))); u=np.array([0,0,1.])
        for q in(h,h*.52): bar(n,mat,a+u*q,b+u*q,.04)
        for i in range(m+1): p=a+(b-a)*i/m; bar(n,mat,p,p+u*h,.04,up=(1,0,0))
DR=[0]; SEAT={}
def driver(n,x,y,z):
    """a person in the driving seat; z = height of the cushion"""
    w='abc'[DR[0]%3]; DR[0]+=1; SEAT.setdefault(w,crew.seated(w))
    for m,P,N,UV,F in SEAT[w]: s.add(n,m,Mesh(P*.97+np.array([x,y,z+.13]),N,F,UV)); USED.add(m)
def cab(n,x0,x1,w,z0,z1,mat='gse_white',slope=.35,crew=True):
    """truck cab with windscreen, side windows, mirrors; front at x1"""
    h=z1-z0; zb=z0+h*.46; o=[(x0,z0),(x1,z0),(x1+.03,z0+h*.30),(x1-.04,zb),(x1-slope,z1-.10),(x1-slope-.15,z1),(x0+.08,z1),(x0,z1-.1)]; side(n,mat,o,-w,w,.06)
    a,b=np.array([x1-.04+.012,0,zb+.05]),np.array([x1-slope+.012,0,z1-.16]); t=b-a; bar(n,'gse_glass',a,b,2*w-.22,.03,up=(t[2],0,-t[0]))
    for k in(-1,1):
        y0,y1=sorted((k*(w-.01),k*(w+.012))); side(n,'gse_glass',[(x0+.16,zb+.04),(x1-.18,zb+.04),(x1-slope-.10,z1-.18),(x0+.16,z1-.18)],y0,y1,.004); side(n,'gse_dark',[(x0+.1,z0+.05),(x0+.115,z0+.05),(x0+.115,z1-.12),(x0+.1,z1-.12)],y0,y1,.002)
        bar(n,'gse_dark',(x1-.2,k*w,zb+.35),(x1+.02,k*(w+.2),zb+.35),.03); box(n,'gse_dark',x1-.03,x1+.04,*sorted((k*(w+.12),k*(w+.32))),zb+.12,zb+.55,.02)
    box(n,'gse_dark',x1+.0,x1+.07,-w+.02,w-.02,z0-.05,z0+.22,.03); box(n,'gse_dark',x1+.0,x1+.045,-w*.6,w*.6,z0+.30,z0+h*.38,.01); lamps(n,x1+.05,x0,w-.06,z0+.05)
def scissor(n,body,x0,L,h0,h1,ys,zb,mat='gse_steel',w=.14):
    """crossed arms between the frame (height zb) and the lifted body; the hinges are at x0 (rear)"""
    tb=lambda sg:[[t,sg*float(np.degrees(np.arcsin(min(.98,(h0+(h1-h0)*t)/L))))] for t in np.linspace(0,1,9)]
    s.node(n+'A',n); s.node(n+'B',body)
    for y in ys: bar(n+'A',mat,(x0,y,zb),(x0+L,y,zb),.07,w); bar(n+'B',mat,(x0,y+.09,zb+h0),(x0+L,y+.09,zb+h0),.07,w); C(n+'A','gse_dark',(x0+L/2,y-.06,zb),(x0+L/2,y+.15,zb),.05)
    A(n+'A','rotate','ground/gse-lift',axis=[0,-1,0],pivot=[x0,0,zb],table=tb(1)); A(n+'B','rotate','ground/gse-lift',axis=[0,-1,0],pivot=[x0,0,zb+h0],table=tb(-1))
def ld3(n,x,y,z,mat='gse_alu'):
    """LD3 container, its sloped side towards +y; 1.53 long, 2.01 wide, 1.63 high"""
    o=[(y-.78,z),(y+.48,z),(y+1.0,z+.52),(y+1.0,z+1.63),(y-.98,z+1.63),(y-.98,z)]; s.add(n,mat,prism([(a,b) for a,b in o],x-.765,x+.765,ex=(0,1,0),ey=(0,0,1),ez=(1,0,0),bev=.02))
    for xx in(-.765,.765):
        for a,b in((-.95,-.90),(-.02,.03),(.92,.97)): box(n,'gse_steel',x+xx-.02,x+xx+.02,y+a,y+b,z+(.55 if a>.5 else .03),z+1.6,.006)
        box(n,'gse_steel',x+xx-.022,x+xx+.022,y-.96,y+.98,z+1.55,z+1.62,.006); box(n,'gse_blue',x+xx-.012,x+xx+.012,y-.75,y-.2,z+.95,z+1.25,.003)
    box(n,'gse_canvas',x-.775,x+.775,y-.99,y-.965,z+.08,z+1.5,.004)

# ---- container loader: chassis, main platform and front bridge
n=kind('loader',6.6,1); W=1.95; box(n,'gse_white',-2.7,5.6,-1.45,1.45,.42,.80,.05); box(n,'gse_dark',-2.6,5.4,-1.2,1.2,.30,.45)
for x in(-1.6,4.6):
    for y in(-1.55,1.55): wheel(n,x,y,.44,.36)
for y in(-1.9,1.9): box(n,'gse_white',-2.7,1.9,*sorted((y*.80,y)),.55,1.12,.04); box(n,'gse_yellow',-2.72,1.92,*sorted((y*.99,y*1.006)),.92,1.02,.004)
s.node('GseLoadMain',n); s.node('GseLoadFront',n); z0=.95; h1=CARGO-.12
box('GseLoadMain','gse_white',-2.9,3.0,-W,W,z0,z0+.26,.03); box('GseLoadMain','gse_dark',-2.85,2.95,-1.55,1.55,z0+.25,z0+.29,.006)
for x in np.arange(-2.7,2.9,.28): C('GseLoadMain','gse_steel',(x,-1.5,z0+.30),(x,1.5,z0+.30),.035,k=8)
rail('GseLoadMain',[(-2.8,-W+.05,z0+.26),(2.9,-W+.05,z0+.26)]); rail('GseLoadMain',[(-2.8,W-.05,z0+.26),(2.9,W-.05,z0+.26)]); ld3('GseLoadMain',.9,0,z0+.34); ld3('GseLoadMain',-.75,0,z0+.34)
box('GseLoadFront','gse_white',3.1,6.2,-W,W,z0,z0+.22,.03); box('GseLoadFront','gse_dark',3.15,6.2,-1.55,1.55,z0+.21,z0+.25,.006); C('GseLoadFront','gse_dark',(6.28,-1.6,z0+.1),(6.28,1.6,z0+.1),.12)
for x in np.arange(3.3,6.2,.28): C('GseLoadFront','gse_steel',(x,-1.5,z0+.26),(x,1.5,z0+.26),.035,k=8)
rail('GseLoadFront',[(3.2,-W+.05,z0+.22),(6.1,-W+.05,z0+.22)]); rail('GseLoadFront',[(3.2,W-.05,z0+.22),(5.0,W-.05,z0+.22)]); box('GseLoadFront','gse_yellow',5.0,5.35,W-.45,W,z0+.22,z0+1.25,.04); box('GseLoadFront','gse_dark',4.98,5.02,W-.4,W-.05,z0+.95,z0+1.2,.01)
box('GseLoadFront','gse_white',4.0,5.6,W,W+.62,z0+.02,z0+.12,.01); rail('GseLoadFront',[(4.0,W+.6,z0+.12),(5.6,W+.6,z0+.12)]); beacon('GseLoadFront',5.2,W-.25,z0+1.25)
A('GseLoadMain','translate','ground/gse-lift',axis=[0,0,1],factor=h1-z0-.26); A('GseLoadFront','translate','ground/gse-lift',axis=[0,0,1],factor=h1-z0-.22)
scissor(n,'GseLoadMain',-2.4,4.6,.20,h1-.26-.75,(-1.15,1.15),.75,w=.2)
for y in(-1.7,1.7): box(n,'gse_steel',5.15,5.40,*sorted((y,y*.88)),.5,2.4,.02)
lamps(n,5.6,-2.7,1.4,.5,.55)

# ---- dolly with a container, baggage cart, tractor
n=kind('dolly',1.7); box(n,'gse_steel',-1.35,1.05,-.85,.85,.40,.50); box(n,'gse_yellow',-1.37,1.07,-.88,-.82,.36,.52,.01); box(n,'gse_yellow',-1.37,1.07,.82,.88,.36,.52,.01); bar(n,'gse_steel',(1.0,0,.40),(2.35,0,.36),.08)
for x in(-.85,.6):
    for y in(-.62,.62): wheel(n,x,y,.19,.13)
for x in np.arange(-1.2,1.0,.25): C(n,'gse_rim',(x,-.75,.52),(x,.75,.52),.03,k=8)
ld3(n,-.15,0,.56)
n=kind('cart',1.6); box(n,'gse_steel',-1.35,1.25,-.72,.72,.42,.52); bar(n,'gse_steel',(1.2,0,.42),(2.35,0,.38),.07)
for x in(-.85,.75):
    for y in(-.55,.55): wheel(n,x,y,.2,.14)
for x in(-1.32,1.22):
    box(n,'gse_blue',x-.02,x+.02,-.70,.70,.52,1.85,.01)
box(n,'gse_blue',-1.36,1.26,-.76,.76,1.85,1.91,.02); box(n,'gse_canvas',-1.3,1.2,-.73,-.71,.60,1.85,.005); rng=np.random.default_rng(4)
for i in range(15):
    x=-1.08+.46*(i%5); y=(-.32,.12)[i%2]; z=.52+.36*(i//5); a=.20+.03*rng.random(); c=.30+.08*rng.random(); q=.32+.03*rng.random(); s.add(n,('gse_bag1','gse_bag2','gse_bag3','gse_navy','gse_red')[int(rng.integers(0,5))],prism(rrect(x,y+.1,2*a,2*c*.62,.05,n=3,ne=1),z,z+q,bev=.03))
n=kind('tractor',1.9); rnd(n,'gse_white',-.75,1.85,-.72,.72,.32,.86,.12,.05); rnd(n,'gse_yellow',-.78,1.88,-.74,.74,.42,.54,.12,.01); box(n,'gse_white',.95,1.8,-.62,.62,.84,1.02,.06); box(n,'gse_dark',.55,.75,-.6,.6,.84,1.22,.04); box(n,'gse_dark',-.35,.10,-.55,.55,.84,.98,.05); box(n,'gse_dark',-.42,-.30,-.55,.55,.9,1.42,.05)
for x in(-.55,.82):
    for y in(-.62,.62): bar(n,'gse_dark',(x,y,.86),(x-(.0 if x<0 else .14),y,1.98),.05,up=(1,0,0))
rnd(n,'gse_white',-.68,.86,-.72,.72,1.98,2.05,.1,.02); beacon(n,-.3,0,2.05); driver(n,-.12,.26,.92)
for x in(-.35,1.35):
    for y in(-.66,.66): wheel(n,x,y,.33,.24)
bar(n,'gse_steel',(-.75,0,.38),(-1.05,0,.38),.09); lamps(n,1.87,-.77,.66,.62,.62)

# ---- high-lift catering truck
n=kind('catering',6.35,1); box(n,'gse_dark',-1.9,4.4,-.55,.55,.62,.86); cab(n,3.75,5.6,1.18,.55,2.35)
for x in(-.2,4.55):
    for y in(-1.0,1.0): wheel(n,x,y,.48,.30)
for y in(-1.0,1.0): box(n,'gse_white',.7,3.4,*sorted((y,y*1.2)),.5,.95,.03); bar(n,'gse_steel',(2.4,y*1.1,.1),(2.4,y*1.1,.9),.12,up=(1,0,0)); box(n,'gse_steel',2.2,2.6,*sorted((y*.95,y*1.3)),.0,.06,.01)
b='GseCatBody'; s.node(b,n); z0=1.12; h1=PAX-.10
box(b,'gse_white',-2.3,3.55,-1.25,1.25,z0,z0+2.45,.05); box(b,'gse_blue',-2.31,3.56,-1.262,1.262,z0+.12,z0+.42,.006); box(b,'gse_alu',-2.32,3.57,-1.27,1.27,z0-.02,z0+.08,.01); box(b,'gse_alu',-2.32,3.57,-1.27,1.27,z0+2.37,z0+2.47,.01)
for y in(-1,1):
    for k in range(3): side(b,'gse_blue',[(-.6+k*.55,z0+.9),(-.3+k*.55,z0+.9),(.5+k*.55,z0+1.8),(.2+k*.55,z0+1.8)],*sorted((y*1.25,y*1.262)),.003)
box(b,'gse_dark',3.545,3.575,-.75,.75,z0+.12,z0+2.15,.006); box(b,'gse_dark',-2.33,-2.30,-1.0,1.0,z0+.12,z0+2.2,.006)
box(b,'gse_alu',3.55,6.2,-1.1,1.1,z0-.02,z0+.08,.01); rail(b,[(3.6,-1.06,z0+.08),(5.9,-1.06,z0+.08)]); rail(b,[(3.6,1.06,z0+.08),(5.9,1.06,z0+.08)]); C(b,'gse_dark',(6.26,-1.05,z0+.02),(6.26,1.05,z0+.02),.09)
for k in range(2): box(b,'gse_alu',4.0+k*.5,4.3+k*.5,.2,.62,z0+.09,z0+1.12,.02)
A(b,'translate','ground/gse-lift',axis=[0,0,1],factor=h1-z0-.08); scissor(n,b,-1.8,5.0,.22,h1-.08-.88,(-.72,.62),.88,w=.18); beacon(n,4.3,.8,2.35); driver(n,4.45,.5,1.15)

# ---- hydrant fuel dispenser with its lift platform and hoses to the wing
n=kind('fuel',4.6,1); box(n,'gse_dark',-1.4,3.4,-.5,.5,.5,.72); cab(n,2.7,4.45,1.08,.48,2.2)
for x in(-.1,3.6):
    for y in(-.92,.92): wheel(n,x,y,.42,.27)
box(n,'gse_white',-1.4,2.5,-1.1,1.1,.70,1.25,.04); box(n,'gse_yellow',-1.41,2.51,-1.11,1.11,.92,1.02,.004); C(n,'gse_alu',(1.1,-.6,1.62),(1.1,.6,1.62),.38,k=28); C(n,'gse_alu',(2.0,-.6,1.62),(2.0,.6,1.62),.38,k=28)
for x in(1.1,2.0):
    for y in(-.4,-.2,0,.2,.4): s.add(n,'gse_tyre',lathe((x,y-.07,1.62),(x,y+.07,1.62),[(0,.36),(.03,.43),(.11,.43),(.14,.36)],24))
box(n,'gse_red',2.2,2.45,-1.0,-.7,1.25,1.75,.03); b='GseFuelLift'; s.node(b,n); box(b,'gse_alu',-1.35,.3,-.95,.95,1.28,1.36,.01); rail(b,[(-1.3,-.9,1.36),(.25,-.9,1.36),(.25,.9,1.36),(-1.3,.9,1.36),(-1.3,-.9,1.36)]); A(b,'translate','ground/gse-lift',axis=[0,0,1],factor=1.35); scissor(n,b,-1.2,1.7,.06,1.41,(-.6,.6),1.26,w=.08)
b='GseFuelHose'; s.node(b,n); A(b,'visible','ground/gse-lift',min=.97,max=2); w=H+sv.get('wing_z',-1.15)
for k in(-1,1): pipe(b,'gse_tyre',spline([(.95,.25*k,1.95),(.2,.3*k,2.2),(-.3,.28*k,3.3),(-.55,.25*k,w-.35),(-.55,.22*k,w)],24),.045,8); C(b,'gse_alu',(-.55,.22*k,w-.22),(-.55,.22*k,w),.075)
pipe(b,'gse_tyre',spline([(-1.2,-.9,.7),(-1.8,-1.1,.12),(-2.8,-1.6,.06),(-3.6,-1.2,.06),(-4.1,-.8,.05)],24),.06,8); C(b,'gse_red',(-4.1,-.8,0),(-4.1,-.8,.22),.14); beacon(n,3.2,.7,2.2); driver(n,3.35,.45,1.05)

# ---- belt loader
n=kind('belt',4.55,1); rnd(n,'gse_white',-2.0,2.6,-1.0,1.0,.38,.86,.15,.05); box(n,'gse_yellow',-2.02,2.62,-1.01,1.01,.50,.60,.004)
for x in(-1.2,1.7):
    for y in(-.9,.9): wheel(n,x,y,.34,.24)
box(n,'gse_dark',-.3,.2,.45,.95,.86,1.0,.03); box(n,'gse_dark',-.38,-.26,.45,.95,.9,1.45,.03); driver(n,-.08,.7,.92); box(n,'gse_white',.55,1.0,.4,1.0,.86,1.3,.04); b='GseBelt'; s.node(b,n)
box(b,'gse_white',-3.3,4.35,-.42,.32,.98,1.14,.03); box(b,'gse_tyre',-3.32,4.4,-.36,.26,1.135,1.165,.01)
for y in(-.44,.34): box(b,'gse_yellow',-3.0,4.1,y-.02,y+.02,1.12,1.24,.008); pipe(b,'gse_steel',[(-1.5,y,1.2),(-1.4,y,1.9),(3.7,y,1.9),(3.8,y,1.2)],.02)
for i,x in enumerate((-2.2,.4,2.6)): s.add(b,('gse_bag2','gse_bag1','gse_navy')[i],prism(rrect(x,-.05,.62,.40,.06,n=3,ne=1),1.17,1.44,bev=.03))
t=float(np.degrees(np.arcsin(min(.6,(BULK-.12-1.15)/6.6)))); A(b,'rotate','ground/gse-lift',axis=[0,-1,0],pivot=[-2.2,0,.95],factor=t); bar(n,'gse_steel',(1.2,-.25,.8),(1.2,-.25,1.3),.1,up=(1,0,0)); lamps(n,2.6,-2.0,.95,.62,.62)

# ---- toilet and water truck, van, stairs, ground power
n=kind('lavatory',4.0); box(n,'gse_dark',-1.3,3.0,-.45,.45,.45,.65); cab(n,2.2,3.85,.98,.42,2.0)
for x in(-.1,3.1):
    for y in(-.84,.84): wheel(n,x,y,.36,.24)
box(n,'gse_white',-1.4,2.05,-1.0,1.0,.62,.80,.03); C(n,'gse_alu',(-1.1,0,1.42),(1.6,0,1.42),.62,k=36); s.add(n,'gse_alu',ellipsoid((1.6,0,1.42),(.18,.62,.62),16,12)); s.add(n,'gse_alu',ellipsoid((-1.1,0,1.42),(.18,.62,.62),16,12)); box(n,'gse_blue',-1.35,-.75,.62,1.0,.8,1.6,.04); pipe(n,'gse_dark',spline([(-1.0,.95,1.2),(-1.5,1.05,.9),(-1.7,.9,.5),(-1.45,.7,.45)],16),.05,8); beacon(n,2.7,0,2.0); driver(n,2.75,.4,.92)
n=kind('van',4.05); side(n,'gse_yellow',[(-.95,.34),(3.95,.34),(4.02,.75),(3.75,1.12),(3.05,1.28),(2.35,1.93),(2.1,2.0),(-.85,2.0),(-.98,1.85)],-.95,.95,.09); a,bb=np.array([3.03,0,1.33]),np.array([2.42,0,1.90]); t=bb-a; bar(n,'gse_glass',a,bb,1.62,.03,up=(t[2],0,-t[0]))
for k in(-1,1):
    y=sorted((k*.94,k*.957)); side(n,'gse_glass',[(1.75,1.28),(2.75,1.28),(2.3,1.82),(1.75,1.82)],*y,.004); side(n,'gse_dark',[(-.9,.42),(3.9,.42),(3.95,.62),(-.92,.62)],*y,.004)
    for j in range(7): side(n,'gse_dark' if j%2 else 'gse_white',[(-.8+j*.33,.80),(-.47+j*.33,.80),(-.47+j*.33,1.04),(-.8+j*.33,1.04)],*y,.002)
    bar(n,'gse_dark',(2.65,k*.95,1.3),(2.72,k*1.12,1.35),.03); box(n,'gse_dark',2.68,2.8,*sorted((k*1.02,k*1.2)),1.25,1.48,.02)
for x in(-.1,3.1):
    for y in(-.82,.82): wheel(n,x,y,.34,.23)
box(n,'gse_glass',-.99,-.96,-.7,.7,1.25,1.8,.004); box(n,'gse_white',.6,.8,-.6,.6,2.0,2.32,.01); box(n,'gse_beacon',1.55,1.75,-.55,.55,2.0,2.12,.02); lamps(n,3.99,-.98,.88,.72,1.0); driver(n,1.95,.4,.82)
n=kind('stairs',7.4); box(n,'gse_dark',-2.4,4.2,-.5,.5,.45,.68); cab(n,2.6,4.2,1.02,.42,1.75,slope=.4); z1=PAX-.08; m=int(round((z1-.45)/.185)); r=(z1-.45)/m; g=.285; x0=6.0-m*g
for x in(-1.2,3.4):
    for y in(-.95,.95): wheel(n,x,y,.38,.25)
for k in range(m): box(n,'gse_alu',x0+k*g,x0+(k+1)*g+.03,-.82,.82,.45+(k+1)*r-.045,.45+(k+1)*r,.006); box(n,'gse_white',x0+k*g+g-.012,x0+k*g+g+.012,-.8,.8,.45+k*r+r,.45+(k+1)*r+r*.8 if k<m-1 else .46+(k+1)*r,.003)
box(n,'gse_alu',6.0,7.25,-1.15,1.15,z1-.08,z1,.01); C(n,'gse_dark',(7.32,-1.1,z1-.06),(7.32,1.1,z1-.06),.08); M=m*r+.45
for y in(-.88,.88):
    side(n,'gse_white',[(x0-.05,.30),(x0+.35,.30),(6.1,M-.40),(6.1,M-.02),(6.0,M),(x0-.05,.52)],y-.035,y+.035,.01); side(n,'gse_glass',[(x0,.72),(6.0,M+.22),(6.0,M+.98),(x0,1.48)],y-.008,y+.008,.002); pipe(n,'gse_steel',[(x0,y,.45),(x0,y,1.5),(6.0,y,M+1.02),(7.2,y*1.25,M+1.02),(7.2,y*1.25,M)],.026,8)
for y in(-.7,.7): bar(n,'gse_steel',(-1.6,y,.6),(4.9,y,M-1.1),.12); bar(n,'gse_steel',(4.0,y,.7),(5.6,y,M-.35),.12)
n=kind('gpu',2.0,1); rnd(n,'gse_white',-1.3,1.5,-.85,.85,.50,1.72,.10,.06); box(n,'gse_blue',-1.31,1.51,-.86,.86,.62,.80,.004); bar(n,'gse_steel',(1.5,0,.45),(2.5,0,.38),.08)
for x in(-.8,.95):
    for y in(-.8,.8): wheel(n,x,y,.30,.2)
for k in range(9): box(n,'gse_dark',-.9+k*.16,-.82+k*.16,-.866,.866,1.0,1.5,.003)
box(n,'gse_dark',.75,1.25,-.868,.868,1.05,1.5,.004); C(n,'gse_steel',(-.9,.4,1.72),(-.9,.4,1.95),.06); b='GseGpuCable'; s.node(b,n); A(b,'visible','ground/gse-lift',min=.97,max=2); q=sv.get('gpu_plug',[2.0,-3.5,H-2.3]); s.add(b,'gse_dark',tube(spline([(-1.2,.6,.95),(-1.5,.9,.25),(-1.2,1.7,.05),(-.2,2.2,.05),(q[0]*.7,q[1]*.8,.05),(q[0]-.1,q[1],.35),(q[0],q[1],q[2])],40),.035,8)); beacon(n,1.2,.5,1.72)

# ---- cones and chocks
n=kind('cone',.2); rnd(n,'gse_dark',-.19,.19,-.19,.19,0,.035,.03,.008); s.add(n,'gse_orange',lathe((0,0,.03),(0,0,.75),[(0,.0),(0,.145),(.72,.03),(.72,0)],20))
for a,b in((.27,.40),(.50,.60)): r=lambda z:.145-(z-.03)*.115/.72; s.add(n,'gse_refl',cyl((0,0,a),(0,0,b),r(a)*1.0+.004,r(b)+.004,20,cap=False))
n=kind('chock',.2)
for q in(-1,1): side(n,'gse_yellow',[(q*x,z) for x,z in((.02,0),(.30,0),(.30,.04),(.12,.20),(.08,.20))][::q],-.55,.55,.01)
pipe(n,'gse_orange',[(-.2,.5,.1),(-.1,.62,.03),(.1,.62,.03),(.2,.5,.1)],.012)

m=lambda c,r,k=0.,**o:dict(pbrMetallicRoughness=dict(baseColorFactor=[*c,1],roughnessFactor=r,metallicFactor=k),**o); em=lambda c,k:dict(emissiveFactor=list(c),extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=k)))
M=dict(gse_white=m((.72,.74,.75),.38),gse_yellow=m((.80,.47,.02),.42),gse_blue=m((.02,.085,.27),.35),gse_dark=m((.04,.042,.046),.6),gse_steel=m((.36,.38,.40),.45,.35),gse_alu=m((.62,.64,.66),.38,.6),gse_glass=m((.012,.016,.02),.05),gse_tyre=m((.028,.028,.03),.88),gse_rim=m((.55,.57,.59),.42),
 gse_lamp=m((.9,.92,.95),.1,**em((1,.95,.85),5)),gse_red=m((.45,.02,.02),.32),gse_beacon=m((.9,.35,.02),.2,**em((1,.45,.05),6)),gse_canvas=m((.16,.19,.24),.85),gse_orange=m((.88,.16,.015),.7),gse_refl=m((.72,.73,.74),.35),gse_hiviz=m((.62,.80,.03),.78),gse_navy=m((.02,.026,.05),.85),gse_skin=m((.48,.29,.20),.6),
 gse_bag1=m((.05,.05,.055),.6),gse_bag2=m((.10,.16,.22),.55),gse_bag3=m((.25,.19,.12),.7))
M.update({k:crew.material(k) for k in USED}); write_glb(s,f'{d}/model/service.glb',M,None)
json.dump(dict(models=[dict(file='model/service.glb',where='exterior')],animations=anim,kinds=kinds,materials={k:dict(kind='emissive',emissive_prop='ground/bridge-lit',emissive_scale=1.0) if k in('gse_lamp','gse_beacon') else dict(kind='rubber' if k in('gse_tyre','gse_canvas','gse_navy','gse_hiviz','gse_orange') else 'paint') for k in M}),open(f'{d}/model/service.json','w'))
print(sum(s.tris().values()),'triangles',{k:v['index'] for k,v in kinds.items()})
