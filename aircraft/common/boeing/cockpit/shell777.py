"""Cabin of the 777 flight deck: lining with the six windows of this nose under a lowered ceiling, glareshield, housing of the overhead panel, side consoles, footwells, bodies of the control stand and the aisle stand, floor, rear wall with door and closets.
Aircraft frame, metres.  Places and shapes are estimates fitted to the outside skin, the eye points and the general look of the type.  Helpers from shell737.py (they work on the nose of AC_TYPE)."""
from lay777 import *
import shell as S350,shell737 as H7
from shell737 import F,Ux,pane,phi_at_z,phi_at_y,z_top,offset_uvphi,ring3,curve,frame_at,face,box,D
from main777 import GS
import ped777
# ------------------------------------------------------------------------------------------------ lining: the ceiling hangs lower than the skin of this wide nose
CROWN=1.655
def depth(U,ph):
    """depth of the lining below the skin: 100 mm at windows and walls, more under the crown towards the rear"""
    x=np.interp(U,UX,XX); e=np.interp(x,XX,EX); a=np.clip((np.abs(ph)-24.)/38.,0,1); return D+e*(1-a*a*(3-2*a))
XX=np.linspace(.9,REAR+.2,120); UX=np.array([float(Ux(x)) for x in XX]); _e=np.array([float(z_top(x)) for x in XX])-D-CROWN; EX=.045*np.log1p(np.exp(_e/.045)); EX=EX*np.clip((XX-2.3)/.35,0,1)
def LIN(d=0.): return lambda U,V: F(U,V)-fd_normal(F,U,V)*(depth(U,V)+d)[...,None]
def _ins(x,y=None,z=None,sd=1,d=0.):
    ph=float(phi_at_y(x,abs(y)))*(1 if y>=0 else -1) if y is not None else float(phi_at_z(x,z))*sd; U,V=np.array([float(Ux(x))]),np.array([ph]); N=fd_normal(F,U,V)[0]; return F(U,V)[0]-N*(float(depth(U,V)[0])+d),N
def ins(x,y=None,z=None,sd=1,d=0.):
    """point on the lining (d further inwards) and outward normal of the skin there; near the windows on the smooth surface of liner.py"""
    P,N=_ins(x,y,z,sd,d)
    if H7.FAIR is not None:
        ph=float(phi_at_y(x,abs(y)))*(1 if y>=0 else -1) if y is not None else float(phi_at_z(x,z))*sd; Q=F(np.array([float(Ux(x))]),np.array([ph]))[0]; h=H7.FAIR.depth(Q,N); P=P if h is None else Q-N*(h+d)
    return P,N
def lin_uv(x,y,d=0.):
    a,b=x,abs(y)
    for _ in range(18): p,_n=_ins(a,y=b,d=d); a+=x-p[0]; b=max(0.,b+abs(y)-p[1])
    return float(Ux(a)),float(phi_at_y(a,b))*(1 if y>=0 else -1)
def lin_z(x,y,d=0.):
    h=H7.FAIR.hit(np.array([x,y,ZIN]),np.array([0.,0,1.]),1.2) if H7.FAIR is not None else None
    if h is not None: return ZIN+h-d
    u,p=lin_uv(x,y,d); return float(LIN(d)(np.array([u]),np.array([p]))[0,2])
def lin_y(x,z,d=0.):
    h=H7.FAIR.hit(np.array([x,.15,z]),np.array([0.,1.,0.]),1.6) if H7.FAIR is not None else None
    if h is not None: return .15+h-d
    a,b=x,z
    for _ in range(12): p,n=_ins(a,z=b,d=d); a+=x-p[0]; b+=z-p[2]
    return float(p[1])
ZIN=.78                                                                      # height inside the cabin from which the ceiling is measured
def mount(m,x,y,mat,scale=None,h=0.,along=(1,0,0)): P,N=ins(x,y=y); R=frame_at(P,N,along); q=m.xf(R,P-N*h); (tadd(mat,q,scale) if scale else add(mat,q)); return P,-N,R
def sheet(d,us,vs,reg,holes): m=trim(LIN(d),us,vs,reg,holes,eps=1e-3); m.N=-fd_normal(lambda U,V: LIN(d)(U,V),m.UV[:,0],m.UV[:,1],1e-3,(us[0],us[-1]),(vs[0],vs[-1])); a,b,c=(m.P[m.F[:,k]] for k in range(3)); k=(np.cross(b-a,c-a)*m.N[m.F].sum(1)).sum(1)<0; m.F[k]=m.F[k][:,::-1]; return m
X0=1.12; XW=REAR+.03
def ovz(x): return float(OVH_F[2]+(x-OVH_F[0])*np.tan(np.radians(OVH_TILT))) if x<AFT_F[0] else float(AFT_F[2]+(x-AFT_F[0])*np.tan(np.radians(AFT_TILT)))
def ofx(y):
    """front edge of the overhead panel at y"""
    from ovh777 import FY
    return float(OVH_F[0]+(OVH_H-FY(y*1000+OVH_W/2))*.001*C(OVH_TILT))
