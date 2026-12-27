"""Cabin of the 737NG flight deck: lining with the six windows of this nose, glareshield, overhead panel housing, side walls and ledges, footwells, control stand and pedestal bodies, floor, circuit breaker panels, rear wall with door.
Aircraft frame, metres.  Places and shapes are estimates fitted to the outside skin, the eye points and the general look of the type."""
from lay737 import *
import shell as S350,liner
from fuselage import F,Ux,xU,pane,phi_at_z,phi_at_y,y_side,z_top,offset_uvphi
from shell import D,Lin,ring3,windows,posts,curve
from main737 import GS
from functools import lru_cache
def _memo(fn):
    c=lru_cache(None)(lambda *a: float(fn(*a)))
    return lambda *a: c(*map(float,a)) if all(np.ndim(v)==0 for v in a) else fn(*a)
y_side,phi_at_z,phi_at_y,z_top=map(_memo,(y_side,phi_at_z,phi_at_y,z_top))
SDS=((-1,'l'),(1,'r')); PANES=(1,2,3); HEADSETS=(-1,1); CABS=True; FAIR=None                                  # FAIR: the smooth surface with the window frames and posts (liner.py), once it is built
def _ins(x,y=None,z=None,sd=1,d=D):
    ph=float(phi_at_y(x,abs(y)))*(1 if y>=0 else -1) if y is not None else float(phi_at_z(x,z))*sd; U=np.array([float(Ux(x))]); N=fd_normal(F,U,np.array([ph]))[0]; return F(U,np.array([ph]))[0]-N*d,N
def ins(x,y=None,z=None,sd=1,d=D):
    """point on the lining (depth d below the skin) and outward normal there, given by plan position (x,y) or side position (x,z)"""
    P,N=_ins(x,y,z,sd,0.); h=FAIR.depth(P,N) if FAIR is not None else None; return P-N*(d if h is None else h+d-D),N
def lin_uv(x,y,d=D):
    """(U,phi) of the point of the lining that lies at the plan position (x,y)"""
    a,b=x,abs(y)
    for _ in range(14): p,_n=_ins(a,y=b,d=d); a+=x-p[0]; b=max(0.,b+abs(y)-p[1])
    return float(Ux(a)),float(phi_at_y(a,b))*(1 if y>=0 else -1)
def lin_z(x,y,d=D):
    h=FAIR.hit(np.array([x,y,.62]),np.array([0.,0,1.]),1.2) if FAIR is not None else None
    if h is not None: return .62+h
    u,p=lin_uv(x,y,d); U,V=np.array([u]),np.array([p]); return float((F(U,V)-fd_normal(F,U,V)*d)[0,2])
def lin_y(x,z,d=D):
    """|y| of the lining at (x,z)"""
    h=FAIR.hit(np.array([x,.15,z]),np.array([0.,1.,0.]),1.4) if FAIR is not None else None
    if h is not None: return .15+h
    a,b=x,z
    for _ in range(12): p,n=_ins(a,z=b,d=d); a+=x-p[0]; b+=z-p[2]
    return float(p[1])
def frame_at(P,N,along=(1,0,0)):
    """columns: along, upwards in the surface, into the cabin"""
    n=-N; e=unit(np.asarray(along,float)-n*np.dot(along,n)); u=np.cross(n,e); R=np.stack([e,u,n],1); return R if u[2]>=0 else R@np.diag([-1,-1,1])
def mount(m,x,y,mat,scale=None,h=0.,along=(1,0,0)): P,N=ins(x,y=y); R=frame_at(P,N,along); q=m.xf(R,P-N*h); (tadd(mat,q,scale) if scale else add(mat,q)); return P,-N,R
def face(m,toward): c=np.asarray(toward,float); return m if ((c-m.P)*m.N).sum()>0 else m.flip()
def box(mat,x0,x1,y0,y1,z0,z1,bev=.004,scale=11.): m=bbox(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(abs(x1-x0),abs(y1-y0),abs(z1-z0)),bev=bev); (tadd(mat,m,scale) if scale else add(mat,m))
# ------------------------------------------------------------------------------------------------ lining
X0=1.24
OVX=(float(OVH_F[0]),float(AFT_O[0]))                                        # overhead panels: front and rear edge
def ovz(x):
    """height of the overhead panels at x"""
    return float(OVH_F[2]+(x-OVH_F[0])*np.tan(np.radians(OVH_TILT))) if x<AFT_F[0] else float(AFT_F[2]+(x-AFT_F[0])*np.tan(np.radians(AFT_TILT)))
def sheet(d,us,vs,reg,holes):
    """lining at depth d, seen from the cabin.  Where the skin bends more sharply than the depth allows, the sheet folds over itself and some triangles face outwards (the game does not draw those: black holes); they are turned round, and the light falls on every point as the skin there lies"""
    m=trim(Lin(d),us,vs,reg,holes,eps=1e-3); m.N=-fd_normal(F,m.UV[:,0],m.UV[:,1],1e-3,(us[0],us[-1]),(vs[0],vs[-1])); a,b,c=(m.P[m.F[:,k]] for k in range(3)); k=(np.cross(b-a,c-a)*m.N[m.F].sum(1)).sum(1)<0; m.F[k]=m.F[k][:,::-1]; return m
def frames(region,belt,cut=(),line=(),LIN=None,h=.016):
    """window frames, posts, window lining and the ceiling in front as one smooth surface (region), belt = the part in the colour of the window lining; seals of the panes"""
    global FAIR; cut=[p for g in cut for p in(g.geoms if hasattr(g,'geoms') else [g]) if p.area>1e-3]; region=max(region.geoms,key=lambda g:g.area) if hasattr(region,'geoms') else region
    FAIR=liner.Liner(F,[np.asarray(pane(i)) for i in PANES],region,LIN or Lin(D),us=(float(Ux(1.2)),float(Ux(REAR+.1))),cut=cut,lines=line,h=h); tadd('trim_frame',FAIR.part(belt),11.); tadd('trim_light',FAIR.part(belt,True),11.)
    for sd in(1,-1):
        for i in PANES: q=pane(i)*[1,sd]; P,N,W=ring3(q); G=np.stack([P-N*d+W*g for d,g in((.020,-.004),(.0262,-.0105),(.0345,-.0135))],1); m=grid(G,cu=True); c=P.mean(0)-N.mean(0)*.3; add('rubber_black',m if ((c-m.P)*m.N).sum()>0 else m.flip())
def lined(U,ph):
    """points of the skin moved inwards to the lining (smooth surface where there is one), skin normals"""
    P,N=F(U,ph),fd_normal(F,U,ph); h=[FAIR.depth(p,n) if FAIR is not None else None for p,n in zip(P,N)]; return P-N*np.array([D if k is None else k for k in h])[:,None],N
def smooth_line(q,n=260,sg=5.):
    """curve through points (U,phi) without corners"""
    from scipy.ndimage import gaussian_filter1d as gf; k=np.array([1.,.01]); c=curve(np.asarray(q)*k,n); g=gf(c,sg,axis=0,mode='nearest'); g[0],g[-1]=c[0],c[-1]; return g/k
def molding(P,N,w=.008,h=.0028,mat='trim_grey'):
    """flat strip along points of a surface; N = normals towards the cabin"""
    m=sweep(np.array([[p+n*k+unit(np.cross(n,t))*q for q,k in((-w,-.001),(-w+.0015,h),(w-.0015,h),(w,-.001))] for p,n,t in zip(P,N,np.gradient(P,axis=0))]),None,closed=False); tadd(mat,face(m,(2.7,0,.4)),11.)