OVR=float(AFT_O[0])
def lining():
    us=Ux(np.linspace(X0,XW,140)); lim=lambda x: phi_at_z(np.asarray(x,float),FLOOR-.05); vs=np.linspace(-122,122,176); holes=[Polygon(offset_uvphi(pane(i)*[1,sd],.046)) for sd in(1,-1) for i in(1,2,3)]
    xs=np.linspace(X0,XW,76); lo=lim(xs); body=Polygon(np.r_[np.c_[Ux(xs),lo],np.c_[Ux(xs),-lo][::-1]])
    a=[lin_uv(x,y) for x,y in((1.985,0.),(1.985,.12),(1.99,.26),(2.02,.36),(2.085,.46),(2.175,.58),(2.275,.70),(2.37,.80),(2.46,.88))]+[(float(Ux(x)),float(phi_at_z(x,z))) for x,z in((2.56,1.215),(2.90,1.215),(3.07,1.12),(3.155,.98),(3.19,.82))]; a[0]=(a[0][0],0.)
    low=[(float(Ux(x)),float(phi_at_z(x,z))) for x,z in((3.18,.60),(3.13,.38),(3.05,.24),(2.92,.17),(2.0,.17),(1.58,.17))]; pf=float(phi_at_z(1.48,.17)); R=np.array([(float(Ux(X0-.02)),0)]+a+low+[(float(Ux(X0-.02)),pf)]); belt=Polygon(R).union(Polygon(R*[1,-1])).buffer(0); g=.0025; wall=body.difference(belt.buffer(g)); zs=.98
    top=Polygon([(us[0],-1)]+[(float(Ux(x)),float(phi_at_z(x,min(zs,float(z_top(x))-.05)))) for x in np.linspace(1.5,XW+.07,26)]+[(float(Ux(x)),-float(phi_at_z(x,min(zs,float(z_top(x))-.05)))) for x in np.linspace(XW+.07,1.5,26)]).buffer(0)
    ys=np.linspace(-.28,.28,9); ov=[(ofx(y)+.03,y) for y in ys]+[(x,.28) for x in np.linspace(ofx(.28)+.08,OVR-.08,7)]+[(OVR-.03,y) for y in ys[::-1]]+[(x,-.28) for x in np.linspace(OVR-.08,ofx(.28)+.08,7)]; holes=holes+[Polygon([lin_uv(x,y) for x,y in ov]).buffer(0)]
    lo_,up_=[(float(Ux(x)),float(phi_at_z(x,.155))) for x in np.linspace(X0-.01,FEX,20)]+[(float(Ux(x)),float(phi_at_z(x,z))) for x,z in((FEX,.24),(FEX,.32),(FEX,skz(FEZ)-.05),(FEX,skz(FEZ)),(FEX,.555))],[(float(Ux(x)),float(phi_at_z(x,min(.585,float(z_top(x))-.09)))) for x in np.linspace(1.805,1.44,10)]; q=np.array(lo_+up_+[(float(Ux(max(1.30,X0+.10))),13.),(float(Ux(X0-.01)),13.)]); holes=holes+[Polygon(q*[1,k]).buffer(0) for k in(1,-1)]                                     # nothing between the instrument panel and the windshield
    for mat,reg in(('trim_light',wall.intersection(top)),('trim_side',wall.difference(top.buffer(g)))): tadd(mat,sheet(0.,us,vs,reg,holes),11.)
    add('black_plastic',sheet(-.006,us[::2],vs[::2],wall.buffer(.004),holes)); H7.frames(belt.intersection(body),belt,holes[6:]+[Polygon([(us[0]-1,-130),(float(Ux(X0+.03)),-130),(float(Ux(X0+.03)),130),(us[0]-1,130)])],LIN=LIN(0.))
    ub,vb=Ux(np.linspace(1.38,1.95,60)),np.linspace(-112,112,190); fr=[(float(Ux(x)),float(phi_at_z(x,z))) for x,z in((1.93,.16),(1.93,.57),(1.81,.60),(1.68,min(.60,float(z_top(1.68))-.07)),(1.54,float(z_top(1.54))-.05))]; fr=Polygon(fr+[(float(Ux(1.40)),float(phi_at_z(1.40,float(z_top(1.40))-.05))),(float(Ux(1.40)),float(phi_at_z(1.40,.16)))]).buffer(0)
    lw=Polygon([(float(Ux(x)),float(phi_at_z(x,z))) for x,z in((1.93,.16),(1.93,.43),(1.78,.43),(1.58,.43),(1.58,.16))]).buffer(0); win=[Polygon(offset_uvphi(pane(i),.030)) for i in(1,2)]; LB=lambda d: (lambda U,V: F(U,V)-fd_normal(F,U,V)*d)
    for k in(1,-1):
        fl=lambda g: Polygon(np.array(g.exterior.coords)*[1,k]) if k<0 else g
        tadd('soft_black',trim(LB(.0656),ub,vb,fl(fr.difference(lw)),[fl(w) for w in win],eps=1e-3).flip(),9.); tadd('trim_grey',trim(LB(.0656),ub,vb,fl(fr.intersection(lw)),[fl(w) for w in win],eps=1e-3).flip(),11.)
    def strip(U,ph,w=.008,h=.0028,mat='trim_grey'):
        P=LIN()(U,ph); N=fd_normal(LIN(),U,ph); m=sweep(np.array([[p-n*k+unit(np.cross(n,t))*q for q,k in((-w,-.001),(-w+.0015,h),(w-.0015,h),(w,-.001))] for p,n,t in zip(P,N,np.gradient(P,axis=0))]),None,closed=False); tadd(mat,face(m,(2.7,0,.4)),11.)
    a=np.array(a); q=curve(np.r_[a[::-1]*[1,-1],a[1:]]*[1.,.01],280); strip(q[:,0],q[:,1]*100.)
    for x in(3.42,):                                                         # joint of the ceiling panels
        ph=np.linspace(-float(phi_at_z(x,1.2)),float(phi_at_z(x,1.2)),80); strip(np.full(80,float(Ux(x))),ph,.010,.004)
def overhead_housing():
    hw=OVH_W/2000; yf=np.linspace(-hw,hw,17); xs=np.r_[np.linspace(ofx(hw),AFT_F[0],14),np.linspace(AFT_F[0]+.02,OVR,9)]; ys=np.linspace(-hw,hw,15); loop=[(x,hw,0,1) for x in xs]+[(OVR,y,1,0) for y in ys[::-1][1:-1]]+[(x,-hw,0,-1) for x in xs[::-1]]+[(ofx(y),y,-1,0) for y in yf[1:-1]]; G=[]
    for i,(x,y,ox,oy) in enumerate(loop):
        if abs(y)>hw-1e-6: ox=-1 if x<=ofx(hw)+1e-6 else 1 if x>=OVR-1e-6 else 0
        z=ovz(x); o=np.array([ox,oy,0.]); p=np.array([x,y,z]); t=.014 if ox>=0 else .010; k=.075 if ox>0 else .012; up=lin_z(x+ox*(t+k),y+oy*(t+.012))+.012; up=max(up,z+.004); G.append([p+o*.0005+[0,0,.004],p+o*.0005+[0,0,-.0035],p+o*.002+[0,0,-.005],p+o*(t-.002)+[0,0,-.005],p+o*t+[0,0,-.003],[x+ox*(t+(k if ox>=0 else 0.)),y+oy*(t+.012),up]])
    m=grid(np.array(G),cu=True); tadd('trim_frame',m if (m.N[:,2]).sum()<0 else m.flip(),11.); add('black_plastic',bbox((AFT_F[0]-.003,0,AFT_F[2]+.012),(.060,OVH_W/1000-.002,.003),rot((0,1,0),-(OVH_TILT+AFT_TILT)/2),bev=0))
    for sx in(-1,1):
        for x in(2.06,2.42,2.52,2.80): add('metal_dark',cyl((x,sx*(hw+.007),ovz(x)-.004),(x,sx*(hw+.007),ovz(x)-.0072),.0042,n=14))
def ceiling():
    for sd in(-1,1):
        mount(prism(rrect(0,0,.17,.085,.02),0,.012,bev=.004,holes=[rrect(0,0,.140,.055,.012)]),3.12,sd*.30,'trim_grey',11.); mount(prism(rrect(0,0,.142,.057,.012),0,.007),3.12,sd*.30,'dome_light'); mount(prism(rrect(0,0,.17,.17,.02),0,.010,bev=.004),2.78,sd*.74,'trim_grey',11.); mount(turned([(0,.0101),(.062,.0101),(.062,.011),(0,.011)],36),2.78,sd*.74,'grille',30.)
        mount(turned([(0,0),(.034,0),(.034,.006),(.029,.011),(.021,.012),(.019,.006),(0,.006)],36),2.46,sd*.66,'black_plastic'); mount(turned([(0,.005),(.011,.005),(.013,.014),(.009,.018),(0,.018)],24),2.46,sd*.66,'metal_dark')
        P,n,R=mount(turned([(0,0),(.026,0),(.026,.008),(.022,.012),(0,.012)],36),2.30,sd*.60,'black_plastic'); d=unit(np.array([2.0,sd*.56,.25])-P-n*.03); add('black_plastic',cyl(P+n*.014,P+n*.016+d*.048,.013,.019)); add('lens_reading',cyl(P+n*.016+d*.0482,P+n*.016+d*.0492,.0165))
        a,Na=ins(2.155,y=sd*.52); b,Nb=ins(2.27,y=sd*.66); pts=[a+Na*.004,a-Na*.020,a*.84+b*.16-Na*.032,b*.84+a*.16-Nb*.032,b-Nb*.020,b+Nb*.004]; add('soft_black',hose(pts,.0075,34,14)); [add('black_plastic',cyl(p+n_*.002,p-n_*.008,.015,.012)) for p,n_ in((a,Na),(b,Nb))]
        P=[ins(1.945+.150*t+.01*t*t,y=sd*(.345+.235*t)) for t in np.linspace(0,1,14)]; G=[]                                     # sun visor stowed along the upper edge of the windshield
        for p,n_ in P: tt=unit(P[-1][0]-P[0][0]); u=np.cross(tt,n_); u=u if u[0]>0 else -u; G.append((p-n_*.022,n_,u))
        for h0,h1,mat,th in((-.004,.085,'visor',.0032),(-.010,.004,'black_plastic',.008)): m=sweep(np.array([np.array([p+u*h0-n_*th/2,p+u*h1-n_*th/2,p+u*h1+n_*th/2,p+u*h0+n_*th/2]) for p,n_,u in G]),None); add(mat,m if m.volume()>0 else m.flip())
        for i in(2,-3): p,n_,u=G[i]; add('metal_dark',cyl(p-u*.003+n_*.018,p-u*.003-n_*.006,.007))
        for x,z,w,h in((2.60,1.33,.30,.10),(3.35,1.10,.20,.16)): P,N=ins(x,z=z,sd=sd,d=.002); R=frame_at(P,N); tadd('trim_side',prism(rrect(0,0,w,h,.012),0,.004,bev=.0015).xf(R,P),11.); add('black_plastic',prism(rrect(0,-h*.32,.060,.014,.005),.003,.0055,bev=.001).xf(R,P))      # lids: escape rope, locker
        for x in(3.42,3.80): mount(prism(rrect(0,0,.30,.034,.012),0,.006,bev=.002),x+.17,sd*.45,'grille',30.)
def window_details():
    for sd in(-1,1):
        p,N=ins(2.215,z=.345,sd=sd,d=.004); n=-N; R=frame_at(p,N); add('black_plastic',prism(rrect(0,0,.075,.055,.012),-.012,.008,bev=.003).xf(R,p)); add('metal',cyl(p,p+n*.030,.009)); q=p+R@np.array([-.085,.012,.030]); add('metal_dark',beam(p+n*.030,q,.014,.009)); add('knob_dark',cyl(q-n*.004,q+n*.036,.0115,.0135))   # crank of the opening window
        p,N=ins(2.495,z=.80,sd=sd,d=.018); n=-N; q,M=ins(2.470,z=.66,sd=sd,d=.020); add('black_plastic',prism(rrect(0,0,.030,.070,.010),-.02,.006,bev=.002).xf(frame_at(p,N),p)); add('metal',cyl(p,p+n*.022,.008)); add('lever_black',hose([p+n*.018,p*.7+q*.3+n*.024,q+n*.022],.008,16,12)); add('red_plastic',ellipsoid(q+n*.022,(.011,.011,.013),14,10))
        for xa,xb,za,zb in((1.98,2.14,.405,.365),(2.56,2.94,.300,.375)):
            for off in(-.006,.002): add('black_plastic',tube(np.array([ins(x,z=za+(zb-za)*(x-xa)/(xb-xa)+off,sd=sd,d=.001)[0] for x in np.linspace(xa,xb,20)]),.0018,6))
        p,n=ins(3.27,z=1.02,sd=sd); R=np.stack([[1,0,0],np.cross(-n,[1,0,0]),-n],1); R[:,1]=unit(R[:,1]); R[:,1:2]*=np.sign(R[2,1]); c=p-n*.045; add('black_plastic',cyl(p,p-n*.05,.008)); add('black_plastic',cyl(p-n*.045,p-n*.052,.014)); a=np.radians(np.linspace(-105,105,30)); arc=np.array([[.078*np.sin(t),.086*np.cos(t)-.084,0] for t in a])@R.T+c; add('black_plastic',tube(arc,.0055,10)); add('leather_dark',tube(arc[8:22],.0095,10))     # headset
        for s in(-1,1): q0=(np.array([[s*.075,-.107,0],[s*.079,-.122,0]])@R.T)+c; add('black_plastic',tube(q0,.004,8)); ax=R@[s,0,0]; k=R@np.array([s*.079,-.122,0])+c; add('black_plastic',ellipsoid((0,0,0),(.016,.036,.028),20,12).xf(R,k+ax*.006)); add('leather_dark',ellipsoid((0,0,0),(.013,.038,.031),20,12).xf(R,k-ax*.010))
        add('metal_dark',hose([R@[-.079,-.145,.0]+c,R@[-.072,-.18,-.0]+c,R@[-.03,-.20,.01]+c],.0022,16,6)); add('black_plastic',ellipsoid(R@[-.022,-.201,.012]+c,(.010,.008,.008),12,8)); add('rubber_black',hose([R@[.081,-.155,0]+c,R@[.086,-.25,-.01]+c,R@[.05,-.34,-.02]+c,R@[.086,-.44,-.02]+c],.0028,40,6))
# ------------------------------------------------------------------------------------------------ glareshield
HL=float(MCP_TOP[2])+.008
def lip_line():
    ei,eo,f,v=GS['r']; o=lambda e,k=.007: tuple(np.r_[(e-f*k)[:2],HL]); w=np.array([2.092,lin_y(2.092,.430)+.055,HL-.195])
    return np.array([(MCP_TOP[0]-.007,0.,HL),(MCP_TOP[0]-.007,.22,HL),(MCP_TOP[0]-.007,.41,HL),(MCP_TOP[0]-.004,.4395,HL)]+[o(ei+(eo-ei)*t) for t in(.06,.35,.7,.96)]+[(1.886,.735,HL-.010),(1.944,.818,HL-.036),(1.994,.890,HL-.074),(2.034,.965,HL-.122),(2.066,1.045,HL-.163),tuple(w)])
H2=.032                                                                      # half the height of the lip at its outer end
def bull(LIP,n,r=.060,gap=.012):
    """points along the lip of the glareshield with its rounded end: positions, place on the line 0..1, and a factor that falls from 1 as a quarter of an ellipse to 0 (lip and lower edge close towards each other by it) where the middle of the lip comes
    as near as gap to the finished side lining, so that the lining nowhere cuts the round outline.  The last 6 cm have points at equal angles of the ellipse; what follows dives into the lining as a thin thread"""
    from scipy.spatial import cKDTree
    g=[(m.P,m.N) for k in('trim_side','trim_frame') for m,_ in sc.nodes['Cockpit'].get(k,[])]; P=np.concatenate([a for a,_ in g]); N=np.concatenate([b for _,b in g]); k=(P[:,1]>.6)&(P[:,0]>1.8)&(P[:,0]<2.3)&(P[:,2]>.05)&(P[:,2]<.9)&(N[:,1]<0); P,N=P[k],N[k]
    Q=curve(LIP,1200); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; d,k=cKDTree(P).query(Q-[0,0,H2]); h=((Q-[0,0,H2]-P[k])*N[k]).sum(1); i=[q for q in range(len(Q)) if Q[q,1]>.80 and h[q]<gap and d[q]<.06][0]; L=s[i]
    if DBG: print('lip end at',Q[i].round(3),'of',Q[-1].round(3),'normal of the lining',N[k[i]].round(2))
    a=np.linspace(0,np.pi/2,19)[1:]; ss=np.r_[np.linspace(0,L-r,n-24),L-r+r*np.sin(a)]; e=np.r_[np.ones(n-24),np.cos(a),np.zeros(6)]; T=np.linspace(0,1,7)[1:]
    return np.r_[np.stack([np.interp(ss,s,Q[:,k]) for k in range(3)],1),Q[i]-N[k[i]]*.032*T[:,None]],np.r_[ss,L+(s[-1]-L)*T]/s[-1],np.clip(e,.02,1)