def edge(z):
    """front edge of the side lining at the height z, direction of the lining there (aft)"""
    zs=z
    for _ in range(12): x=1.915+.010*(zs-.045)/.415; p,n=_ins(x,z=zs); zs+=z-p[2]
    a=_ins(x-.02,z=zs)[0]; b=_ins(x+.02,z=zs)[0]; return p,unit(b-a)
UND=.016
def under(b,t): n=unit(np.cross(t,[0,0,1.])); return b+t*UND+n*(.0012 if n[1]>0 else -.0012)          # a little further, behind the lining: no gap at the joint
def behind(x,z,d=.074):
    """point of the inner side of the skin at (x,z), d below it"""
    a,b=x,z
    for _ in range(14): p,n=_ins(a,z=b,d=d); a+=x-p[0]; b+=z-p[2]
    return p
def lining():
    us=Ux(np.linspace(X0,REAR+.03,130)); lim=lambda x: phi_at_z(np.asarray(x,float),FLOOR-.05); vs=np.linspace(-130,130,176); holes=[Polygon(offset_uvphi(pane(i)*[1,sd],.046)) for sd in(1,-1) for i in PANES]
    xs=np.linspace(X0,REAR+.03,70); lo=lim(xs); body=Polygon(np.r_[np.c_[Ux(xs),lo],np.c_[Ux(xs),-lo][::-1]])
    sp=lambda *q: [(float(Ux(x)),float(phi_at_z(x,z))) for x,z in q]; a=[lin_uv(x,y) for x,y in((2.19,0.),(2.19,.20),(2.215,.38),(2.29,.53),(2.43,.655))]+sp((2.62,1.00),(2.95,1.02),(3.25,1.00),(3.375,.90),(3.42,.72)); a[0]=(a[0][0],0.); a=smooth_line(np.r_[np.array(a)[::-1]*[1,-1],a[1:]],361,6.); a=a[180:]; a[0,1]=0.
    lowz=lambda x: .24+max(0,x-2.2)*.05; low=sp((3.42,.50),*[(x,lowz(x)) for x in np.linspace(3.36,1.70,60)]); pf=float(phi_at_z(1.60,.24)); two=lambda R: Polygon(R).union(Polygon(np.array(R)*[1,-1])).buffer(0); fr=(float(Ux(X0-.02)),0.); fp=(float(Ux(X0-.02)),pf)
    belt=two([fr]+[tuple(q) for q in a]+low+[fp]); region=two([fr]+[(float(Ux(2.84)),0.)]+[lin_uv(2.84,y) for y in(.12,.24,.36,.48,.56)]+sp((2.96,1.065),(3.25,1.04),(3.41,.93),(3.455,.72))+sp((3.455,.50),(3.39,.28))+low[1:]+[fp]).union(belt).intersection(body); belt=belt.union(two([(float(Ux(2.0)),float(phi_at_z(2.0,.45)))]+sp((3.30,.45),(3.30,.20),(2.0,.20)))); g=.0025; wall=body.difference(region); zs=.50
    top=Polygon([(us[0],-1)]+[(float(Ux(x)),float(phi_at_z(x,zs))) for x in np.linspace(1.6,REAR+.1,24)]+[(float(Ux(x)),-float(phi_at_z(x,zs))) for x in np.linspace(REAR+.1,1.6,24)])
    c=[(OVX[0]+.03,-.325),(OVX[1]-.03,-.325),(OVX[1]-.03,.325),(OVX[0]+.03,.325)]; ov=[np.array(p)+(np.array(q)-p)*t for p,q in zip(c,c[1:]+c[:1]) for t in np.linspace(0,1,9)[:-1]]; cut=[Polygon([lin_uv(x,y) for x,y in ov]).buffer(0),Polygon([(float(Ux(1.0)),-130),(float(Ux(1.50)),-130),(float(Ux(1.50)),130),(float(Ux(1.0)),130)])]; holes=holes+cut[:1]
    lo_,up_=[(float(Ux(x)),float(phi_at_z(x,.045))) for x in np.linspace(X0-.01,1.915,16)],[(float(Ux(x)),float(phi_at_z(x,min(.46,float(z_top(x))-.09)))) for x in np.linspace(1.925,1.56,10)]; q=np.array(lo_+up_+[(float(Ux(1.50)),0.),(float(Ux(X0-.01)),0.)]); cut+=[Polygon(q*[1,k]).buffer(0) for k in(1,-1)]; holes=holes+cut[2:]                        # nothing between the instrument panel and the windshield: it would stand in front of the panel corners
    for mat,reg in(('trim_light',wall.intersection(top)),('trim_side',wall.difference(top.buffer(g)))): tadd(mat,sheet(D,us,vs,reg,holes),11.)
    add('black_plastic',sheet(D-.006,us[::2],vs[::2],wall.buffer(.004),holes)); add('black_plastic',sheet(.068,us[::2],vs[::2],cut[0].buffer(.03),[]));  frames(region,belt,cut,[np.r_[a[::-1]*[1,-1],a[1:]]])
    # behind the instrument panel: backing just inside the skin limit, so that every cut edge of panels and closings ends on a surface
    ub,vb=Ux(np.linspace(1.50,2.06,60)),np.linspace(-112,112,190); fr=[(float(Ux(x)),float(phi_at_z(x,z))) for x,z in((2.05,.030),(2.05,.44),(1.93,.47),(1.80,min(.47,float(z_top(1.80))-.07)),(1.66,float(z_top(1.66))-.05))]; fr=Polygon(fr+[(float(Ux(1.52)),float(phi_at_z(1.52,float(z_top(1.52))-.05))),(float(Ux(1.52)),float(phi_at_z(1.52,.030)))]).buffer(0)
    lo=Polygon([(float(Ux(x)),float(phi_at_z(x,z))) for x,z in((2.05,.030),(2.05,.36),(1.90,.36),(1.60,.36),(1.60,.030))]).buffer(0); win=[Polygon(offset_uvphi(pane(i),.030)) for i in(1,2)]
    for k in(1,-1):
        fl=lambda g: Polygon(np.array(g.exterior.coords)*[1,k]) if k<0 else g
        tadd('soft_black',trim(Lin(.0656),ub,vb,fl(fr.difference(lo)),[fl(w) for w in win],eps=1e-3).flip(),9.); tadd('trim_frame',trim(Lin(.0656),ub,vb,fl(fr.intersection(lo)),[fl(w) for w in win],eps=1e-3).flip(),11.)
    q=np.r_[a[::-1]*[1,-1],a[1:]]; molding(*FAIR.along(q))                       # joint of the window lining and the ceiling
    for sd in(-1,1): xs=np.linspace(1.925,3.36,60); U,ph=Ux(xs),sd*np.array([float(phi_at_z(x,lowz(x))) for x in xs]); P,N=lined(U,ph); molding(P,-N)
    for x in(3.13,):
        pm=float(phi_at_z(x,1.05)); ph=np.linspace(-pm,pm,70); U=np.full(70,Ux(x)); P,N=F(U,ph),fd_normal(F,U,ph); m=sweep([np.array([p+np.array([dx,0,0])-n*dz for dx,dz in((-.014,D),(-.010,D+.005),(.010,D+.005),(.014,D))]) for p,n in zip(P,N)],None,closed=False); tadd('trim_grey',face(m,(2.9,0,.3)),11.)