def glareshield():
    n=180; P,N,W=ring3(pane(1)); j=sorted([i for i in range(len(P)) if P[i,2]<.61 and W[i,2]<-.15 and P[i,1]>.085],key=lambda i:P[i,1]); B1=(P-N*.085+W*.040)[j]; B1=B1[B1[:,2]<.500]; P2,N2,W2=ring3(pane(2)); j2=sorted([i for i in range(len(P2)) if W2[i,2]<-.5 and P2[i,0]>1.86],key=lambda i:P2[i,0]); B2=(P2-N2*.085+W2*.040)[j2]
    LIP=lip_line(); w_=LIP[-1]; B=np.vstack([[B1[0][0]-.012,0,B1[0][2]],B1[::3],B2[::2]]); B=B[np.r_[True,np.linalg.norm(np.diff(B,axis=0),axis=1)>.012]]; e=np.argmin(np.abs(B[:,0]-(w_[0]-.012))); B=curve(B[:e+1],n); B[-8:]=B[-8:]+(w_-B[-8:])*np.linspace(0,1,8)[:,None]; A,tA,eA=bull(LIP,n); B=np.stack([np.interp(tA,np.linspace(0,1,n),B[:,k]) for k in range(3)],1)
    T=[]
    for a,b,e_ in zip(A,B,eA):
        a=a-[0,0,(1-e_)*H2]; d=b-a; Lh=np.hypot(d[0],d[1]); fw=np.r_[d[:2]/Lh,0] if Lh>.012 else fw; r=min(.012,Lh*.13); k=min(1.,Lh/.10); r,k=max(.0006,r*e_),k*e_; pts=[a+fw*min(.055,Lh*.45)+[0,0,-.0135*k],a+fw*min(.012,Lh*.2)+[0,0,-.0135*k]]+[a+fw*(r-r*np.cos(t))+np.array([0,0,-r+r*np.sin(t)]) for t in np.linspace(-.9,np.pi/2,10)]+[a+fw*r+(b-a-fw*r)*t+np.array([0,0,1])*(np.sin(np.pi*t)*.006*min(1,Lh/.35)**2) for t in np.linspace(0,1,30)[1:]]; T.append(pts)
    global BE; BE=B; G=np.array(T); m=grid(np.concatenate([G[::-1]*[1,-1,1],G[1:]])); tadd('glareshield',m if m.N[:,2].mean()>0 else m.flip(),9.)
    K,tK,eK=bull(LIP,160); t=np.gradient(K[:,:2],axis=0); nr=np.c_[t[:,1],-t[:,0]]; nr/=np.linalg.norm(nr,axis=1,keepdims=True); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K[:,:2],axis=0),axis=1))]; sy=lambda y: np.interp(y,K[:,1],s); k1,k2=sy(.44),sy(.655); hh=np.interp(s,[0,k1-.004,k1+.004,k2,k2+.12,s[-1]],[.108,.108,.090,.088,.060,.056]); of=np.interp(s,[0,k1,k2,k2+.03,s[-1]],[.0125,.0125,.012,.010,.009]); f=[]; global SOF; SOF=[]
    for p,n_,h,o,e_ in zip(K,nr,hh,of,eK): v=np.r_[n_,0]; c_=p-[0,0,H2]; SOF.append(c_+(p-v*.012+[0,0,-h-.0085]-c_)*e_); f.append([c_+(t_-c_)*e_ for t_ in(p-v*.010+[0,0,-.012],p-v*.001+[0,0,-.013],p+v*o+[0,0,-h],p+v*(o-.004)+[0,0,-h-.006],p-v*.012+[0,0,-h-.0085])])
    f=np.array(f); m=grid(np.concatenate([f[::-1]*[1,-1,1],f[1:]])); tadd('soft_black',m if m.N[:,0].mean()>0 else m.flip(),9.)
    for sd in(-1,1):
        add('flood_light',sweep([np.array([p+np.r_[-v*.020,0]+[dx,0,-h-.0125+dz] for dx,dz in((-.005,0),(-.004,-.002),(.004,-.002),(.005,0))])*[1,sd,1] for p,v,h in list(zip(K,nr,hh))[:int(np.searchsorted(s,k1-.035))]],None,closed=False))
        # chart clip on the glareshield in front of each pilot
        i=int(np.argmin(np.abs(A[:,1]-SEAT_Y))); a,b=A[i],B[i]; c=a+(b-a)*.17+[0,0,.012]; add('lever_black',bbox(c*[1,sd,1],(.05,.20,.006),rot((0,0,1),-sd*np.degrees(np.arctan2(.101,.2175))),bev=.002)); add('metal_dark',bbox((c+[-.004,0,.007])*[1,sd,1],(.016,.10,.008),rot((0,0,1),-sd*np.degrees(np.arctan2(.101,.2175))),bev=.003))
FEX=1.86                                                                     # skin station where the side lining begins (the cheek beside the clock panel runs into it)
DBG=0; FEZ=.462; CHK=45.                                                              # height up to which that edge goes; how far (mm) the closing goes up above the clock panel
def _fe(x,q): return LIN(0.)(np.array([float(Ux(x))]),np.array([float(phi_at_z(x,q))]))[0]
def skz(z):
    """height on the skin that belongs to the height z of that edge"""
    zs=z
    for _ in range(40): zs+=.7*(z-_fe(FEX,zs)[2])
    return float(zs)
def edge(z):
    """front edge of the side lining at the height z, direction of the lining there (aft)"""
    zs=skz(z); return _fe(FEX,zs),unit(_fe(FEX+.02,zs)-_fe(FEX-.02,zs))
def crest(x):
    """inner crest of the window frame above the side lining at the station x (lower edge of pane 2)"""
    o=[]
    for r_ in H7.FAIR.R:
        g=r_['G'][:,-1]; h=np.roll(g,-1,0); k=((g[:,0]-x)*(h[:,0]-x)<=0)&(abs(h[:,0]-g[:,0])>1e-9)&(g[:,1]>.5)
        if k.any(): f=((x-g[k,0])/(h[k,0]-g[k,0]))[:,None]; o+=list(g[k]+(h[k]-g[k])*f)
    return min(o,key=lambda p:p[2]) if o else np.array([x,9.,9.])