def overhead_housing():
    """frame around the overhead panels and the walls up to the ceiling"""
    hw=OVH_W/2000; xs=np.r_[np.linspace(OVX[0],AFT_F[0],14),np.linspace(AFT_F[0]+.02,OVX[1],9)]; ys=np.linspace(-hw,hw,15); loop=[(x,hw) for x in xs]+[(OVX[1],y) for y in ys[::-1][1:-1]]+[(x,-hw) for x in xs[::-1]]+[(OVX[0],y) for y in ys[1:-1]]; G=[]
    for x,y in loop:
        ox=(-1 if x<=OVX[0]+1e-6 else 1 if x>=OVX[1]-1e-6 else 0); oy=(np.sign(y) if abs(y)>=hw-1e-6 else 0); z=ovz(x); o=np.array([ox,oy,0.]); p=np.array([x,y,z]); t=.014 if ox>=0 else .010; up=lin_z(x+ox*t,y+oy*t)+.012; up=max(up,z+.004)
        G.append([p+o*.0005+[0,0,.004],p+o*.0005+[0,0,-.0035],p+o*.002+[0,0,-.005],p+o*(t-.002)+[0,0,-.005],p+o*t+[0,0,-.003],[x+ox*(t+(.010 if ox>=0 else 0.)),y+oy*(t+.012),up]])
    m=grid(np.array(G),cu=True); c=m.P.mean(0); tadd('trim_grey',m if (m.N[:,2]).sum()<0 else m.flip(),11.)
    add('black_plastic',bbox((AFT_F[0]-.003,0,AFT_F[2]+.012),(.060,OVH_W/1000-.002,.003),rot((0,1,0),-(OVH_TILT+AFT_TILT)/2),bev=0))          # behind the joint of the two panels
    for sx in(-1,1):                                                         # quarter-turn locks of the hinged panels
        for x in(2.20,2.60,2.76,2.98): add('metal_dark',cyl((x,sx*(hw+.007),ovz(x)-.004),(x,sx*(hw+.007),ovz(x)-.0072),.0042,n=14))
def ceiling():
    """lamps, loudspeakers, air outlets, assist handles, sun visors, escape rope lids"""
    for sd in(-1,1):
        mount(prism(rrect(0,0,.17,.085,.02),0,.012,bev=.004,holes=[rrect(0,0,.140,.055,.012)]),3.21,sd*.30,'trim_grey',11.); mount(prism(rrect(0,0,.142,.057,.012),0,.007),3.21,sd*.30,'dome_light')                                                  # dome light
        mount(prism(rrect(0,0,.17,.17,.02),0,.010,bev=.004),2.86,sd*.66,'trim_grey',11.); mount(turned([(0,.0101),(.062,.0101),(.062,.011),(0,.011)],36),2.86,sd*.66,'grille',30.)                                                              # loudspeaker
        mount(turned([(0,0),(.034,0),(.034,.006),(.029,.011),(.021,.012),(.019,.006),(0,.006)],36),2.56,sd*.61,'black_plastic'); mount(turned([(0,.005),(.011,.005),(.013,.014),(.009,.018),(0,.018)],24),2.56,sd*.61,'metal_dark')              # air outlet
        P,n,R=mount(turned([(0,0),(.026,0),(.026,.008),(.022,.012),(0,.012)],36),2.42,sd*.60,'black_plastic'); d=unit(np.array([2.16,sd*.55,.10])-P-n*.03); add('black_plastic',cyl(P+n*.014,P+n*.016+d*.048,.013,.019)); add('lens_reading',cyl(P+n*.016+d*.0482,P+n*.016+d*.0492,.0165))   # reading lamp
        a,Na=ins(2.240,y=sd*.632); b,Nb=ins(2.362,y=sd*.722); pts=[a+Na*.004,a-Na*.020,a*.84+b*.16-Na*.032,b*.84+a*.16-Nb*.032,b-Nb*.020,b+Nb*.004]; add('soft_black',hose(pts,.0075,34,14)); [add('black_plastic',cyl(p+n*.002,p-n*.008,.015,.012)) for p,n in((a,Na),(b,Nb))]        # assist handle
        # sun visor on its rail along the upper edge of the windshield
        P=[ins(2.150+.150*t+.01*t*t,y=sd*(.372+.205*t)) for t in np.linspace(0,1,14)]; G=[]
        for p,n in P: tt=unit(P[-1][0]-P[0][0]); u=np.cross(tt,n); u=u if u[0]>0 else -u; G.append((p-n*.022,n,u))
        for h0,h1,mat,th in((-.004,.095,'visor',.0032),(-.010,.004,'black_plastic',.008)): m=sweep(np.array([np.array([p+u*h0-n*th/2,p+u*h1-n*th/2,p+u*h1+n*th/2,p+u*h0+n*th/2]) for p,n,u in G]),None); add(mat,m if m.volume()>0 else m.flip())
        for i in(2,-3): p,n,u=G[i]; add('metal_dark',cyl(p-u*.003+n*.018,p-u*.003-n*.006,.007))
        # lid of the escape rope over the sliding window, joints of the ceiling
        P,N=ins(2.62,z=1.07,sd=sd,d=D+.002); R=frame_at(P,N); tadd('trim_side',prism(rrect(0,0,.30,.085,.012),0,.004,bev=.0015).xf(R,P),11.); add('black_plastic',prism(rrect(0,-.028,.060,.014,.005),.003,.0055,bev=.001).xf(R,P))
        P,N=ins(3.27,z=1.06,sd=sd,d=D+.002); R=frame_at(P,N); tadd('trim_side',prism(rrect(0,0,.17,.12,.012),0,.004,bev=.0015).xf(R,P),11.)
def window_details():
    for sd in(-1,1):
        # sliding window: crank under its sill, lock lever at the rear frame
        p,N=ins(2.30,z=.285,sd=sd,d=D+.004); n=-N; R=frame_at(p,N); add('black_plastic',prism(rrect(0,0,.075,.055,.012),-.012,.008,bev=.003).xf(R,p)); add('metal',cyl(p,p+n*.030,.009)); q=p+R@np.array([-.085,.012,.030]); add('metal_dark',beam(p+n*.030,q,.014,.009)); add('knob_dark',cyl(q-n*.004,q+n*.036,.0115,.0135))
        p,N=ins(2.645,z=.80,sd=sd,d=D+.018); n=-N; q,M=ins(2.625,z=.67,sd=sd,d=D+.020); add('black_plastic',prism(rrect(0,0,.030,.070,.010),-.02,.006,bev=.002).xf(frame_at(p,N),p)); add('metal',cyl(p,p+n*.022,.008)); add('lever_black',hose([p+n*.018,p*.7+q*.3+n*.024,q+n*.022],.008,16,12)); add('red_plastic',ellipsoid(q+n*.022,(.011,.011,.013),14,10))
        # air slot along the sills
        for xa,xb,za,zb in((2.16,2.42,.375,.265),(2.66,3.16,.335,.405)):
            for off in(-.006,.002): add('black_plastic',tube(np.array([ins(x,z=za+(zb-za)*(x-xa)/(xb-xa)+off,sd=sd,d=D+.001)[0] for x in np.linspace(xa,xb,20)]),.0018,6))
        if sd not in HEADSETS: continue                                          # headset on its hook behind the rear window
        p,n=ins(3.335,z=.86,sd=sd); R=np.stack([[1,0,0],np.cross(-n,[1,0,0]),-n],1); R[:,1]=unit(R[:,1]); R[:,1:2]*=np.sign(R[2,1]); c=p-n*.045; add('black_plastic',cyl(p,p-n*.05,.008)); add('black_plastic',cyl(p-n*.045,p-n*.052,.014)); a=np.radians(np.linspace(-105,105,30)); arc=np.array([[.078*np.sin(t),.086*np.cos(t)-.084,0] for t in a])@R.T+c; add('black_plastic',tube(arc,.0055,10)); add('leather_dark',tube(arc[8:22],.0095,10))
        for s in(-1,1): q0=(np.array([[s*.075,-.107,0],[s*.079,-.122,0]])@R.T)+c; add('black_plastic',tube(q0,.004,8)); ax=R@[s,0,0]; k=R@np.array([s*.079,-.122,0])+c; add('black_plastic',ellipsoid((0,0,0),(.016,.036,.028),20,12).xf(R,k+ax*.006)); add('leather_dark',ellipsoid((0,0,0),(.013,.038,.031),20,12).xf(R,k-ax*.010))
        add('metal_dark',hose([R@[-.079,-.145,.0]+c,R@[-.072,-.18,-.0]+c,R@[-.03,-.20,.01]+c],.0022,16,6)); add('black_plastic',ellipsoid(R@[-.022,-.201,.012]+c,(.010,.008,.008),12,8)); add('rubber_black',hose([R@[.081,-.155,0]+c,R@[.086,-.25,-.01]+c,R@[.05,-.34,-.02]+c,R@[.086,-.44,-.02]+c],.0028,40,6))
# ------------------------------------------------------------------------------------------------ glareshield
HL=.523                                                                      # height of its lip
TAIL=[(2.036,.650,.5215),(2.055,.688,.518),(2.063,.725,.513),(2.064,.765,.508),(2.060,.805,.504)]                 # its outer end turns into the foot of the post and disappears behind the lining
HH=[.094,.094,.086,.085,.076]                                                # depth of its front edge from the middle to the outer end
SZ=.388                                                                      # height of its underside at the front edge of the side lining
RISE=lambda t: t*(1.4-.4*t)                                                  # how the underside of the glareshield rises along the lining to its outer end
def lip_line():
    ei,eo,f,v=GS['r']; o=lambda e,k=.007: tuple(np.r_[(e-f*k)[:2],HL])
    return np.array([(MCP_TOP[0]-.007,0.,HL),(MCP_TOP[0]-.007,.22,HL),(MCP_TOP[0]-.007,.385,HL),(MCP_TOP[0]-.004,.4095,HL)]+[o(ei+(eo-ei)*t) for t in(.06,.35,.7,.96)]+TAIL)
def glareshield():
    n=180; P,N,W=ring3(pane(1)); j=sorted([i for i in range(len(P)) if P[i,2]<.60 and W[i,2]<-.15 and P[i,1]>.085],key=lambda i:P[i,1]); B1=(P-N*.085+W*.040)[j]
    LIP=lip_line(); B=np.vstack([[B1[0][0]-.012,0,B1[0][2]],B1[::3],[(2.022,.812,.448),(2.040,.838,.482),(2.050,.862,.496)]]); B=B[np.r_[True,np.linalg.norm(np.diff(B,axis=0),axis=1)>.012]]; B=curve(B,n); A=curve(LIP,n); T=[]; w=np.clip((A[:,1]-.69)/.06,0,1); w=w*w*(3-2*w); B[:,2]+=(np.maximum(B[:,2],A[:,2]+.004)-B[:,2])*w
    for a,b in zip(A,B):
        d=b-a; Lh=np.hypot(d[0],d[1]); fw=np.r_[d[:2]/Lh,0] if Lh>.012 else fw; r=min(.012,Lh*.13); k=min(1.,Lh/.10); T.append([a+fw*min(.055,Lh*.45)+[0,0,-.0135*k],a+fw*min(.012,Lh*.2)+[0,0,-.0135*k]]+[a+fw*(r-r*np.cos(t))+np.array([0,0,-r+r*np.sin(t)]) for t in np.linspace(-.9,np.pi/2,10)]+[a+fw*r+(b-a-fw*r)*t+np.array([0,0,1])*(np.sin(np.pi*t)*.010*min(1,Lh/.35)**2) for t in np.linspace(0,1,30)[1:]])
    G=np.array(T); m=grid(np.concatenate([G[::-1]*[1,-1,1],G[1:]])); tadd('glareshield',m if m.N[:,2].mean()>0 else m.flip(),9.)
    K=curve(LIP,150); t=np.gradient(K[:,:2],axis=0); nr=np.c_[t[:,1],-t[:,0]]; nr/=np.linalg.norm(nr,axis=1,keepdims=True); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K[:,:2],axis=0),axis=1))]; sy=lambda y: np.interp(y,K[:,1],s); k1,k2=sy(.41),sy(.62); hh=np.interp(s,[0,k1-.004,k1+.004,k2,s[-1]],HH); of=np.interp(s,[0,k1,k2,k2+.03,s[-1]],[.0125,.0125,.012,.010,.008]); f=[]; global SOF; SOF=[]
    for p,n_,h,o in zip(K,nr,hh,of):
        v=np.r_[n_,0]; SOF.append(p-v*.012+[0,0,-h-.0085]); f.append([p-v*.010+[0,0,-.012],p-v*.001+[0,0,-.013],p+v*o+[0,0,-h],p+v*(o-.004)+[0,0,-h-.006],p-v*.012+[0,0,-h-.0085]])
    f=np.array(f); m=grid(np.concatenate([f[::-1]*[1,-1,1],f[1:]])); tadd('soft_black',m if m.N[:,0].mean()>0 else m.flip(),9.)
    for sd in(-1,1): add('flood_light',sweep([np.array([p+np.r_[-v*.020,0]+[dx,0,-h-.0125+dz] for dx,dz in((-.005,0),(-.004,-.002),(.004,-.002),(.005,0))])*[1,sd,1] for p,v,h in list(zip(K,nr,hh))[:int(np.searchsorted(s,k1-.035))]],None,closed=False))