def under(b,t): n=unit(np.cross(t,[0,0,1.])); return b+t*.016+n*(.0012 if n[1]>0 else -.0012)
def front():
    pn={p.name:p for p in panels}; mn=pn['main']; mp=lambda x,y: mn.P(x+MIP_W/2,y,-1.6); KB=np.array(SOF); sK=np.r_[0,np.cumsum(np.linalg.norm(np.diff(KB,axis=0),axis=1))]
    for sd,sx in SDS:
        q=pn['clk_'+sx]; QW=q.w; ck_=lambda t,y,z=-1.6: q.P(t if sd>0 else q.w-t,y,z)*[1,sd,1]; f1=lambda y: float(np.interp(y,KB[:,1],sK)); L=sK[-1]; H=q.h
        # cheek: smooth surface from the clock panel to the front edge of the side lining
        m1=np.array([1,sd,1])
        ztop=float(ck_(QW,-CHK)[2]); cz=min(float(crest(float(_fe(FEX,skz(FEZ))[0]))[2])-.002,ztop+.045,float(np.interp(f1(.80)/L,np.linspace(0,1,len(BE)),BE[:,2]))+.05); up=max(cz-ztop,0)
        def across(t,n=11):
            a=ck_(QW,H*t); s_=max(0,-t*H/CHK); b,T1=edge(float(a[2])+up*s_); c=crest(b[0]); s_*=np.linalg.norm(c-b)<.03; b=b+(c+[0,-.0012,-.0004]-b)*s_**1.5; T1=unit(T1*(1-s_)+unit(crest(b[0]+.02)-c)*s_) if s_>0 else T1; l=np.linalg.norm(b-a); u=np.linspace(0,1,n)[:,None]; T0=unit((b-a)*.8+T1*l*.2); return np.r_[a*(2*u**3-3*u*u+1)+T0*l*(u**3-2*u*u+u)+b*(3*u*u-2*u**3)+T1*l*(u**3-u*u),(under(b,T1)+[0,.010*s_,.002*s_])[None]]
        for up in np.linspace(up,-.03,16):                                       # as high as the top of the glareshield in front of it allows
            rows=np.array([across(t) for t in np.linspace(-CHK/H,1,11)])
            if all(p[2]<np.interp(p[1],BE[:,1],BE[:,2])-.005 for p in rows[0] if p[1]<.86): break
        m=grid(rows*m1); tadd('trim_frame',m if m.N[:,0].mean()>0 else m.flip(),11.)
        c1=[ck_(t,H) for t in np.linspace(0,QW,5)]+[rows[-1][k] for k in range(1,12)]; bot=np.array([[p,p+np.array([.012,0,-.012]),[p[0]+.030,p[1],-.055]] for p in c1]); m=grid(bot*m1); tadd('trim_grey',m if m.N[:,0].mean()>0 else m.flip(),11.)
        # underside of the glareshield: from its lower edge to the panels, to the upper edge of the cheek and to the side lining
        lo_=np.array([mp(560,46),mp(605,68),mp(650,90),mp(697,122),ck_(0,0),ck_(QW*.5,0),ck_(QW,0)]); up_=np.array([*[mp(560+137*k_,45+(77-CHK)*k_) for k_ in(0,.33,.66,1)],ck_(0,-CHK),ck_(QW*.5,-CHK),ck_(QW,-CHK)]); t=np.linspace(0,1,4)[:,None,None]; m=grid((lo_*(1-t)+up_*t)*m1); tadd('trim_frame',m if m.N[:,0].mean()>0 else m.flip(),11.)          # above the bevelled corner of the main panel and the clock panel
        def bh(k):                                                               # upper edge of the cheek, .8 mm in front of it
            a,b=rows[0][k],rows[1][k]; n=unit(np.cross(rows[0][min(k+1,10)]-rows[0][k-1],b-a)); n*=np.sign(n[0]-n[1]); return a+n*.0008+(b-a)*.05
        s0,s1,s2=f1(.695),f1(.775),f1(.790); T=[(0.,mp(0,.5)),(f1(.30),mp(300,.5)),(f1(.44),mp(450,.5)),(f1(.52),mp(560,45))]+[(k_,p+[-.002,0,-.004]) for k_,p in zip((f1(.555),f1(.59),f1(.63),f1(.638),f1(.665),s0),up_[1:])]+[(s0+(s1-s0)*k/10,bh(k)) for k in range(1,11)]
        e0=rows[0][10]; e1=crest(e0[0])[2]-e0[2]
        for v in np.linspace(s2,L-.004,26):                                      # on the crest of the window frame, or straight across to the lining where the frame is higher
            p=np.array([np.interp(v,sK,KB[:,k]) for k in range(3)]); x=max(e0[0]+.004,p[0]-.010); c=crest(x);
            z=min(p[2]+.006,9. if e1<.014 else e0[2]+1.1*(v-s1)**2/(v-s1+.04)); q_=c if c[2]<z+.003 else np.array([x,lin_y(x,z),z]); q_=q_+unit(p-q_)*.0008
            w_=float(np.clip((q_[1]-p[1])/.08,0,1)); w_=w_*(2-w_); T.append((v,(p+[-.004,.004,.003])*(1-w_)+q_*w_))
        if DBG: print(sx,'e0',e0.round(3),'cz',cz,'ztop',ztop,'crest',[crest(x).round(3).tolist() for x in(e0[0]-.02,e0[0],e0[0]+.02)]); print('T',[(round(float(k),3),p.round(3).tolist()) for k,p in T])
        ks=np.maximum.accumulate(np.array([k for k,_ in T])+np.arange(len(T))*1e-6); Tp=np.array([p for _,p in T]); ss=np.unique(np.r_[np.linspace(0,ks[-1],80),ks]); A_=np.stack([np.interp(ss,sK,KB[:,k]) for k in range(3)],1); B_=np.stack([np.interp(ss,ks,Tp[:,k]) for k in range(3)],1)
        bu=np.clip((s0-ss)/.10,0,1)[:,None]*[0,0,.010]; g=np.stack([A_+(B_-A_)*t+bu*np.sin(np.pi*t) for t in np.linspace(0,1,9)],1)*m1; m=grid(g); tadd('soft_black',m if m.N[:,2].mean()<0 else m.flip(),9.)
        # knee roll under the main panel, lid of the footwell, pedal adjustment
        zb=float(mn.P(0,MIP_H)[2]); xb=float(mn.P(0,MIP_H)[0]); ya,yb=BAY_W/2000+.002,.706; c=np.array([(xb-.012,zb+.002),(xb+.010,zb+.001),(xb+.046,zb-.014),(xb+.054,zb-.030),(xb+.046,zb-.044),(xb-.012,zb-.046)]); tadd('soft_black',prism(rounded_poly(c,[.002,.004,.012,.012,.012,.002],n=5),0,yb-ya,o=(0,yb if sd>0 else -ya,0),ex=(1,0,0),ey=(0,0,1),bev=.001),9.)
        box('soft_black',1.15,xb+.02,sd*ya,sd*.94,zb-.050,zb-.042,.001,9.); box('floor_studs',1.30,1.80,sd*(SEAT_Y-.24),sd*(SEAT_Y+.24),FLOOR,FLOOR+.008,.002,12.5); tadd('soft_black',bbox((1.21,sd*.55,-.09),(.012,.66,.56),rot((0,1,0),-14),bev=.001),8.)
        o=np.array([xb+.050,sd*.345,zb-.074]); add('black_plastic',bbox(o,(.050,.075,.052),bev=.006)); nd='PedalAdj_'+sx; hub=o+[.026,0,0]; add('metal_dark',cyl(hub,hub+[.014,0,0],.013),nd); add('metal_dark',beam(hub+[.012,0,0],hub+[.012,0,-.040],.010,.006),nd); add('knob_dark',cyl(hub+[.010,0,-.040],hub+[.036,0,-.040],.0085,.010),nd); anim(nd,'rotate',(1,0,0),hub,f'b/x/pedal-adj-{sx}',factor=900.); ctl(nd,f'b/x/pedal-adj-{sx}','drag','Rudder pedal adjustment: moves the pedals fore and aft',range=[-1,1],step=.1)
    mn.put(slab(MIP_W+60,350,-40,-36,1,0),MIP_W/2,MIP_H/2+2,'black_plastic'); add('soft_black',bbox((1.585,0,.03),(.006,.52,.36),bev=0)); b=pn['bay']; b.put(slab(BAY_W-8,BAY_H-8,-46,-42,1,0),BAY_W/2,BAY_H/2,'black_plastic')
    for sd in(-1,1):
        y=sd*(BAY_W/2000+.001); z=lambda x: BAY_TOP[2]-(x-BAY_TOP[0])*C(BAY_TILT)/S(BAY_TILT)-.002; xe=float(b.P(0,BAY_H)[0]); tadd('trim_grey',prism([(1.60,.150),(1.690,.150),(1.690,z(1.690)),(xe+.002,z(xe)),(xe+.002,FLOOR),(1.28,FLOOR),(1.28,.150)],-.004,.004,o=(0,y,0),ex=(1,0,0),ey=(0,0,1),bev=.0015),11.)