def front():
    pn={p.name:p for p in panels}; mn=pn['main']; mp=lambda x,y: mn.P(x+MIP_W/2,y,-1.6); KB=np.array(SOF); sK=np.r_[0,np.cumsum(np.linalg.norm(np.diff(KB,axis=0),axis=1))]
    for sd,sx in SDS:
        q=pn['clk_'+sx]; ck_=lambda t,y,z=-1.6: q.P(t if sd>0 else q.w-t,y,z)*[1,sd,1]; f1=lambda y: float(np.interp(y,KB[:,1],sK)); L=sK[-1]
        # cheek: smooth surface from the clock panel to the front edge of the side lining
        H=q.h; zt=ck_(112,0)[2]; m1=np.array([1,sd,1])
        def across(t,n=9):
            a=ck_(112,H*t); b,T1=edge(float(a[2])); l=np.linalg.norm(b-a); u=np.linspace(0,1,n)[:,None]; T0=unit((b-a)*.8+T1*l*.2); return np.r_[a*(2*u**3-3*u*u+1)+T0*l*(u**3-2*u*u+u)+b*(3*u*u-2*u**3)+T1*l*(u**3-u*u),under(b,T1)[None]]
        tz=float(np.interp(_ins(1.915+.010*(.24-.045)/.415,z=.24)[0][2],[ck_(112,H)[2],zt],[1,0])); lay=lambda ts: np.array([across(t) for t in ts])
        for mt,ts in(('trim_frame',np.linspace(0,tz,4)),('trim_side',np.linspace(tz,1,6))): m=grid(lay(ts)*m1); tadd(mt,m if m.N[:,0].mean()>0 else m.flip(),11.)
        p=across(tz,14); n=unit(np.cross(np.gradient(p,axis=0),[0,0,1.])); n*=np.sign((n*[1,-1,0]).sum()); molding(p*m1,n*m1)
        low=lay([1.]); c1=[ck_(t,H) for t in np.linspace(0,112,5)]+[low[0][k] for k in(2,5,8)]; bot=np.array([[p,p+np.array([.012,0,-.012]),[p[0]+.030,p[1],-.055]] for p in c1]); m=grid(bot*[1,sd,1]); tadd('trim_grey',m if m.N[:,0].mean()>0 else m.flip(),11.)
        # filler above the bevelled corner of the main panel, the clock panel and the cheek, up to the underside of the glareshield
        top=across(0.); lo_=np.array([mp(592,46),mp(616,69),mp(640,92),mp(671,122),ck_(0,0),ck_(28,0),ck_(56,0),ck_(84,0),*top]); x_=np.linspace(1.712,1.900,len(lo_)-3); zu=np.interp(x_,[1.712,1.80,1.900],[.350,.352,SZ-.004]); up_=np.array([mp(592,40)]+[behind(x,z) for x,z in zip(x_,zu)]+[edge(SZ)[0],under(*edge(SZ))]); up_[:,1]=np.minimum(up_[:,1],lo_[:,1]+.004)
        t=np.linspace(0,1,5)[:,None,None]; m=grid((lo_*(1-t)+up_*t+[.002,0,0])*m1); tadd('trim_frame',m if m.N[:,0].mean()>0 else m.flip(),11.)
        # underside of the glareshield: from its lower edge to the top of the main panel, to the filler and to the side lining
        L=sK[-1]; mq=lambda x,y: mn.P(x+MIP_W/2,y,.8); e0=edge(SZ)[0]; T=[(0.,mq(0,2.5)),(f1(.30),mq(300,2.5)),(f1(.52),mq(545,3.)),(f1(.565),mq(592,44))]; n_=up_.shape[0]
        for k in range(1,n_-1): d=lo_[k]-up_[k]; n=unit(np.cross(up_[k+1]-up_[k-1],d)); n*=np.sign(n[0]-n[1]); T.append((f1(.572)+(f1(.645)-f1(.572))*k/(n_-2),up_[k]+[.002,0,0]+n*.0008+unit(d)*.004))
        for v in np.linspace(f1(.655),L-.003,18):                                # straight across to the lining, rising to the end of the glareshield
            p=np.array([np.interp(v,sK,KB[:,k]) for k in range(3)]); t=(v-f1(.655))/(L-.003-f1(.655)); u=t; x=(e0[0]+.004)*(1-u)+(p[0]-.004)*u; z=SZ+(p[2]-.002-SZ)*RISE(t); c=np.array([x,lin_y(x,z),z]); T.append((v,c+unit(p-c)*.0008 if c[1]>p[1] else p+[-.004,.004,.003]))
        ks=np.maximum.accumulate(np.array([k for k,_ in T])+np.arange(len(T))*1e-6); Tp=np.array([p for _,p in T]); ss=np.unique(np.r_[np.linspace(0,L,70),ks]); A_=np.stack([np.interp(ss,sK,KB[:,k]) for k in range(3)],1); B_=np.stack([np.interp(ss,ks,Tp[:,k]) for k in range(3)],1)
        sag=np.clip((f1(.66)-ss)/(f1(.66)-f1(.59)),0,1)[:,None]*[0,0,-.014]                     # below the inner edge of the windshield frame
        g=np.stack([A_+(B_-A_)*t+sag*np.sin(np.pi*t) for t in np.linspace(0,1,9)],1)*m1; m=grid(g); tadd('soft_black',m if m.N[:,2].mean()<0 else m.flip(),9.)
        # footwell: lid under the panels, partition to the electronics bay, heel plate, front wall
        k=pn['kick_'+sx]; zb=float(k.P(10,KICK_H)[2])-.006; xb=float(k.P(10,KICK_H)[0]); box('soft_black',1.27,xb-.004,sd*.258,sd*.92,zb-.004,zb+.004,.001,9.); tadd('trim_grey',prism([(xb-.016,zb-.030),(xb+.006,zb-.030),(xb+.010,zb+.004),(xb-.012,zb+.012)],0,.41,o=(0,.6725 if sd>0 else -.2625,0),ex=(1,0,0),ey=(0,0,1),bev=.003),11.)
        box('floor_studs',1.42,1.90,sd*(SEAT_Y-.23),sd*(SEAT_Y+.23),FLOOR,FLOOR+.008,.002,12.5); tadd('soft_black',bbox((1.33,sd*.55,-.22),(.012,.66,.56),rot((0,1,0),-14),bev=.001),8.)
    mn.put(slab(1500,350,-40,-36,1,0),MIP_W/2,MIP_H/2+2,'black_plastic'); add('black_plastic',bbox((1.796,0,.058),(.030,1.35,.018),bev=.002)); add('soft_black',bbox((1.70,0,-.10),(.006,.52,.36),bev=0)); b=pn['bay']; b.put(slab(BAY_W-8,BAY_H-8,-46,-42,1,0),BAY_W/2,BAY_H/2,'black_plastic')
    for sd in(-1,1):                                                         # sides of the electronics bay down to the floor
        y=sd*(BAY_W/2000+.001); z=lambda x: BAY_TOP[2]-(x-BAY_TOP[0])*C(BAY_TILT)/S(BAY_TILT)-.002; xe=float(b.P(0,BAY_H)[0]); tadd('trim_grey',prism([(1.70,.015),(1.808,.015),(1.808,z(1.808)),(xe+.002,z(xe)),(xe+.002,FLOOR),(1.40,FLOOR),(1.40,.015)],-.004,.004,o=(0,y,0),ex=(1,0,0),ey=(0,0,1),bev=.0015),11.)
        tadd('trim_grey',bbox((xe+.001,sd*(BAY_W/4000+STAND_W/4000),(z(xe)+FLOOR)/2),(.006,(BAY_W-STAND_W)/2000+.008,z(xe)-FLOOR),bev=.0015),11.)
def bodies():
    """bodies of the control stand and of the aft pedestal"""
    st=lambda x: STAND_Z-(x-STAND_X0)*C(88.)/S(88.)-.0065
    for sd in(-1,1):
        x0,x1=STAND_X0-.004,STAND_X1+.004; tadd('trim_grey',prism([(x0,st(x0)+.004),(x1,st(x1)+.004),(x1,FLOOR),(x0,FLOOR)],-.005,.005,o=(0,sd*(STAND_W/2000-.006),0),ex=(1,0,0),ey=(0,0,1),bev=.002),11.); add('metal_dark',cyl((STAND_X0+.150,sd*.120,STAND_Z-.10),(STAND_X0+.150,sd*.1275,STAND_Z-.10),.030))
        a,b=PED_O[0]-.004,PED_O[0]+PED_H*.001+.004; w=PED_W/2000+.003; tadd('trim_grey',prism([(a,PED_O[2]-.003),(b,PED_O[2]-.003-(b-a)*C(PED_TILT)),(b,FLOOR),(a,FLOOR)],-.005,.005,o=(0,sd*w,0),ex=(1,0,0),ey=(0,0,1),bev=.003),11.); tadd('trim_grey',bbox((a+.001,sd*(STAND_W/4000+w/2),(PED_O[2]+FLOOR)/2-.002),(.008,w-STAND_W/2000+.01,PED_O[2]-FLOOR-.002),bev=.002),11.); tadd('floor_metal',bbox(((a+b)/2,sd*(w+.007),FLOOR+.05),(b-a-.01,.004,.09),bev=.0015),8.)
    b=PED_O[0]+PED_H*.001+.004; zb=PED_O[2]-.003-(PED_H*.001)*C(PED_TILT); tadd('trim_grey',bbox((b,0,(zb+FLOOR)/2),(.010,PED_W/1000+.014,zb-FLOOR),bev=.003),11.); add('black_plastic',bbox((STAND_X0+.19,0,-.30),(.35,.225,.30),bev=.002)); add('black_plastic',bbox((PED_O[0]+.28,0,PED_O[2]-.075),(.54,.44,.004),rot((0,1,0),2.),bev=.001))
    # hand microphone and foot rail at the rear face
    add('black_plastic',bbox((b+.012,-.13,-.22),(.016,.05,.09),bev=.004)); add('black_plastic',bbox((b+.030,-.13,-.215),(.026,.055,.075),bev=.010)); add('metal_dark',cyl((b+.043,-.13,-.20),(b+.0445,-.13,-.20),.017)); add('rubber_black',hose([(b+.03,-.13,-.255),(b+.045,-.10,-.33),(b+.03,-.04,-.36),(b+.02,.0,-.27),(b+.006,.02,-.22)],.0035,36,8))
# ------------------------------------------------------------------------------------------------ side ledges
ZL=.135; YL=.768                                                            # height of the ledge, its inner edge
def yin(x): return float(np.interp(x,[1.84,2.28,2.34,2.96],[YL,YL,.835,.835]))
def ledge(sd,sx):
    X=np.unique(np.r_[np.linspace(1.845,2.28,9),np.linspace(2.28,2.34,5),np.linspace(2.34,2.96,10)]); g=[]; r=.016
    for x in X: yi=yin(x); yw=max(yi+.045,lin_y(x,ZL)+.012); g.append([[x,sd*a,b] for a,b in [(yi+.012,FLOOR),(yi+.004,-.10),(yi,ZL-r-.012),(yi,ZL-r)]+[(yi+r-r*np.cos(t),ZL-r+r*np.sin(t)) for t in np.linspace(.2,np.pi/2,7)]+[(yi+.040,ZL),(yw,ZL+.001)]])
    m=grid(np.array(g)); tadd('trim_grey',m if m.N[:,2].mean()>0 else m.flip(),11.)
    for i,s in((-1,1),(0,-1)): Lp=np.array(g[i]+[[X[i],g[i][-1][1],FLOOR]]); c=cap_loop(Lp); tadd('trim_grey',c if c.N[:,0].mean()*s>0 else c.flip(),11.)
    x0=2.005; w,H=300.,900.; o=np.array([x0,(YL if sd>0 else -YL-w/1000),ZL+.0046]); p=BP('side_'+sx,o,(0,1.,0),(1.,0,0),w,H,3.4,rough=.55); X_=(lambda t:t) if sd>0 else (lambda t:w-t); lim=lambda y,m=16.: min(w-2,(lin_y(x0+y*.001,ZL+.006)-YL)*1000-m); inn=lambda y: max(6.,(yin(x0+y*.001)-YL)*1000+9.)
    def mod(ya,yb,scr=2):
        ys=np.linspace(ya,yb,7); q=[(X_(inn(y)),y) for y in ys]+[(X_(lim(y)),y) for y in ys[::-1]]; p.poly_mod(q,[(X_(inn(ya)+7),ya+7),(X_(lim(ya)-7),ya+7),(X_(inn(yb)+7),yb-7),(X_(lim(yb)-7),yb-7)] if scr else (),r=1.)
    mod(4,252); mod(256,470); mod(474,640); mod(644,890)
    # tiller: hand wheel of the nose wheel steering (captain only)
    ty=172.; tx=X_((inn(ty)+lim(ty))/2)
    if sd<0:
        p.c.drawCircle(tx,ty,40,p.paint(0x23282D)); p.arc(tx,ty,46,-70,70,LEG,.7); [p.poly([(tx+k*34,ty-36),(tx+k*41,ty-27),(tx+k*30,ty-28)]) for k in(-1,1)]; p.line([(tx,ty-43),(tx,ty-50)],LEG,1.); p.text(tx,ty-58,'NOSE WHEEL\nSTEERING',2.4); nd='Tiller_'+sx; ring=[]
        for t in np.linspace(-118,118,48): q=np.radians(t); R_=38.; cc=np.array([R_*np.sin(q),R_*np.cos(q),46.]); d=np.array([np.sin(q),np.cos(q),0]); k=6.6*(1 if abs(t)<108 else np.sqrt(max(.05,1-((abs(t)-108)/10.5)**2))); ring.append(np.array([cc+d*k*np.cos(f)+np.array([0,0,1])*k*np.sin(f) for f in np.linspace(0,2*np.pi,16,endpoint=False)]))
        p.put(turned([(0,0),(30,0),(30,4),(24,9),(14,12),(14,22),(0,22)],44),tx,ty,'black_plastic'); p.put(join([sweep(np.array(ring),None),turned([(0,20),(13,20),(13,44),(11,48),(0,49)],30),slab(11,36,41,49,3.5,2,cy=20)]+[slab(9,30,42,48,3,1.6).xf(rot((0,0,1),a),(0,0,0)) for a in ()]),tx,ty,'lever_black',nd); p.put(turned([(7.4,0),(8.6,3),(8.6,20),(6.4,24),(0,25)],20).xf(np.eye(3),(0,38,50)),tx,ty,'knob_ivory',nd); anim(nd,'rotate',-p.n,p.P(tx,ty),'controls/tiller',factor=78.); ctl(nd,'controls/tiller','drag','Nose wheel steering tiller',range=[-1,1])
    else: p.put(prism(rr(70,120,5),0,3.4,bev=1.,holes=[rr(58,108,4)]),tx,ty,'panel_plain'); p.put(slab(58,108,.1,.5,3,0),tx,ty,'black_plastic'); p.text(tx,ty-70,'HAND MIC / PENS',2.)
    # cup holder, headset and microphone jacks
    cy=316.; cx=X_((inn(cy)+lim(cy))/2+6); p.put(turned([(34,-6),(44,-6),(44,1.5),(42,3),(36,3),(34.5,1.5),(34,-6)],44),cx,cy,'black_plastic'); p.put(turned([(0,.2),(34,.2),(34,.4),(0,.4)],32),cx,cy,'black_plastic'); jy=412.; jx=X_((inn(jy)+lim(jy))/2)
    for i,t in enumerate(('HEADSET','BOOM MIC','HAND MIC')): x=jx+(i-1)*34; p.put(turned([(3.4,0),(8.6,0),(8.6,2.4),(7.4,3.6),(3.4,3.6)],20),x,jy,'metal_dark'); p.put(turned([(0,.2),(3.4,.2),(3.4,.4),(0,.4)],14),x,jy,'black_gloss'); p.text(x,jy+15,t,1.9)
    # oxygen mask stowage box
    by=557.; bx=X_((inn(by)+lim(by))/2); p.put(prism(rr(138,122,6),0,9,bev=1.8,holes=[rr(112,84,4)]),bx,by,'panel_plain'); p.put(slab(112,84,.1,.6,3,0),bx,by,'black_plastic'); [p.put(slab(54,82,3.,7.2,3,.8),bx+s*28,by,'panel_plain') for s in(-1,1)]; [p.put(slab(19,9,7.,11.6,3,1),bx+s*15,by,'red_plastic') for s in(-1,1)]; p.text(bx,by+68,'OXYGEN MASK',3.) ; p.tog(X_(inn(by)+16),by-20,f'controls/oxy-n100-{sx}','OxyN100_'+sx,None,('100%','NORMAL'),(1,0),'Oxygen mask regulator NORMAL / 100%',ts=1.6,sz=.62); p.push(X_(inn(by)+16),by+26,10,10,None,'b/x/oxy-test-'+sx,'OxyTest_'+sx,'Oxygen mask: press to test',label='TEST',side='b',face=0x8E1512)
    # map and checklist stowage behind the box
    py=768.; px=X_((inn(py)+lim(py))/2); p.put(prism(rr(170,212,8),0,4,bev=1.4,holes=[rr(154,196,5)]),px,py,'panel_plain'); p.put(slab(154,196,.1,.5,5,0),px,py,'black_plastic'); p.put(slab(128,170,.6,5.,2,.4),px,py,'paper'); p.put(slab(132,174,5.,6.4,2,.5),px,py,'lever_black')
    # flight bag between seat and wall, flash light
    box('leather_dark',2.42,2.78,sd*.862,sd*(lin_y(2.42,-.3)-.02),FLOOR+.004,-.20,.012,8.) if lin_y(2.42,-.3)-.02>.90 and False else None
    y=yin(2.12); add('black_plastic',bbox((2.12,sd*(y-.002),-.02),(.05,.012,.13),bev=.003)); add('lever_black',cyl((2.12,sd*(y-.022),-.10),(2.12,sd*(y-.022),.04),.0150)); add('lever_black',cyl((2.12,sd*(y-.022),.04),(2.12,sd*(y-.022),.072),.0165,.0200)); [add('metal_dark',bbox((2.12,sd*(y-.020),z),(.044,.034,.010),bev=.002)) for z in(-.07,.01)]