def bodies():
    """bodies of the control stand, its shoulders and the aisle stand, black rails, cushion with the handset"""
    b=[p for p in panels if p.name=='bay'][0]; xe,ze=float(b.P(0,BAY_H)[0]),float(b.P(0,BAY_H)[2]); so,st,sl=ped777.SHO_O,ped777.SHO_TILT,ped777.SHO_L*.001; sx_=lambda t: so[0]+t*S(st); sz=lambda t: so[2]-t*C(st); w1=so[1]+ped777.SHO_W*.001; w2=so[1]+.082; xq=STAND_X0+ped777.SH*.001
    tadd('trim_grey',bbox((xe+.003,0,(ze+FLOOR)/2-.004),(.006,BAY_W/1000+.008,ze-FLOOR-.006),bev=.001),11.)
    for sd in(-1,1):
        hy=STAND_HW-.0045; add('panel_plain',prism([(STAND_X0-.002,STAND_Z-.004),(xq,STAND_Z-ped777.SH*.001*C(88.)-.004),(PED_O[0]+.002,PED_O[2]-.003),(PED_O[0]+.002,PED_O[2]-.06),(STAND_X0-.002,.0)],-.0035,.0035,o=(0,sd*hy,0),ex=(1,0,0),ey=(0,0,1),bev=.0008)); g=[]
        for t,w in((-.006,w1),(.0,w1),(.06,w1),(.119,w1),(.17,w1+(w2-w1)*.325),(.225,w1+(w2-w1)*.675),(.277,w2),(.284,w2)): z=sz(t)-.004; g.append([[sx_(t),sd*(w-.004),z+.001],[sx_(t),sd*(w+.0005),z-.003],[sx_(t),sd*(w+.0005),FLOOR]])
        m=grid(np.array(g)); tadd('trim_grey',m if (m.N[:,1]*sd).mean()>0 else m.flip(),11.)
        a,bb=PED_O[0]-.004,PED_O[0]+PED_H*.001+.004; w=PED_W/2000+.003; tadd('trim_grey',prism([(a,PED_O[2]-.003),(bb,PED_O[2]-.003-(bb-a)*C(PED_TILT)),(bb,FLOOR),(a,FLOOR)],-.005,.005,o=(0,sd*w,0),ex=(1,0,0),ey=(0,0,1),bev=.003),11.); tadd('floor_metal',bbox(((a+bb)/2,sd*(w+.007),FLOOR+.05),(bb-a-.01,.004,.09),bev=.0015),8.)
        L=PED_H*.001+.004; tadd('soft_black',sweep(np.array([[[PED_O[0]+q,sd*(w+dy),PED_O[2]-q*C(PED_TILT)+dz] for dy,dz in((-.002,-.030),(.022,-.030),(.028,-.022),(.028,-.004),(.022,.004),(.006,.005),(-.001,.001))] for q in np.linspace(-.002,L,3)]),None),9.); 
    # (the sweep above may come out inside out for one side: put right here)
    for g,_ in sc.nodes['Cockpit']['soft_black'][-2:]:
        if g.volume()<0: g.F=g.F[:,::-1].copy(); g.N*=-1
    b_=PED_O[0]+PED_H*.001+.004; zb=PED_O[2]-.003-(PED_H*.001)*C(PED_TILT); tadd('trim_grey',bbox((b_+.112,0,(zb+FLOOR)/2-.016),(.010,PED_W/1000+.014,zb-FLOOR-.032),bev=.003),11.); [tadd('trim_grey',bbox((b_+.056,sd*(PED_W/2000+.003),(zb+FLOOR)/2-.016),(.112,.010,zb-FLOOR-.032),bev=.002),11.) for sd in(-1,1)]; tadd('soft_black',bbox((b_+.060,0,zb-.012),(.122,PED_W/1000+.060,.044),bev=.012),9.)
    add('black_plastic',bbox((1.99,0,-.16),(.20,.27,.26),bev=.002)); add('black_plastic',bbox((PED_O[0]+.25,0,PED_O[2]-.075),(.49,.44,.004),rot((0,1,0),2.),bev=.001))
    # handset of the interphone lying across the cushion
    zc=zb+.010; c=np.array([b_+.060,0,zc]); add('black_plastic',bbox(c+[0,0,.004],(.075,.26,.012),bev=.004)); add('knob_grey',(lambda m:m if m.volume()>0 else m.flip())(sweep(np.array([[c+np.array([.018*np.cos(h)*w,y,.030+.012*(1-(y/.105)**2)*1.2+.012*np.sin(h)*k]) for h in np.linspace(0,2*np.pi,18,endpoint=False)] for y,w,k in((-.115,.2,.2),(-.112,1.15,.9),(-.098,1.45,1.35),(-.080,1.35,1.2),(-.060,.85,.95),(0,.80,.9),(.060,.85,.95),(.080,1.35,1.2),(.098,1.45,1.35),(.112,1.15,.9),(.115,.2,.2))]),None,smooth=50.))); add('rubber_black',hose([c+[0,.112,.028],c+[.03,.150,.02],c+[.055,.175,-.02],c+[.066,.170,-.13],c+[.066,.10,-.22],c+[.058,.04,-.16]],.004,50,8))
    add('metal_dark',bbox((b_+.119,-.10,-.16),(.004,.16,.12),bev=.001)); [add('black_plastic',bbox((b_+.1215,-.10,-.205+i*.018),(.002,.14,.007),bev=.0005)) for i in range(6)]
# ------------------------------------------------------------------------------------------------ side consoles
ZL=.250; YL=.845; XA,XE=1.795,3.10
def zled(x): return float(np.interp(x,[XA,1.93,2.02,XE],[ZL-.050,ZL-.020,ZL,ZL]))          # its front end slopes down towards the main panel
def ledge(sd,sx):
    X=np.unique(np.r_[np.linspace(XA,2.02,8),np.linspace(2.02,XE,16)]); g=[]; r=.016
    for x in X: zl=zled(x); yw=lin_y(x,zl)+.012; g.append([[x,sd*a,b] for a,b in [(YL+.030,FLOOR),(YL+.022,-.05),(YL,zl-r-.030),(YL,zl-r)]+[(YL+r-r*np.cos(t),zl-r+r*np.sin(t)) for t in np.linspace(.2,np.pi/2,7)]+[(YL+.040,zl),(yw,zl+.001)]])
    m=grid(np.array(g)); tadd('trim_grey',m if m.N[:,2].mean()>0 else m.flip(),11.)
    for i,s in((-1,1),(0,-1)): Lp=np.array(g[i]+[[X[i],g[i][-1][1],FLOOR]]); c=cap_loop(Lp); tadd('trim_grey',c if c.N[:,0].mean()*s>0 else c.flip(),11.)
    x0=2.03; w,H=560.,1050.; o=np.array([x0,(YL if sd>0 else -YL-w/1000),ZL+.0046]); p=BP('side_'+sx,o,(0,1.,0),(1.,0,0),w,H,2.7,rough=.55); X_=(lambda t:t) if sd>0 else (lambda t:w-t); lim=lambda y,m=20.: min(w-2,(lin_y(x0+y*.001,ZL+.006)-YL)*1000-m); inn=9.
    def mod(ya,yb,fr=0.,to=1.):
        ys=np.linspace(ya,yb,7); a=lambda y: inn+(lim(y)-inn)*fr+(1. if fr else 0); b=lambda y: inn+(lim(y)-inn)*to-(1. if to<1 else 0); p.poly_mod([(X_(a(y)),y) for y in ys]+[(X_(b(y)),y) for y in ys[::-1]],[(X_(a(ya)+7),ya+7),(X_(b(ya)-7),ya+7),(X_(a(yb)+7),yb-7),(X_(b(yb)-7),yb-7)],r=1.); return X_((a((ya+yb)/2)+b((ya+yb)/2))/2)
    # tiller: lever that turns about a vertical axis, on both sides
    tx=mod(3,232,0,.52); ty=122.; nd='Tiller_'+sx; p.c.drawCircle(tx,ty,40,p.paint(0x23282D)); p.arc(tx,ty,58,-70,70,LEG,.9); [p.poly([(tx+k*50,ty-40),(tx+k*58,ty-29),(tx+k*45,ty-32)]) for k in(-1,1)]; p.line([(tx,ty-55),(tx,ty-63)],LEG,1.2); p.text(tx,ty+84,'NOSE WHEEL STEERING',2.7); [p.text(tx+k*62,ty-6,t,2.6) for k,t in((-1,'LEFT'),(1,'RIGHT'))]
    p.put(turned([(0,0),(38,0),(38,4),(32,9),(18,12),(18,20),(0,20)],44),tx,ty,'black_plastic'); p.put(turned([(0,18),(16,18),(16,44),(13,49),(0,50)],30),tx,ty,'lever_black',nd); p.put((lambda m:m if m.volume()>0 else m.flip())(sweep(np.array([[[a_*w_,y_,z_+b_*h_] for a_,b_ in [(np.cos(t),np.sin(t)) for t in np.linspace(0,2*np.pi,20,endpoint=False)]] for y_,z_,w_,h_ in((-20,36,3,3),(-18,37,10,7),(0,40,13,8.5),(30,45,11,8),(60,52,9.5,8),(74,56,11,9),(86,58,9,7.5),(89,58.5,3,3))]),None,smooth=55.)),tx,ty,'lever_ivory',nd); anim(nd,'rotate',-p.n,p.P(tx,ty),'controls/tiller',factor=70.); ctl(nd,'controls/tiller','drag','Nose wheel steering tiller',range=[-1,1])
    # outer side: chart and document pocket, map light plate
    ox=mod(3,232,.52,1.); p.put(prism(rr(150,196,8),0,5,bev=1.5,holes=[rr(134,180,5)]),ox,118,'panel_plain'); p.put(slab(134,180,.1,.5,5,0),ox,118,'black_plastic'); p.put(slab(108,150,.6,7.,2,.4),ox,118,'paper'); p.put(slab(112,154,7.,8.6,2,.5),ox,118,'lever_black')
    # cup holder, ash tray lid, jacks
    cx=mod(236,372,0,.40); p.put(turned([(36,-6),(46,-6),(46,1.5),(44,3),(38,3),(36.5,1.5),(36,-6)],44),cx,304,'black_plastic'); p.put(turned([(0,.2),(36,.2),(36,.4),(0,.4)],32),cx,304,'black_plastic'); jx=mod(236,372,.40,1.)
    for i,t in enumerate(('HEADSET','BOOM MIC','HAND MIC')): x=jx+(i-1)*62; p.put(turned([(3.6,0),(10.,0),(10.,2.6),(8.6,4.),(3.6,4.)],20),x,290,'metal_dark'); p.put(turned([(0,.2),(3.6,.2),(3.6,.4),(0,.4)],14),x,290,'black_gloss'); p.text(x,311,t,2.3)
    p.text(jx,254,'AUDIO JACKS',2.6)
    # oxygen mask stowage box
    bx=mod(376,556,0,.55); by=466.; p.put(prism(rr(150,130,6),0,10,bev=1.8,holes=[rr(122,90,4)]),bx,by,'panel_plain'); p.put(slab(122,90,.1,.6,3,0),bx,by,'black_plastic'); [p.put(slab(59,88,3.,8.,3,.8),bx+s*30.5,by,'panel_plain') for s in(-1,1)]; [p.put(slab(21,10,7.8,12.6,3,1),bx+s*16,by,'red_plastic') for s in(-1,1)]; p.text(bx,by+78,'OXYGEN MASK',3.2)
    qx=mod(376,556,.55,1.); p.tog(qx-34,470,f'controls/oxy-n100-{sx}','OxyN100_'+sx,None,('100%','NORMAL'),(1,0),'Oxygen mask regulator NORMAL / 100%',ts=2.2,sz=.8); p.push(qx+36,470,15,15,None,'b/x/oxy-test-'+sx,'OxyTest_'+sx,'Oxygen mask: press to test',label='TEST / RESET',side='b',face=0x8E1512,ls=2.); p.text(qx,404,'OXYGEN',2.8)
    # flight bag bin, waste bin, books
    px=mod(560,800,0,.5); p.put(prism(rr(176,218,8),0,4,bev=1.4,holes=[rr(160,202,5)]),px,680,'panel_plain'); p.put(slab(160,202,.1,.5,5,0),px,680,'black_plastic'); p.put(slab(134,178,.6,5.,2,.4),px,680,'paper'); p.put(slab(138,182,5.,6.4,2,.5),px,680,'lever_black'); rx=mod(560,800,.5,1.); p.put(slab(176,206,0,5,6,2.),rx,680,'panel_plain'); p.put(slab(60,14,5,9,4,1.5,cy=-78),rx,680,'black_plastic'); p.text(rx,574,'STOWAGE',2.8)
    ux=mod(804,1046,0,1.); p.put(slab(330,200,0,5,6,2.),ux,925,'panel_plain'); p.put(slab(70,16,5,9,4,1.5,cy=-72),ux,925,'black_plastic'); p.text(ux,816,'FLIGHT BAG',2.8)
    # torch on the inner face, pocket for books
    y=YL+.012; add('black_plastic',bbox((2.02,sd*(y-.006),.08),(.05,.012,.13),bev=.003)); add('lever_black',cyl((2.02,sd*(y-.026),.00),(2.02,sd*(y-.026),.14),.0150)); add('lever_black',cyl((2.02,sd*(y-.026),.14),(2.02,sd*(y-.026),.172),.0165,.0200)); [add('metal_dark',bbox((2.02,sd*(y-.024),z),(.044,.034,.010),bev=.002)) for z in(.03,.11)]
    tadd('trim_side',bbox((2.55,sd*(YL+.004),.02),(.42,.016,.26),bev=.004),11.); add('paper',bbox((2.55,sd*(YL-.010),.05),(.34,.014,.24),bev=.002)); tadd('trim_side',bbox((2.55,sd*(YL-.020),-.02),(.42,.006,.20),bev=.002),11.)
def floor():
    X=np.linspace(1.14,XW,36); g=[]
    for x in X: w=lin_y(x,FLOOR)+.03; g.append([[x,w*t,FLOOR] for t in np.linspace(-1,1,17)])
    m=grid(np.array(g)); tadd('carpet',m if m.N[:,2].mean()>0 else m.flip(),6.67)
    for sd in(-1,1):
        for dy in(-.135,.135): tadd('floor_metal',bbox((2.42,sd*SEAT_Y+dy,FLOOR+.006),(.86,.030,.012),bev=.002),8.); add('black_plastic',bbox((2.42,sd*SEAT_Y+dy,FLOOR+.0125),(.84,.010,.002),bev=.0005))
    tadd('floor_studs',bbox((3.90,0,FLOOR+.003),(.50,.70,.006),bev=.002),12.5)
# ------------------------------------------------------------------------------------------------ rear: closets on both sides of the passage, wall with the door
XB=3.62; YC_=.62                                                             # front face and inner side of the closets
def closets():
    for sd,sx in SDS:
        zs=np.linspace(FLOOR,1.56,26); prof=[(max(lin_y(XB+.004,z)+.012,YC_+.02),z) for z in zs]; out=np.array([(YC_,FLOOR)]+prof+[(YC_,1.60)]); out=out*[sd,1]; out=out if Polygon(out).exterior.is_ccw else out[::-1]; tadd('trim_side',prism(out,-.02,0,o=(XB,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0),bev=.004),11.); box('trim_side',XB,REAR+.01,sd*YC_,sd*(YC_+.014),FLOOR,1.62,.003)
        f=lambda y0,y1,z0,z1,mat='trim_light': tadd(mat,prism(rrect((y0+y1)/2*sd,(z0+z1)/2,y1-y0,z1-z0,.02),0,.012,o=(XB-.018,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0),bev=.004),11.); grip=lambda y,z: (add('metal_dark',bbox((XB-.034,sd*y,z),(.010,.020,.11),bev=.003)),add('black_plastic',bbox((XB-.031,sd*y,z),(.003,.034,.13),bev=.001)))
        f(.66,1.16,.62,1.38); f(.66,1.16,-.30,.60); f(1.18,1.60,-.30,.60); f(1.18,1.50,.62,1.20); grip(1.11,.80); grip(1.11,.30); grip(1.23,.30); grip(1.23,.80); add('black_plastic',bbox((XB-.033,sd*.91,1.15),(.004,.30,.10),bev=.001)); [add('metal_dark',bbox((XB-.036,sd*.91,1.112+i*.015),(.003,.27,.006),bev=.001)) for i in range(6)]
    tadd('red_plastic',cyl((XB-.075,.70,.02),(XB-.075,.70,.34),.052),8.); add('black_plastic',cyl((XB-.075,.70,.34),(XB-.075,.70,.40),.020,.014)); add('lever_black',beam((XB-.075,.70,.40),(XB-.155,.70,.43),.018,.012)); [add('metal_dark',bbox((XB-.05,.70,z),(.11,.112,.014),bev=.002)) for z in(.09,.27)]       # fire extinguisher
    add('red_plastic',beam((XB-.032,-.70,-.02),(XB-.032,-.70,.34),.022,.016)); add('metal',prism(rounded_poly([(-.07,.30),(.05,.29),(.05,.35),(-.07,.37)],.008,n=3),-.006,.006,o=(XB-.034,-.70,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0),bev=.001))     # crash axe