def floor():
    X=np.linspace(1.26,REAR+.02,34); g=[]
    for x in X: w=lin_y(x,FLOOR)+.03; g.append([[x,w*t,FLOOR] for t in np.linspace(-1,1,15)])
    m=grid(np.array(g)); tadd('carpet',m if m.N[:,2].mean()>0 else m.flip(),6.67)
    for sd in(-1,1):
        for dy in(-.135,.135): tadd('floor_metal',bbox((2.60,sd*SEAT_Y+dy,FLOOR+.006),(.78,.030,.012),bev=.002),8.); add('black_plastic',bbox((2.60,sd*SEAT_Y+dy,FLOOR+.0125),(.76,.010,.002),bev=.0005))
    tadd('floor_studs',bbox((3.24,0,FLOOR+.003),(.40,.56,.006),bev=.002),12.5)
# ------------------------------------------------------------------------------------------------ rear: circuit breaker panels, door
XB=3.235                                                                     # front face of the breaker cabinets behind the seats
CB=dict(l=['ELECTRICAL','AC BUS 1','DC BUS 1','STANDBY','INSTRUMENTS','NAVIGATION','COMMUNICATION','LIGHTING'],r=['FUEL','AC BUS 2','DC BUS 2','BATTERY BUS','FLIGHT CONTROL','AIR CONDITIONING','LANDING GEAR','ENGINE'])
WORDS=('IGN','VLV','CONT','IND','XMTR','PUMP','LTS','FAN','ADC','TCAS','XPDR','VHF','NAV','DEU','CDU','FMC','GPWS','DFDAU','HEAT','TEMP','OXY','PSEU','FCC','MCP','IRS','ACARS','CVR','FIRE','DET','WARN')
def breakers(sd,sx):
    w,H=560.,1180.; ya=.345
    u=np.array([0,-1.,0]); y0=(ya+w/1000) if sd>0 else -ya; p=BP('cb_'+sx,np.array([XB,y0,1.02]),u,(0,0,-1.),w,H,2.4,ts=1.) ; assert p.n[0]<0; r=np.random.default_rng(37+(sd>0)); tl=lambda x,y: x      # seen from the seats (looking aft) the first officer's cabinet is on the left
    ycab=lambda z: lin_y(XB,z)-.004
    for i,t in enumerate(CB[sx]):
        X0_,Y0_=6+(i%2)*275,6+(i//2)*292; W_,H_=272,288; z=1.02-(Y0_+20)*.001; p.mod(X0_,Y0_,W_,H_,screws=3); p.text(X0_+W_/2,Y0_+9,t,4.); m0=[]
        for a in range(8):
            for b in range(6):
                x,y=X0_+24+a*32,Y0_+32+b*44; k=WORDS[int(r.integers(len(WORDS)))]; p.text(x,y-11.5,k,2.6)
                if r.random()<.93: m0.append((x,y))
                else: p.c.drawCircle(x,y,5,p.paint(0x2A3036))
            p.line([(X0_+24+a*32,Y0_+26),(X0_+24+a*32,Y0_+262)],0x8A9095,.5) if a%3==0 else None
        cap=turned([(0,.2),(5.4,.2),(5.4,2.2),(3.6,2.6),(3.6,7.6),(3.0,8.2),(0,8.2)],9); ring=[]
        for x,y in m0: q=cap.copy(); q.P=q.P+[x-X0_-W_/2,Y0_+H_/2-y,0]; ring.append(q)
        p.put(join(ring),X0_+W_/2,Y0_+H_/2,'black_plastic'); p.put(join([(lambda g: Mesh(g.P+[x-X0_-W_/2,Y0_+H_/2-y,0],g.N,g.F,g.UV))(flat_rect(2.6,1.9,8.25)) for x,y in m0]),X0_+W_/2,Y0_+H_/2,'white_paint')
    # cabinet around it
    zs=np.linspace(FLOOR,1.20,24); a=sd*(ya-.012); prof=[(lin_y(XB+.004,z)+.012,z) for z in zs]; out=np.array([(ya-.012,FLOOR)]+[(max(y,ya),z) for y,z in prof]+[(ya-.012,1.20)]); out=out*[sd,1]; out=out if Polygon(out).exterior.is_ccw else out[::-1]; hole=np.array([(ya+.003,-.155),(ya+w/1000-.003,-.155),(ya+w/1000-.003,1.014),(ya+.003,1.014)])*[sd,1]
    tadd('trim_side',prism(out,-.02,0,o=(XB+.002,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0)),11.); box('trim_side',XB+.002,REAR+.01,a,a+sd*.012,FLOOR,1.20,.002); add('black_plastic',bbox((XB-.004,sd*(ya+w/2000),-.27),(.004,.30,.16),bev=.001)); [add('metal_dark',bbox((XB-.0065,sd*(ya+w/2000),-.33+i*.024),(.003,.27,.006),bev=.001)) for i in range(6)]
def rear():
    x=REAR; DYH=.305; DZ=1.335; pg=[(max(.001,lin_y(x,z)+.02) if z<z_top(x)-D-.012 else .001,z) for z in np.linspace(FLOOR,float(z_top(x))-D-.001,50)]; a=np.array(pg); poly=np.r_[a,(a*[-1,1])[::-1]]; hole=rounded_poly([(-DYH,FLOOR+.012),(DYH,FLOOR+.012),(DYH,DZ),(-DYH,DZ)],[.004,.004,.04,.04],n=8)
    tadd('trim_light',prism(poly,-.03,0.,o=(x,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0),holes=[hole]),11.); f=dict(o=(x,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0))
    tadd('trim_side',prism(rounded_poly([(-DYH+.004,FLOOR+.015),(DYH-.004,FLOOR+.015),(DYH-.004,DZ-.004),(-DYH+.004,DZ-.004)],[.004,.004,.036,.036],n=8),-.034,-.004,bev=.004,**f),11.); add('black_plastic',bbox((x+.040,0,.44),(.004,.64,1.84),bev=0))
    tadd('trim_grey',prism(rounded_poly([(-DYH-.026,FLOOR),(DYH+.026,FLOOR),(DYH+.026,DZ+.03),(-DYH-.026,DZ+.03)],[.004,.004,.05,.05],n=8),-.012,.012,bev=.005,holes=[hole],**f),11.)
    for cz,h in((.95,.60),(.10,.86)): tadd('trim_grey',prism(rrect(0,cz,.42,h,.03),0,.004,o=(x+.003,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0),bev=.0015,holes=[rrect(0,cz,.40,h-.02,.024)]),11.)
    yl=-DYH+.055; add('metal',bbox((x-.004,yl,.50),(.014,.052,.20),bev=.004)); add('metal',cyl((x-.008,yl,.53),(x-.050,yl,.53),.010)); add('metal',ellipsoid((x-.060,yl,.53),(.024,.030,.030),22,14)); add('red_plastic',cyl((x-.010,yl,.44),(x-.018,yl,.44),.010)); add('black_gloss',cyl((x+.004,0,1.09),(x-.008,0,1.09),.012)); add('metal',turned([(.012,0),(.018,0),(.018,.004),(.012,.005),(.012,0)],28).xf(np.array([[0,0,-1.],[0,1,0],[1,0,0]]),(x-.002,0,1.09))); [add('metal_dark',cyl((x-.012,DYH+.004,z),(x-.012,DYH+.004,z+.09),.009)) for z in(-.20,.45,1.10)]
    # fire extinguisher and crash axe on the inner faces of the cabinets
    if not CABS: return
    xe,ye=XB+.13,-.333+.068; zb=.42
    for sd in(-1,1): tadd('soft_black',bbox((XB+.112,sd*.326,1.275),(.236,.008,.15),bev=.002),8.)
def compass():
    with moved(np.array([2.004,0.,.722])-np.array([2.60,0,1.105])): S350.compass()
    P,N=ins(2.000,y=0.); add('black_plastic',bbox((2.000,0,(P[2]+.752)/2),(.024,.028,max(.02,P[2]-.752+.02)),bev=.003))
def tidy_frames(n0,n1):
    """window beads end at the centre line (they would poke through each other); folded corners of the post covers get the light of the surface around them and face the cabin"""
    from scipy.spatial import cKDTree
    Ls=[g for g,_ in sc.nodes['Cockpit']['trim_frame']]
    for sd,g in((1,Ls[n0]),(-1,Ls[n0+3])): g.P[:,1]=sd*np.maximum(sd*g.P[:,1],0.)
    R=[(F(q[:,0],q[:,1]),fd_normal(F,q[:,0],q[:,1])) for q in(pane(i)*[1,sd] for sd in(1,-1) for i in(1,2,3))]; K=cKDTree(np.concatenate([p-n*.11 for p,n in R])); Nr=np.concatenate([n for _,n in R])
    for g in Ls[n1:]:
        d,j=K.query(g.P,k=8); w=1/(d+.004); e=-unit((Nr[j]*w[...,None]).sum(1)); k=(g.N*e).sum(1)<.35; g.N[k]=e[k]; a,b,c=(g.P[g.F[:,i]] for i in range(3)); r=(np.cross(b-a,c-a)*g.N[g.F].sum(1)).sum(1)<0; g.F=g.F.copy(); g.F[r]=g.F[r][:,::-1]
def under_glareshield(n0):
    """removes the lower parts of the window frames that lie inside the glareshield"""
    from scipy.spatial import cKDTree
    T=np.concatenate([g.P for g,_ in sc.nodes['Cockpit']['glareshield']]); K=cKDTree(T[:,:2])
    for mt in('trim_frame','rubber_black'):
        Ls=sc.nodes['Cockpit'][mt]
        for i,(g,fx) in enumerate(Ls):
            if FAIR is None and mt=='trim_frame' and i<n0: continue          # the lining itself stays
            c=g.P[g.F].mean(1); d,k=K.query(c[:,:2]); hide=(c[:,2]<T[k,2]-.006)&(c[:,0]<2.05)&(d<.05)
            if FAIR is not None: hide&=((c[:,2]>.345)&(c[:,0]<1.945))|((c[:,2]>.29)&(c[:,0]<1.905))|((c[:,2]>.375)&(c[:,0]<1.99)&(np.abs(c[:,1])<.75))              # only the sill of the windshield, which would come through the underside of the glareshield
            if hide.any(): Ls[i]=(Mesh(g.P,g.N,g.F[~hide],g.UV),fx)
def lights(L):
    k=[L('dome-'+s,ins(3.21,y=sd*.30,d=.135)[0],[-.1,-sd*.1,-1],150,5.,'cockpit/dome') for sd,s in SDS]
    k+=[L('flood-main-'+s,[1.845,y,.418],[-.62,0,-1],140,.12,'cockpit/flood') for y,s in((-.46,'l'),(0.,'c'),(.46,'r'))]
    k+=[L('flood-mcp',[2.10,0.,.79],[-.75,0,-1],70,.35,'cockpit/console-l'),L('flood-pedestal',[2.62,0.,.93],[-.05,0,-1],48,1.0,'cockpit/flood-ped')]
    k+=[L('map-'+s,ins(2.42,y=sd*.60,d=.165)[0],[-.45,-sd*.05,-1],36,2.6,'cockpit/map-'+s) for sd,s in SDS]
    return k+[L('floor-'+s,[1.80,sd*.52,-.03],[.12,0,-1],130,.30,'cockpit/flood') for sd,s in SDS]+[L('breakers-'+s,[2.98,sd*.58,1.02],[1.,0,-.75],100,.7,'cockpit/floor-l') for sd,s in SDS]
def build():
    lining(); n0=0; overhead_housing(); ceiling(); window_details(); glareshield(); under_glareshield(n0); front(); bodies(); floor(); rear(); compass()
    for sd,sx in SDS: ledge(sd,sx); breakers(sd,sx)