def rear():
    x=REAR; DYH=.33; DZ=1.50; zt=lin_z(x,0.); pg=[(max(.001,lin_y(x,z)+.02) if z<zt-.012 else .001,z) for z in np.linspace(FLOOR,zt-.001,50)]; a=np.array(pg); poly=np.r_[a,(a*[-1,1])[::-1]]; hole=rounded_poly([(-DYH,FLOOR+.012),(DYH,FLOOR+.012),(DYH,DZ),(-DYH,DZ)],[.004,.004,.04,.04],n=8); f=dict(o=(x,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0))
    tadd('trim_light',prism(poly,-.03,0.,holes=[hole],**f),11.); tadd('trim_side',prism(rounded_poly([(-DYH+.004,FLOOR+.015),(DYH-.004,FLOOR+.015),(DYH-.004,DZ-.004),(-DYH+.004,DZ-.004)],[.004,.004,.036,.016],n=8),-.034,-.004,bev=.004,**f),11.); add('black_plastic',bbox((x+.040,0,.58),(.004,.70,1.90),bev=0)); tadd('trim_grey',prism(rounded_poly([(-DYH-.026,FLOOR),(DYH+.026,FLOOR),(DYH+.026,DZ+.03),(-DYH-.026,DZ+.03)],[.004,.004,.05,.05],n=8),-.012,.012,bev=.005,holes=[hole],**f),11.)
    for cz,h in((1.08,.62),(.20,.90)): tadd('trim_grey',prism(rrect(0,cz,.46,h,.03),0,.004,o=(x+.003,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0),bev=.0015,holes=[rrect(0,cz,.44,h-.02,.024)]),11.)
    yl=-DYH+.055; add('metal',bbox((x-.004,yl,.63),(.014,.052,.20),bev=.004)); add('metal',cyl((x-.008,yl,.66),(x-.050,yl,.66),.010)); add('metal',ellipsoid((x-.060,yl,.66),(.024,.030,.030),22,14)); add('red_plastic',cyl((x-.010,yl,.57),(x-.018,yl,.57),.010)); add('black_gloss',cyl((x+.004,0,1.22),(x-.008,0,1.22),.012)); add('metal',turned([(.012,0),(.018,0),(.018,.004),(.012,.005),(.012,0)],28).xf(np.array([[0,0,-1.],[0,1,0],[1,0,0]]),(x-.002,0,1.22))); [add('metal_dark',cyl((x-.012,DYH+.004,z),(x-.012,DYH+.004,z+.09),.009)) for z in(-.08,.55,1.24)]
def compass():
    c=np.array([1.800,0.,.985])
    with moved(c-np.array([2.60,0,1.105])): S350.compass()
    P,N=ins(1.795,y=0.); add('black_plastic',bbox((1.798,0,(P[2]+c[2]+.028)/2),(.024,.028,max(.02,P[2]-c[2]-.008)),bev=.003)); add('needle_amber',bbox((1.818,0,.926),(.0012,.105,.040),rot((0,1,0),14),bev=0)); add('black_plastic',bbox((1.8165,0,.926),(.0012,.113,.048),rot((0,1,0),14),bev=0))
def under_glareshield(n0):
    """removes the lower parts of the window frames that lie inside the glareshield"""
    from scipy.spatial import cKDTree
    if H7.FAIR is not None:                                                  # the smooth lining of liner.py stays closed; only the sill of the windshield would look out under the glareshield
        Ls=sc.nodes['Cockpit']['trim_frame']; T=np.concatenate([g.P for g,_ in sc.nodes['Cockpit']['glareshield']]); K=cKDTree(T[:,:2])
        for i,(g,fx) in enumerate(Ls):
            if g.P is not None and len(g.F)>4000:
                c=g.P[g.F]; d,k=K.query(c[...,:2].reshape(-1,2)); d,k=d.reshape(-1,3),k.reshape(-1,3); hide=((c[...,2]<T[k,2]+.036)&(c[...,2]<FEZ+.068)&(c[...,2]>FEZ+.004)&(c[...,0]<1.82)&(np.abs(c[...,1])>.14)&(d<.075)).all(1); Ls[i]=(Mesh(g.P,g.N,g.F[~hide],g.UV),fx)
        return
    T=np.concatenate([g.P for g,_ in sc.nodes['Cockpit']['glareshield']]); K=cKDTree(T[:,:2])
    for mt in('trim_frame','rubber_black'):
        Ls=sc.nodes['Cockpit'][mt]
        for i,(g,fx) in enumerate(Ls):
            if mt=='trim_frame' and i<n0: continue
            c=g.P[g.F]; d,k=K.query(c[...,:2].reshape(-1,2)); d,k=d.reshape(-1,3),k.reshape(-1,3); hide=((c[...,2]<T[k,2]-.005)&(c[...,0]<2.03)&(d<.05)).all(1)
            if hide.any(): Ls[i]=(Mesh(g.P,g.N,g.F[~hide],g.UV),fx)
def lights(L):
    k=[L('dome-'+s,ins(3.12,y=sd*.30,d=.035)[0],[-.1,-sd*.1,-1],150,6.,'cockpit/dome') for sd,s in SDS]+[L('flood-main-'+s,[1.725,y,.535],[-.62,0,-1],140,.12,'cockpit/flood') for y,s in((-.48,'l'),(0.,'c'),(.48,'r'))]
    k+=[L('flood-mcp',[1.965,0.,1.045],[-.55,0,-1],76,.45,'cockpit/console-l'),L('flood-pedestal',[2.44,0.,1.22],[-.10,0,-1],48,1.4,'cockpit/flood-ped')]+[L('map-'+s,ins(2.30,y=sd*.60,d=.065)[0],[-.45,-sd*.05,-1],36,3.0,'cockpit/map-'+s) for sd,s in SDS]+[L('map-obs',ins(2.95,y=.16,d=.065)[0],[-.12,0,-1],40,2.4,'cockpit/map-obs')]
    return k+[L('floor-'+s,[1.70,sd*.52,.10],[.12,0,-1],130,.30,'cockpit/flood') for sd,s in SDS]+[L('closet-'+s,[3.30,sd*.90,1.25],[1.,0,-.75],100,.7,'cockpit/floor-l') for sd,s in SDS]
def build():
    lining(); n0=len(sc.nodes['Cockpit']['trim_frame']); overhead_housing(); ceiling(); window_details(); glareshield(); under_glareshield(n0); front(); bodies(); floor(); closets(); rear(); compass()
    for sd,sx in SDS: ledge(sd,sx)
