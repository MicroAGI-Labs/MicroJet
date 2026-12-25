"""Cabin of the A330 / A340 flight deck: lining with the six windows of this nose, glareshield, side consoles, footwells, pedestal body, floor, coat room,
door wall, ceiling fittings.   Aircraft frame, metres; the layout follows the general arrangement drawings of the flight deck."""
from lay330 import *
import shell as S350
from fuselage import F,Ux,xU,pane,side_poly,plan_poly,phi_at_z,phi_at_y,y_side,z_top,offset_uvphi
from shell import D,Lin,ring3,windows,posts,curve
from main330 import GSE
from functools import lru_cache
def _memo(fn):
    c=lru_cache(None)(lambda *a: float(fn(*a)))
    return lambda *a: c(*map(float,a)) if all(np.ndim(v)==0 for v in a) else fn(*a)
y_side,phi_at_z,phi_at_y,z_top=map(_memo,(y_side,phi_at_z,phi_at_y,z_top))      # both sides of the cabin ask for the same points
def ins(x,y=None,z=None,sd=1,d=D):
    """point on the lining (depth d below the skin) and outward normal there, given by plan position (x,y) or side position (x,z)"""
    ph=float(phi_at_y(x,abs(y)))*(1 if y>=0 else -1) if y is not None else float(phi_at_z(x,z))*sd; U=np.array([float(Ux(x))]); N=fd_normal(F,U,np.array([ph]))[0]; return F(U,np.array([ph]))[0]-N*d,N
def lin_uv(x,y,d=D):
    """(U,phi) of the point of the lining that lies at the plan position (x,y)"""
    a,b=x,abs(y)
    for _ in range(12): p,_n=ins(a,y=b,d=d); a+=x-p[0]; b=max(0.,b+abs(y)-p[1])
    return float(Ux(a)),float(phi_at_y(a,b))*(1 if y>=0 else -1)
def frame_at(P,N,along=(1,0,0)):
    """columns: along, upwards in the surface, into the cabin"""
    n=-N; e=unit(np.asarray(along,float)-n*np.dot(along,n)); u=np.cross(n,e); R=np.stack([e,u,n],1); return R if u[2]>=0 else R@np.diag([-1,-1,1])
def patch(q,mat,d,scale=11.,rim=None,th=0.):
    """panel lying in the lining: q = outline in (U,phi)"""
    us=np.linspace(q[:,0].min(),q[:,0].max(),14); vs=np.linspace(q[:,1].min(),q[:,1].max(),14); m=trim(Lin(d),us,vs,Polygon(q),eps=1e-3).flip(); tadd(mat,m,scale) if scale else add(mat,m)
    if rim: P=F(q[:,0],q[:,1])-fd_normal(F,q[:,0],q[:,1])*(d-.001); add(rim,tube(np.vstack([P,P[:2]]),.0022,6,cap=False))
    if th: P=F(q[:,0],q[:,1]); N=fd_normal(F,q[:,0],q[:,1]); m=grid(np.stack([P-N*(d-th),P-N*d],1),cu=True); W=P-P.mean(0); s=(m.N.reshape(len(P),2,3)[:,0]*W).sum(); tadd(mat,m if s>0 else m.flip(),scale or 11.)
def sidep(pts,r,sd=1): q=rounded_poly(pts,r,n=6,ne=5); return side_poly(q,1)*[1,sd]
# ------------------------------------------------------------------------------------------------ lining
X0=1.12
def lining():
    us=Ux(np.linspace(X0,REAR+.03,130)); lim=lambda x: phi_at_z(np.asarray(x,float),FLOOR-.05); vs=np.linspace(-130,130,176); holes=[Polygon(offset_uvphi(pane(i)*[1,sd],.046)) for sd in(1,-1) for i in(1,2,3)]
    xs=np.linspace(X0,REAR+.03,70); lo=lim(xs); body=Polygon(np.r_[np.c_[Ux(xs),lo],np.c_[Ux(xs),-lo][::-1]])
    up=np.array([(2.16,1.395),(2.34,1.335),(2.80,1.325),(3.24,1.31),(3.44,1.24),(3.56,1.08),(3.60,.86)]); phu=[float(phi_at_z(x,z)) for x,z in up]; from scipy.interpolate import PchipInterpolator as PC; q_=np.linspace(0,21.6,14); up=np.vstack([np.c_[PC([0,8,15,21.6,29.7],[2.045,2.052,2.092,2.17,2.34])(q_),q_*0],up[1:]]); phu=list(q_)+phu[1:]
    low=[(3.60,.50),(3.52,.40),(2.2,.40),(1.7,.40)]; phl=[float(phi_at_z(x,z)) for x,z in low]; pf=float(phi_at_z(X0,.40)) if .40<float(z_top(X0)) else 60.
    R=[(float(Ux(X0-.02)),0)]+[(float(Ux(x)),p) for (x,_),p in zip(up,phu)]+[(float(Ux(x)),p) for (x,_),p in zip(low,phl)]+[(float(Ux(X0-.02)),pf)]
    belt=Polygon(np.array(R)).union(Polygon(np.array(R)*[1,-1])).buffer(0); g=.0025; wall=body.difference(belt.buffer(g))
    zs=.70; top=Polygon([(us[0],-1)]+[(float(Ux(x)),float(phi_at_z(x,zs))) for x in np.linspace(1.6,REAR+.1,24)]+[(float(Ux(x)),-float(phi_at_z(x,zs))) for x in np.linspace(REAR+.1,1.6,24)])
    import ovh330; o=np.array(OVH_O); c=np.array(Polygon(ovh330.CUT[0]).buffer(17.).exterior.coords)[:-1]; ov=np.array([(o+np.array([0,1.,0])*a*.001+OVH_V*b*.001)[:2] for a,b in c]); ov=np.concatenate([ov+(np.roll(ov,-1,0)-ov)*t for t in(0,.25,.5,.75)],1).reshape(-1,2); holes=holes+[Polygon([lin_uv(x,y) for x,y in ov]).buffer(0)]     # opening for the overhead panel
    for mat,reg in(('trim_frame',belt.intersection(body)),('trim_light',wall.intersection(top)),('trim_side',wall.difference(top.buffer(g)))): tadd(mat,trim(Lin(D),us,vs,reg,holes,eps=1e-3).flip(),11.)
    add('black_plastic',trim(Lin(D-.006),us[::3],vs[::3],body,holes,eps=1e-3).flip())
    strip=lambda U,ph,w=.008,h=.0028,mat='trim_grey': (lambda P,N: [(lambda m: tadd(mat,m if (m.N*(np.array([2.9,0,.6])-m.P)).sum()>0 else m.flip(),11.))(sweep(np.array([[p-n*k+unit(np.cross(n,t))*q for q,k in((-w,D-.001),(-w+.0015,D+h),(w-.0015,D+h),(w,D-.001))] for p,n,t in zip(P,N,np.gradient(P,axis=0))]),None,closed=False))])(F(U,ph),fd_normal(F,U,ph))
    us_,ph_=np.array([float(Ux(x)) for x,_ in up]),np.array(phu,float); k=np.r_[-ph_[::-1],ph_[1:]]; u_=np.r_[us_[::-1],us_[1:]]; q=curve(np.c_[u_,k/100.,k*0],260); strip(q[:,0],q[:,1]*100.)            # joint strips: ceiling / window lining / side panels
    for sd in(-1,1): xs=np.linspace(1.72,3.515,70); strip(Ux(xs),sd*np.array([float(phi_at_z(x,.40)) for x in xs]))
    for x in(3.28,3.62):                                                    # joints of the ceiling panels
        pm=float(phi_at_z(x,1.33)); ph=np.linspace(-pm,pm,70); P=F(np.full(70,Ux(x)),ph)-fd_normal(F,np.full(70,Ux(x)),ph)*(D+.001); tadd('trim_grey',sweep([np.array([p+np.array([dx,0,0])-unit(np.array([0,p[1],p[2]-.2]))*dz for dx,dz in((-.016,0),(-.012,.005),(.012,.005),(.016,0))]) for p in P],None,closed=False),11.)
def ceiling():
    """beam over the side windows, overhead outlets, stowages, lamps, assist handles"""
    def mount(m,x,y,mat,scale=None,h=0.,along=(1,0,0)): P,N=ins(x,y=y); R=frame_at(P,N,along); q=m.xf(R,P-N*h); (tadd(mat,q,scale) if scale else add(mat,q)); return P,-N,R
    for sd in(-1,1):
        X=np.r_[np.linspace(2.02,2.30,10),np.linspace(2.34,REAR-.004,34)]; zc=np.interp(X,[2.02,2.12,2.30,3.2,REAR],[1.335,1.322,1.300,1.292,1.285]); sec=[]
        for x,z in zip(X,zc):
            p,N=ins(x,z=z,sd=sd,d=D-.012); n=-N; u=unit(np.array([0,0,1.])-n*n[2]); k=np.interp(x,[2.02,2.16],[.35,1.]); q=[(-.004,.036),(.040*k,.030),(.052*k,.020),(.055*k,.004),(.052*k,-.018),(.040*k,-.030),(-.004,-.037)]; sec.append(np.array([p+n*a+u*b for a,b in q]))
        m=sweep(np.array(sec),None,smooth=40); m=m if m.volume()>0 else m.flip(); tadd('trim_grey',m,11.)
        for xa,xb in((2.36,2.58),(2.70,3.02)):                                # window outlets (slots) in the beam
            for dz in(-.006,.002,.010):
                P=[]
                for x in np.linspace(xa,xb,12): p,N=ins(x,z=float(np.interp(x,X,zc)),sd=sd,d=D-.012); n=-N; u=unit(np.array([0,0,1.])-n*n[2]); P.append(p+n*.0548+u*dz)
                add('black_plastic',tube(np.array(P),.0019,6))
        patch(sidep([(2.42,1.42),(2.95,1.44),(2.95,1.60),(2.55,1.58)],.03,sd),'trim_light',D+.003,rim='rubber_black')                       # boomset stowage / jack panel lid
        patch(sidep([(3.02,1.44),(3.24,1.445),(3.24,1.66),(3.02,1.63)],.03,sd),'trim_light',D+.003,rim='rubber_black')                      # escape rope stowage
        patch(sidep([(3.33,1.42),(3.58,1.42),(3.58,1.70),(3.33,1.70)],.035,sd),'trim_light',D+.003,rim='rubber_black')
        for x,z in((2.70,1.445),(3.13,1.475),(3.455,1.455)): P,N=ins(x,z=z,sd=sd,d=D+.003); R=frame_at(P,N); add('black_plastic',prism(rrect(0,0,.074,.026,.010),0,.003,bev=.001).xf(R,P)); add('metal_dark',prism(rrect(0,0,.048,.011,.004),.002,.0055,bev=.001).xf(R,P))
        # loudspeaker/outlet louvre, ceiling light, reading light, individual air outlet
        y=.545; mount(prism(rrect(0,0,.24,.125,.02),0,.012,bev=.004,holes=[rrect(0,0,.205,.09,.012)]),3.02,sd*y,'trim_grey',11.); mount(prism(rrect(0,0,.207,.092,.012),0,.007),3.02,sd*y,'dome_light')
        mount(prism(rrect(0,0,.20,.13,.018),0,.010,bev=.004),3.45,sd*.62,'trim_grey',11.); [mount(bbox((0,a,.0105),(.17,.006,.004),bev=.001),3.45,sd*.62,'black_plastic') for a in np.linspace(-.045,.045,7)]
        mount(turned([(0,0),(.036,0),(.036,.006),(.031,.011),(.022,.012),(.020,.006),(0,.006)],40),2.72,sd*.555,'black_plastic'); mount(turned([(0,.005),(.011,.005),(.013,.014),(.009,.018),(0,.018)],24),2.72,sd*.555,'metal_dark')
        P,n,R=mount(turned([(0,0),(.028,0),(.028,.008),(.024,.012),(0,.012)],36),2.44,sd*.52,'black_plastic'); d=unit(np.array([2.02,sd*.54,.25])-P-n*.03); add('black_plastic',cyl(P+n*.014,P+n*.016+d*.048,.014,.020)); add('lens_reading',cyl(P+n*.016+d*.0482,P+n*.016+d*.0492,.0175))
        # assist handle above the windshield
        a,_=ins(2.075,y=sd*.50); b,_=ins(2.125,y=sd*.62); Na,Nb=ins(2.075,y=sd*.50)[1],ins(2.125,y=sd*.62)[1]; pts=[a+Na*.004,a-Na*.020,a*.86+b*.14-Na*.030,b*.86+a*.14-Nb*.030,b-Nb*.020,b+Nb*.004]; add('soft_black',hose(pts,.0075,34,14)); [add('black_plastic',cyl(p+n*.002,p-n*.008,.015,.012)) for p,n in((a,Na),(b,Nb))]
        # sun visor stowed along the upper edge of the windshield
        P=[ins(1.765+.225*t+.03*t*(1-t),y=sd*(.16+.44*t)) for t in np.linspace(0,1,16)]; G=[]
        for p,n in P: tt=unit(P[-1][0]-P[0][0]); u=np.cross(tt,n); u=u if u[0]>0 else -u; G.append((p-n*.020,n,u))
        for h0,h1,mat,th in((.030,.118,'visor',.0035),(.018,.034,'black_plastic',.009)): m=sweep(np.array([np.array([p+u*h0-n*th/2,p+u*h1-n*th/2,p+u*h1+n*th/2,p+u*h0+n*th/2]) for p,n,u in G]),None); add(mat,m if m.volume()>0 else m.flip())
        for i in(1,-2): p,n,u=G[i]; add('metal_dark',cyl(p+u*.026+n*.018,p+u*.026-n*.006,.008))
    # eye reference: three balls on the centre post
    P,N=ins(1.70,y=0.,d=D+.004); b=P+np.array([.012,0,-.024]); add('black_plastic',bbox(b,(.020,.052,.012),bev=.002))
    for dy,mat,dx in((-.015,'ball_red',.004),(0,'ball_white',-.0045),(.015,'ball_red',.004)): add(mat,ellipsoid(b+[dx,dy,-.012],(.0048,)*3,16,10)); add('metal_dark',cyl(b+[dx,dy,-.008],b+[dx,dy,.0],.0011,n=8))
def window_details():
    for sd in(-1,1):
        # sliding window: opening handle and its rail
        p,N=ins(2.575,z=.84,sd=sd,d=D+.018); n=-N; q,M=ins(2.575,z=.98,sd=sd,d=D+.018); add('black_plastic',prism(rrect(0,0,.030,.075,.010),-.02,.006,bev=.002).xf(frame_at(p,N),p)); add('metal',cyl(p,p+n*.022,.008)); add('lever_black',hose([p+n*.018,p*.7+q*.3+n*.024,q+n*.022],.0085,16,12)); add('red_plastic',ellipsoid(q+n*.022,(.012,.012,.014),14,10))
        # roller sunblind cassettes under the side windows, air conditioning outlet below them
        for xa,xb,za in((2.03,2.50,.515),(2.66,3.20,.515)):
            P=[ins(x,z=za,sd=sd,d=D+.012)[0] for x in np.linspace(xa,xb,18)]; tadd('trim_grey',tube(np.array(P),.0165,16),11.); add('metal',tube(np.array(P)[1:-1]+np.array([0,-sd*.010,.017]),.0032,8)); add('black_plastic',tube(np.array(P)[8:10]+np.array([0,-sd*.014,.020]),.006,8))
        xs=np.linspace(2.36,3.10,30); 
        for za,zb,mat,d0 in((.352,.452,'trim_grey',.012),): G=np.array([[ins(x,z=z,sd=sd,d=D+dd)[0] for z,dd in((za,0),(za+.004,d0),(zb-.004,d0),(zb,0))] for x in xs]); m=grid(G); c=G.mean((0,1)); m=m if (m.N[:,1].mean()*-sd)>0 else m.flip(); tadd(mat,m,11.)
        for z in np.linspace(.366,.438,7): add('black_plastic',tube(np.array([ins(x,z=z,sd=sd,d=D+.0125)[0] for x in xs[1:-1]]),.0024,6))
        for x in np.linspace(2.45,3.0,5): add('trim_grey',tube(np.array([ins(x,z=z,sd=sd,d=D+.0135)[0] for z in np.linspace(.358,.446,6)]),.0028,6))
        # outlet along the sill of the sliding window
        q=[ins(x,z=float(np.interp(x,[1.97,2.10,2.50],[.590,.572,.566])),sd=sd,d=D+.001)[0] for x in np.linspace(2.03,2.48,24)]
        for off in(-.005,.002): add('black_plastic',tube(np.array(q)+[0,0,off],.0018,6))
        # headset on its hook behind the fixed window
        p,n=ins(3.42,z=.86,sd=sd); R=np.stack([[1,0,0],np.cross(-n,[1,0,0]),-n],1); R[:,1]=unit(R[:,1]); R[:,1:2]*=np.sign(R[2,1]); c=p-n*.045; add('black_plastic',cyl(p,p-n*.05,.008)); add('black_plastic',cyl(p-n*.045,p-n*.052,.014)); a=np.radians(np.linspace(-105,105,30)); arc=np.array([[.082*np.sin(t),.090*np.cos(t)-.088,0] for t in a])@R.T+c; add('black_plastic',tube(arc,.0055,10)); add('leather_dark',tube(arc[8:22],.0095,10))
        for s in(-1,1): q0=(np.array([[s*.079,-.112,0],[s*.083,-.128,0]])@R.T)+c; add('black_plastic',tube(q0,.004,8)); ax=R@[s,0,0]; k=R@np.array([s*.083,-.128,0])+c; add('black_plastic',ellipsoid((0,0,0),(.016,.036,.028),20,12).xf(R,k+ax*.006)); add('leather_dark',ellipsoid((0,0,0),(.013,.038,.031),20,12).xf(R,k-ax*.010))
        add('metal_dark',hose([R@[-.083,-.150,.0]+c,R@[-.075,-.185,-.0]+c,R@[-.03,-.205,.01]+c],.0022,16,6)); add('black_plastic',ellipsoid(R@[-.022,-.206,.012]+c,(.010,.008,.008),12,8)); add('rubber_black',hose([R@[.085,-.16,0]+c,R@[.09,-.26,-.01]+c,R@[.05,-.36,-.02]+c,R@[.09,-.46,-.02]+c],.0028,40,6))
# ------------------------------------------------------------------------------------------------ glareshield
def lip_line():
    e1,e2,e3=GSE['r'],GSE['r2'],GSE['r3']; o=lambda e,a,k=.007: np.array([e[0]-k*C(a),e[1]+k*S(a),.822+(e[2]-.812)])                        # just forward of the upper edges of the panels
    return np.array([(1.678,0.,.822),(1.678,.24,.822),(1.6783,.33,.822),(1.6862,.47,.822)]+[tuple(o(e1,16)),tuple(o((e1+e2)/2,32)),tuple(o(e2,47)),tuple(o((e2+e3)/2,62)),tuple(o(e3,58)),(1.965,.842,.787),(2.055,.922,.760),(2.150,1.010,.728),(2.245,1.095,.698)])
def glareshield():
    n=180; q=pane(1); P,N,W=ring3(q); j=sorted([i for i in range(len(q)) if P[i,2]<.80 and W[i,2]<-.15 and P[i,1]>.085],key=lambda i:P[i,1]); B1=(P-N*.085+W*.040)[j]; q2=pane(2); P2,N2,W2=ring3(q2); j2=sorted([i for i in range(len(q2)) if W2[i,2]<-.5 and P2[i,0]>1.965],key=lambda i:P2[i,0]); B2=(P2-N2*.085+W2*.040)[j2]
    B=np.vstack([[B1[0][0]-.012,0,B1[0][2]],B1[::3],B2[::3]]); B=B[np.r_[True,np.linalg.norm(np.diff(B,axis=0),axis=1)>.012]]; e=np.argmin(np.abs(B[:,0]-2.335)); B=curve(B[:e+1],n); LIP=lip_line(); w_,wn=ins(2.345,z=.672,d=D-.012); B[-6:]=B[-6:]+(w_-B[-6:])*np.linspace(0,1,6)[:,None]; LIP=np.vstack([LIP,w_]); A=curve(LIP,n); globals().__setitem__('LIPC',A)
    # corresponding points: equal share of the length on both edges, but the straight centre part stays straight
    T=[]; sA=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]; end=lambda q: np.sqrt(np.clip(1-(1-np.clip((q[-1]-q)/.060,0,1))**2,0,1))                       # rounded outer end: all surfaces shrink to one point
    for a,b,e_ in zip(A,B,end(sA)):
        d=b-a; L=np.hypot(d[0],d[1]); fw=np.r_[d[:2]/L,0] if L>.012 else fw; r=min(.013,L*.13); k=min(1.,L/.10); pts=[a+fw*min(.055,L*.45)+[0,0,-.0145*k],a+fw*min(.012,L*.2)+[0,0,-.0145*k]]+[a+fw*(r-r*np.cos(t))+np.array([0,0,-r+r*np.sin(t)]) for t in np.linspace(-.9,np.pi/2,10)]+[a+fw*r+(b-a-fw*r)*t+np.array([0,0,1])*(np.sin(np.pi*t)*.004*min(1,L/.35)**2) for t in np.linspace(0,1,34)[1:]]; c_=a+[0,0,-.008]; T.append([c_+(t_-c_)*e_ for t_ in pts])
    G=np.array(T); m=grid(np.concatenate([G[::-1]*[1,-1,1],G[1:]])); m=m if m.N[:,2].mean()>0 else m.flip(); tadd('glareshield',m,9.)
    # fascia behind the panels, underside back to the instrument panel
    K=curve(LIP,150); t=np.gradient(K[:,:2],axis=0); nr=np.c_[t[:,1],-t[:,0]]; nr/=np.linalg.norm(nr,axis=1,keepdims=True); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K[:,:2],axis=0),axis=1))]; sy=lambda y: np.interp(y,K[:,1],s); k1,k2,k3=sy(.62),sy(.705),sy(.782); hh=np.interp(s,[0,k1-.004,k1+.004,k3,k3+.12,s[-1]],[.088,.088,.079,.077,.062,.022]); of=np.interp(s,[0,k1,k2,k3,s[-1]],[.0125,.0125,.010,.012,.003]); f=[]; global SOF; SOF=[]
    ta=end(s)
    for p,n_,h,o,e_ in zip(K,nr,hh,of,ta):                                        # (the underside follows in front())
        v=np.r_[n_,0]; c_=p+[0,0,-.008]; SOF.append(c_+(p-v*.012+[0,0,-h-.0085]-c_)*e_); f.append([c_+(t_-c_)*e_ for t_ in(p-v*.010+[0,0,-.012],p-v*.001+[0,0,-.013],p+v*o+[0,0,-h],p+v*(o-.004)+[0,0,-h-.006],p-v*.012+[0,0,-h-.0085])])
    f=np.array(f); m=grid(np.concatenate([f[::-1]*[1,-1,1],f[1:]])); m=m if m.N[:,0].mean()>0 else m.flip(); tadd('soft_black',m,9.)
    for sd in(-1,1): add('flood_light',sweep([np.array([p+np.r_[-v*.020,0]*[1,1,1]+[dx,0,-h-.0098+dz] for dx,dz in((-.005,0),(-.004,-.002),(.004,-.002),(.005,0))])*[1,sd,1] for p,v,h in list(zip(K,nr,hh))[:96]],None,closed=False))
# ------------------------------------------------------------------------------------------------ front structure
ctop=lambda x: .288-(x-1.80)*.035                                             # top of the side consoles
def yin(x): return float(np.interp(x,[1.80,2.262,2.30,2.70,2.74,2.98],[.80,.80,.975,.975,.915,.915]))                                        # their inner edge: recess for the foot step beside the seat
def front():
    pn={p.name:p for p in panels}
    for sd,sx in((-1,'l'),(1,'r')):
        # panel with the lights of this side, footwarmer, air outlet (513VU / 514VU)
        a=47.; h=np.array([C(a),-sd*S(a),0]); u=np.array([sd*S(a),C(a),0]); v=h*S(TILT)+np.array([0,0,-C(TILT)]); o=pn['out_'+sx]; e=(o.P(0,0) if sd<0 else o.P(o.w,0))+np.array([.003,sd*.004,-.016]); w,H=186.,236.; q=P3('lt_'+sx,e if sd>0 else e-u*w/1000*1.,u,v,w,H,6.,ts=1.3); X=(lambda t: t) if sd>0 else (lambda t: w-t); q.module(0,0,w,H,True)
        q.frame(8,12,w-16,66,'LT',th=2.6); L=[('CEILING',f'controls/light-dome-{sx}','Ceil',('ON','OFF'),(1,0)),('MAP',f'controls/light-map-{sx}','Map',('ON','OFF'),(1,0)),('CONSOLE &\nFLOOR',f'controls/light-console-{sx}','Cons',('BRT','DIM','OFF'),(1,.4,0))]
        for i,(l,pr,nm,ps,vs) in enumerate(L): q.toggle(X(34+i*56),50,pr if i else 'controls/light-dome','Sw_Lt'+nm+'_'+sx,l,ps,vs if i else (1,0),tip=l.replace('\n',' ')+' light',ts=2.,ls=2.1,sz=.85)
        q.toggle(X(34),112,f'controls/foot-warmer-{sx}','Sw_FootWarm_'+sx,'FOOT WARMER',('ON','OFF'),(1,0),tip='Foot warmer',ts=2.,ls=2.1,sz=.85); x,y=X(116),140.; q.put(turned([(0,-3),(36,-3),(36,0),(44,0),(44,3),(40,7.5),(33,7.5),(31,2),(0,2)],56),x,y,'black_plastic')
        for t in(-.6,-.2,.2,.6): q.put(slab(60*np.sqrt(1-t*t*.9),2.4,2.4,8.5,1,.3,cy=t*30),x,y,'black_plastic',rot=18*sd)
        q.text(X(116),194,'AIR OUTLET',2.1); q.put(prism(rr(58,46,3),0,3.4,bev=1.,holes=[rr(50,38,2)]),X(38),200,'panel_plain'); q.put(slab(50,38,-.0,.5,2,0),X(38),200,'black_plastic'); q.text(X(38),170,'PENS',2.1)
        # apron from that panel down to the console, and the filler to the side wall
        A=[q.P(X(t),H-1,-1.) for t in np.linspace(0,w,8)]; Z=[ctop(max(p[0],1.8))-.004 for p in A]; g=np.array([[p,p+np.array([-.012,sd*.004,-.012]),np.array([p[0]-.004,p[1],(p[2]+z)/2]),np.array([p[0]+.006,p[1]-sd*.002,z])] for p,z in zip(A,Z)]); m=grid(g); m=m if m.N[:,0].mean()>0 else m.flip(); tadd('trim_grey',m,11.)
        # filler between that panel and the side wall, in front of the lower corners of the window frames
        G=[]; x1=2.095; Sx=np.linspace(0,1,22); ease=lambda k: k*k*(3-2*k)
        for t in np.linspace(0,1,20):
            row=[]
            for s in Sx:
                zt=.676-.018*s; z=zt+(ctop(1.86)-.004-zt)*t; k=np.clip((e[2]-z)/(H*.001*C(TILT)),0,1); E=q.P(X(w-.5),H*k,-1.); x=E[0]+(x1-E[0])*(1-(1-s)**1.25); up_=ease(np.clip((z-.47)/.08,0,1)); end=ease(np.clip((s-.72)/.28,0,1)); lim=(D+.018+(.052)*up_)*(1-end)+(D-.012+.018*up_)*end; ya=float(y_side(x,z))-lim; y=abs(E[1])+(float(y_side(x1,z))-D-abs(E[1]))*s; row.append([x,sd*(min(y,ya) if s<.9 else ya*end+min(y,ya)*(1-end)),z])
            G.append(row)
        G=np.array(G); m=grid(G); m=m if m.N[:,0].mean()>0 else m.flip(); tadd('trim_grey',m,11.)
        # underside of the glareshield: from the lower edge of its fascia to the upper edges of the panels, of the filler and to the window sill
        c=lambda p,q_: q_.P(p,.5,-1.6)*[1,sd,1]; KB=np.array(SOF); mm=c(642 if sd>0 else 2,pn['main']); Tp=[mm*[1,0,1],mm,c(o.w if sd>0 else 0,o),c(w if sd>0 else 0,q)]; ky=[0.,.617,.702,.786]; F2=G[0]*[1,sd,1]; Tp+=[p for p in F2[3::3]]; ky+=list(np.interp(F2[3::3][:,0],KB[60:,0],KB[60:,1])); xs=np.linspace(2.15,2.345,5); Tp+=[np.array([x,float(y_side(x,.658))-D+.004,.658]) for x in xs]; ky+=list(np.interp(xs,KB[60:,0],KB[60:,1])); ky=np.maximum.accumulate(np.array(ky)+np.arange(len(ky))*1e-6); Tp=np.array(Tp)
        yy=np.unique(np.r_[KB[:,1],ky[:4]]); A_=np.stack([np.interp(yy,KB[:,1],KB[:,k]) for k in range(3)],1); B_=np.stack([np.interp(yy,ky,Tp[:,k]) for k in range(3)],1); g=np.stack([A_+(B_-A_)*t+np.array([0,0,.004*np.sin(np.pi*t)]) for t in np.linspace(0,1,7)],1)*[1,sd,1]; m=grid(g); m=m if m.N[:,2].mean()<0 else m.flip(); tadd('soft_black',m,9.)
        # knee bolster under the tables and the outer panels
        pr=curve([(1.6885,0,.4125),(1.703,0,.402),(1.702,0,.390),(1.68,0,.381),(1.45,0,.376)],14); g=np.array([[[p[0]+max(0.,y-.612)*.404,sd*y,p[2]] for p in pr] for y in np.linspace(.279,.752,24)]); w_=np.clip((.752-np.abs(g[:,:,1]))/.035,0,1)**.5; g[:,:,0]=g[:,:1,0]-.004+(g[:,:,0]-g[:,:1,0]+.004)*w_; g[:,:,2]=g[:,:1,2]+(g[:,:,2]-g[:,:1,2])*(.55+.45*w_); m=grid(g); m=m if m.N[:,0].mean()>0 else m.flip(); tadd('trim_grey',m,11.)
        tadd('trim_grey',prism([(1.688,.411),(1.7215,.3135),(1.738,.3225),(1.738,FLOOR),(1.46,FLOOR),(1.46,.411)],-.005,.005,o=(0,sd*.2775,0),ex=(1,0,0),ey=(0,0,1),bev=.002),11.)
        # footwell: carpeted heel plate with studs, side shield to the console
        tadd('floor_studs',bbox((1.66,sd*SEAT_Y,FLOOR+.004),(.46,.44,.008),bev=.002),12.5)
    m_=pn['main']; back=lambda x0,x1,y0,y1,z: m_.put(slab(x1-x0,y1-y0,z-3.,z,1,0),(x0+x1)/2+644.,(y0+y1)/2,'black_plastic'); back(-642,642,2,305,-34.); back(-276,276,300,406,-34.)
    add('black_plastic',bbox((1.44,0,.545),(.02,1.42,.34),bev=.001)); add('black_plastic',bbox((1.54,0,.716),(.20,1.24,.004),bev=.0005)); tadd('soft_black',bbox((1.275,0,.05),(.012,1.74,.66),rot((0,1,0),-12),bev=.001),8.)
def pedestal_body():
    t5=float(np.tan(np.radians(PED_TILT))); top=lambda x: PED_O[2]-.0065-(x-PED_O[0])*t5; xa,xb,xc=PED_O[0]-.006,PED_O[0]+.5475*C(PED_TILT),PED_O[0]+PED_H*.001*C(PED_TILT)+.006
    for sd in(-1,1):
        for x0,x1,w in((xa,xb,.2775),(xb-.004,xc,.2425)): tadd('trim_grey',prism([(x0,top(x0)+.0045),(x1,top(x1)+.0045),(x1,FLOOR),(x0,FLOOR)],-.006,.006,o=(0,sd*w,0),ex=(1,0,0),ey=(0,0,1),bev=.003),11.); tadd('floor_metal',bbox(((x0+x1)/2,sd*(w+.008),FLOOR+.055),(x1-x0-.01,.005,.10),bev=.002),8.)
        for x0,x1,w in((xa,xb,.267),(xb,xc,.232)): add('black_plastic',prism([(x0,top(x0)-.010),(x1,top(x1)-.010),(x1,top(x1)-.016),(x0,top(x0)-.016)],-.013,.013,o=(0,sd*w,0),ex=(1,0,0),ey=(0,0,1),bev=.001))         # closes the slit beside the panels
        tadd('trim_grey',bbox((xb,sd*.260,(top(xb)+FLOOR)/2+.002),(.010,.044,top(xb)-FLOOR),bev=.003),11.)
        # checklist pocket on the outer face
        tadd('trim_side',bbox((2.05,sd*.2885,.10),(.26,.018,.17),bev=.006),11.); add('black_plastic',bbox((2.05,sd*.2885,.186),(.236,.010,.003),bev=.001)); add('paper',bbox((2.05,sd*.2885,.190),(.205,.004,.018),bev=.001))
    tadd('trim_grey',bbox((xc+.004,0,(top(xc)+FLOOR)/2+.002),(.012,.496,top(xc)-FLOOR+.004),bev=.004),11.); add('black_plastic',bbox(((xa+xc)/2,0,.150),(xc-xa-.02,.47,.004),rot((0,1,0),PED_TILT),bev=.001))
    # handset at the rear end of the pedestal
    from pedestal import handset
    x=xc+.012; add('black_plastic',prism(rrect(0,0,.075,.235,.018),-.004,.014,o=(x,-.02,.115),ex=(0,1,0),ey=(0,0,1),bev=.004)); add('black_plastic',tube(np.array([(x+.030,-.02,z) for z in np.linspace(.045,.185,12)]),.0135,14)); [add('black_plastic',ellipsoid((x+.022,-.02,z),(.021,.026,.026),18,12)) for z in(.030,.200)]; add('rubber_black',hose([(x+.02,-.02,.012),(x+.03,.03,-.04),(x+.025,.06,-.02),(x+.012,.075,.03)],.0035,30,8))
# ------------------------------------------------------------------------------------------------ side consoles
def side_console(sd,sx):
    X=np.unique(np.r_[np.linspace(1.80,2.262,10),np.linspace(2.262,2.30,5),np.linspace(2.30,2.70,10),np.linspace(2.70,2.74,4),np.linspace(2.74,2.98,6)]); g=[]
    for x in X: yw=float(y_side(x,.25))-D+.02; h=ctop(x); r=.018; yi=yin(x); p=[(yi+.03,FLOOR),(yi+.010,-.10),(yi,h-r-.01),(yi,h-r)]+[(yi+r-r*np.cos(t),h-r+r*np.sin(t)) for t in np.linspace(.2,np.pi/2,7)]+[(yi+.10,h),(yw,h+.001)]; g.append([[x,sd*a,b] for a,b in p])
    m=grid(np.array(g)); m=m if m.N[:,2].mean()>0 else m.flip(); tadd('trim_grey',m,11.)
    for i,s in((-1,1),(0,-1)): L=np.array(g[i]+[[X[i],g[i][-1][1],FLOOR]]); c=cap_loop(L); c=c if c.N[:,0].mean()*s>0 else c.flip(); tadd('trim_grey',c,11.)
    # foot step / briefcase stowage with ribbed lid
    a,b,y0,y1=2.285,2.965,.80,.985; zt=FLOOR+.115; tadd('trim_grey',bbox(((a+b)/2,sd*(y0+y1)/2,(FLOOR+zt)/2),(b-a,y1-y0,zt-FLOOR),bev=.006),11.); tadd('floor_metal',bbox(((a+b)/2,sd*(y0+.085),zt+.002),(b-a-.05,.135,.005),bev=.002),8.); [add('rubber_black',bbox(((a+b)/2,sd*(y0+.03+i*.0155),zt+.0052),(b-a-.09,.006,.003),bev=.001)) for i in range(8)]
    # top panel: stick, steering hand wheel, ash tray, oxygen mask, legends
    v=unit(np.array([1.,0,-.035])); w,H=420.,600.; xo=1.865; o=np.array([xo,(.812 if sd>0 else -.812-w/1000),ctop(xo)+.0042]); p=P3('side_'+sx,o,np.array([0,1.,0]),v,w,H,4.5,rough=.55,ts=1.25); X_=(lambda t:t) if sd>0 else (lambda t:w-t)
    def mod(poly,scr): q=rounded_poly(np.array(poly,float),4,n=5,ne=1); p.put(prism(np.c_[[X_(t)-w/2 for t in q[:,0]],H/2-q[:,1]][::(1 if sd>0 else -1)],-4,0,bev=.8),w/2,H/2); [p.screw(X_(t[0]),t[1]) for t in scr]
    mod([(4,4),(270,4),(330,90),(392,250),(392,384),(4,384)],[(12,12),(262,12),(12,376),(384,376),(12,240)]); mod([(176,392),(410,392),(414,596),(176,596)],[(184,400),(402,400),(184,588),(404,588)]); p.rect(0,0,w,H,ck.PAN); [p.rect(X_(t[0])-3,t[1]-3,6,6,0x2A3036,3) for t in((12,12),(262,12),(12,376),(384,376),(12,240),(184,400),(402,400),(184,588),(404,588))]
    p.rect(min(X_(1),X_(145)),88,144,144,0x3A434B,6)
    # steering hand wheel
    tx,ty=X_(262),205.; p.c.drawCircle(tx,ty,45,p.paint(0x2A3036)); p.arc(tx,ty,52,-75,75,LEG,.7); [p.poly([(tx+k*36,ty-44),(tx+k*43,ty-35),(tx+k*32,ty-36)]) for k in(-1,1)]; p.line([(tx,ty-48),(tx,ty-55)],LEG,1.); p.text(tx,ty-62,'STEERING',3.2); nd='Tiller_'+sx
    p.put(turned([(0,0),(40,0),(40,4),(34,9),(20,12),(20,24),(0,24)],56),tx,ty,'black_plastic'); ring=[]
    for t in np.linspace(-150,150,60): q=np.radians(t); r=33.; cc=np.array([r*np.sin(q),r*np.cos(q),40-4*np.cos(q)]); d=np.array([np.sin(q),np.cos(q),0]); k=7.5*(1 if abs(t)<140 else np.sqrt(max(.05,1-((abs(t)-140)/11)**2))); ring.append(np.array([cc+d*k*np.cos(f)+np.array([0,0,1])*k*1.05*np.sin(f) for f in np.linspace(0,2*np.pi,18,endpoint=False)]))
    p.put(join([sweep(np.array(ring),None),turned([(0,20),(17,20),(17,30),(13,36),(0,38)],40),slab(12,40,28,38,4,2,cy=16)]),tx,ty,'lever_black',nd); p.put(turned([(0,37.5),(8,37.5),(8,40),(7,41),(0,41)],30),tx,ty,'red_plastic',f'Pb_PedalDisc_{sx}',parent=nd); ctl(f'Pb_PedalDisc_{sx}','controls/nws-pedal-disc','toggle','Rudder pedal steering disconnect'); anim(nd,'rotate',-p.n,p.P(tx,ty),'controls/tiller',factor=75.); ctl(nd,'controls/tiller','drag','Nose-wheel steering hand wheel',range=[-1,1])
    # pen tray in front of the stick, ash tray and cup holder behind it
    p.put(prism(rr(150,34,6),0,4,bev=1.2,holes=[rr(138,22,4)]),X_(92),42,'panel_plain'); p.put(slab(138,22,.1,.5,3,0),X_(92),42,'black_plastic')
    p.put(slab(78,56,0,6,5,1.6),X_(56),308,'panel_plain'); p.put(slab(30,8,5.6,9,3,1),X_(56),330,'metal_dark'); p.text(X_(56),350,'ASH TRAY',2.4); p.put(turned([(33,-6),(43,-6),(43,1.5),(41,3),(35,3),(33.5,1.5),(33,-6)],52),X_(168),316,'black_plastic'); p.put(turned([(0,.2),(33,.2),(33,.4),(0,.4)],40),X_(168),316,'black_plastic')
    p.put(prism(rr(104,72,4),0,3,bev=1.,holes=[rr(94,62,3)]),X_(310),322,'panel_plain'); p.put(slab(94,62,.1,.6,2,0),X_(310),322,'black_plastic'); p.put(slab(60,40,.5,9,3,1.),X_(302),322,'black_plastic'); p.text(X_(310),368,'HAND MIC',2.4); p.put(turned([(0,8),(12,8),(12,10),(0,10.4)],24),X_(302),322,'metal_dark')
    bx=X_(262); p.put(prism(rr(146,128,6),0,8,bev=1.8,holes=[rr(118,84,4)]),bx,466,'panel_plain'); p.put(slab(118,84,.1,.6,3,0),bx,466,'black_plastic'); [p.put(slab(57,82,3.,6.6,3,.8),bx+s*29.5,466,'panel_plain') for s in(-1,1)]; [p.put(slab(20,9,6.4,11,3,1),bx+s*16,466,'red_plastic') for s in(-1,1)]
    p.text(bx,539,'OXYGEN MASK',3.6); p.text(bx,547,'PRESS TO TEST AND RESET',2.1); p.toggle(X_(362),444,f'controls/oxy-n100-{sx}',f'Sw_OxyN_{sx}',None,('100%','N'),(1,0),tip='Oxygen mask N / 100%',ts=2.4,sz=.9); p.put(turned([(0,0),(9,0),(9,4),(8,5),(0,5)],30),X_(362),490,'red_plastic'); p.text(X_(362),503,'EMERGENCY',2.); p.put(slab(196,24,0,3,3,1),X_(292),574,'panel_plain'); p.text(X_(292),574,'',2.)
    # lids behind the oxygen mask: check list stowage and waste bin
    for x0,x1,ya,yb,t in((2.49,2.70,1.01,1.30,0),(2.755,2.955,.945,1.17,1),(2.755,2.955,1.19,1.42,0)):
        yb=min(yb,float(y_side(x1,.25))-D-.05,float(y_side(x0,.25))-D-.05); q=rounded_poly([(x0,sd*ya),(x1,sd*ya),(x1,sd*yb),(x0,sd*yb)],.012,n=6); m=prism(q,0,.0055,bev=.0018); m.P[:,2]+=np.array([ctop(a) for a in m.P[:,0]]); tadd('trim_side',m,11.); xm,ym=(x0+x1)/2,ya+.028; add('black_plastic',bbox((xm,sd*ym,ctop(xm)+.0062),(.080,.018,.005),bev=.0015)); add('metal_dark',bbox((xm,sd*ym,ctop(xm)+.0086),(.052,.007,.002),bev=.0005))
        if t: add('black_plastic',bbox((xm,sd*(ya+yb)/2+sd*.02,ctop(xm)+.0056),(.13,.09,.002),bev=.001))
    # flash light on the inner face
    y=.80; add('black_plastic',bbox((2.12,sd*(y-.003),.13),(.05,.012,.13),bev=.003)); add('lever_black',cyl((2.12,sd*(y-.024),.05),(2.12,sd*(y-.024),.19),.0155)); add('lever_black',cyl((2.12,sd*(y-.024),.19),(2.12,sd*(y-.024),.225),.017,.021)); [add('metal_dark',bbox((2.12,sd*(y-.022),z),(.044,.036,.010),bev=.002)) for z in(.08,.16)]
def floor():
    X=np.linspace(1.22,REAR+.02,34); g=[]
    for x in X: w=float(y_side(x,FLOOR))-.06; g.append([[x,w*t,FLOOR] for t in np.linspace(-1,1,15)])
    m=grid(np.array(g)); m=m if m.N[:,2].mean()>0 else m.flip(); tadd('carpet',m,6.67)
    # access hatch to the avionics bay behind the captain's seat
    x0,x1,y0,y1=2.80,3.27,-.76,-.31; tadd('carpet',prism(rounded_poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],.015,n=5),0,.006,o=(0,0,FLOOR),bev=.002),6.67); add('floor_metal',prism(rounded_poly([(x0-.014,y0-.014),(x1+.014,y0-.014),(x1+.014,y1+.014),(x0-.014,y1+.014)],.02,n=5),0,.0055,o=(0,0,FLOOR),bev=.001,holes=[rounded_poly([(x0-.002,y0-.002),(x1+.002,y0-.002),(x1+.002,y1+.002),(x0-.002,y1+.002)],.015,n=5)])); add('metal_dark',bbox((x1-.05,(y0+y1)/2,FLOOR+.0075),(.035,.11,.004),bev=.001)); add('black_plastic',bbox((x1-.05,(y0+y1)/2,FLOOR+.0085),(.020,.085,.004),bev=.001))
    for sd in(-1,1): tadd('floor_metal',prism(rrect(2.40,sd*SEAT_Y,.62,.40,.05),0,.005,o=(0,0,FLOOR),bev=.002),8.)
# ------------------------------------------------------------------------------------------------ rear of the flight deck
DY=(-.735,-.215); DZ=1.62                                                      # door: from / to (y), height
def plate_x(x,y0,y1,z0,z1,mat,t=.006,r=.012,face=-1,scale=11.,holes=(),bev=.002): m=prism(rounded_poly([(y0,z0),(y1,z0),(y1,z1),(y0,z1)],r,n=5),0,t,o=(x,0,0),ex=(0,1,0),ey=(0,0,1),ez=(face,0,0),bev=bev,holes=holes); tadd(mat,m,scale) if scale else add(mat,m)
def rear():
    x=REAR; pg=[(float(y_side(x,z))-D+.035 if z<z_top(x)-D-.01 else .001,z) for z in np.linspace(FLOOR,float(z_top(x))-D-.001,50)]; a=np.array(pg); poly=np.r_[a,(a*[-1,1])[::-1]]; hole=rounded_poly([(DY[0],FLOOR+.012),(DY[1],FLOOR+.012),(DY[1],DZ),(DY[0],DZ)],[.004,.004,.04,.04],n=8)
    tadd('trim_light',prism(poly,-.03,0.,o=(x,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0),holes=[hole]),11.)
    ym=(DY[0]+DY[1])/2; tadd('trim_side',prism(rounded_poly([(DY[0]+.004,FLOOR+.015),(DY[1]-.004,FLOOR+.015),(DY[1]-.004,DZ-.004),(DY[0]+.004,DZ-.004)],[.004,.004,.036,.036],n=8),-.034,-.004,o=(x,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0),bev=.004),11.); add('black_plastic',bbox((x+.040,ym,.7),(.004,.60,1.9),bev=0))
    tadd('trim_grey',prism(rounded_poly([(DY[0]-.035,FLOOR),(DY[1]+.035,FLOOR),(DY[1]+.035,DZ+.035),(DY[0]-.035,DZ+.035)],[.004,.004,.06,.06],n=8),-.012,.012,o=(x,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0),bev=.005,holes=[hole]),11.)
    for cz,h in((1.10,.70),(.22,.62)): tadd('trim_grey',prism(rrect(ym,cz,.36,h,.035),0,.004,o=(x+.003,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0),bev=.0015,holes=[rrect(ym,cz,.34,h-.02,.028)]),11.)
    # electric lock, handle at the free edge (inboard), spyhole, hinges at the coat room side
    yl=DY[1]-.055; add('metal',bbox((x-.004,yl,.72),(.014,.052,.22),bev=.004)); add('metal',cyl((x-.008,yl,.76),(x-.058,yl,.76),.010)); add('metal',beam((x-.055,yl+.006,.76),(x-.055,yl-.115,.76),.017,.017)); add('red_plastic',cyl((x-.010,yl,.665),(x-.018,yl,.665),.011)); add('black_gloss',cyl((x+.004,ym,1.36),(x-.008,ym,1.36),.012)); add('metal',turned([(.012,0),(.018,0),(.018,.004),(.012,.005),(.012,0)],28).xf(np.array([[0,0,-1.],[0,1,0],[1,0,0]]),(x-.002,ym,1.36))); [add('metal_dark',cyl((x-.012,DY[0]-.004,z),(x-.012,DY[0]-.004,z+.09),.009)) for z in(-.02,.68,1.36)]
    # coat room on the left: front face with the stowages, inboard side open
    x0=3.36; y1=DY[0]-.045; yo=lambda z,xx=x0: float(y_side(xx,z))-D+.03; zz=np.linspace(FLOOR,float(z_top(x0))-D-.02,44); prof=[(max(yo(z),-y1+.002) if z<float(z_top(x0))-D-.03 else -y1+.002,z) for z in zz]; lim=[i for i,(yy,z) in enumerate(prof) if yy>-y1+.003]; prof=[prof[i] for i in lim]; zt=prof[-1][1]
    niche=rounded_poly([(-1.47,.60),(-.86,.60),(-.86,.965),(-1.40,.965)],.03,n=6); out=np.r_[[(y1,FLOOR),(y1,zt)],np.array([(-yy,z) for yy,z in prof])[::-1]]; out=out if Polygon(out).exterior.is_ccw else out[::-1]; tadd('trim_light',prism(out,-.022,0,o=(x0,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0),holes=[niche],bev=.0),11.)
    q=niche; bk=.17; tadd('trim_grey',(lambda m: m if ((m.P-[x0,q[:,0].mean(),q[:,1].mean()])*[0,1,1]*m.N).sum()<0 else m.flip())(grid(np.stack([np.c_[np.full(len(q),x0-.001),q],np.c_[np.full(len(q),x0+bk),q]],1),cu=True)),11.); tadd('trim_grey',prism(rounded_poly([(-1.49,.58),(-.84,.58),(-.84,.985),(-1.42,.985)],.03),0,.004,o=(x0+bk+.004,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0)),11.)
    for (a0,a1,b0,b1) in((-1.10,-.85,1.02,1.27),(-1.26,-1.13,1.02,1.15),(-1.12,-.85,1.31,1.50)): plate_x(x0,a0,a1,b0,b1,'trim_side'); add('black_plastic',bbox((x0-.0072,a1-.04,(b0+b1)/2),(.004,.020,.052),bev=.001)); add('metal_dark',bbox((x0-.009,a1-.04,(b0+b1)/2),(.003,.009,.032),bev=.001))
    plate_x(x0,-.86,-.80,1.56,1.62,'black_plastic',scale=None); add('knob_cream',cyl((x0-.006,-.83,1.59),(x0-.016,-.83,1.59),.013)); plate_x(x0,-1.02,-.82,.525,.575,'black_plastic',scale=None); [add('metal',cyl((x0-.005,yy,.55),(x0-.012,yy,.55),.011)) for yy in(-.98,-.93)]; add('red_plastic',cyl((x0-.005,-.87,.55),(x0-.014,-.87,.55),.009))
    # side wall of the coat room towards the door: post, sill, header; dark interior with rail and two coat hangers
    zc=lambda xx: float(z_top(xx))-D-.05; tr=lambda c,s,mt='trim_light': tadd(mt,bbox(c,s,bev=.004),11.); zh=1.55
    tr((x0+.045,y1-.011,(FLOOR+1.86)/2),(.09,.026,1.86-FLOOR)); tr((x-.022,y1-.011,(FLOOR+1.86)/2),(.045,.026,1.86-FLOOR)); tr(((x0+x)/2,y1-.011,FLOOR+.17),(x-x0,.024,.34),'trim_side'); tr(((x0+x)/2,y1-.011,(zh+1.88)/2),(x-x0,.024,1.88-zh)); xm=(x0+x)/2; tadd('soft_black',bbox((xm+.01,y1-.46,.75),(x-x0-.05,.006,1.8),bev=.001),8.); tadd('soft_black',bbox((xm+.01,y1-.23,FLOOR+.335),(x-x0-.05,.46,.006),bev=.001),8.); tadd('soft_black',bbox((x-.008,y1-.23,.80),(.006,.46,1.6),bev=.001),8.)
    add('metal',cyl((x0+.03,y1-.20,1.48),(x-.01,y1-.20,1.48),.011))
    for hx in(x0+.20,x0+.33): add('metal',hose([(hx,y1-.20,1.495),(hx,y1-.178,1.505),(hx,y1-.172,1.475),(hx,y1-.20,1.445)],.0022,20,6)); add('lever_black',hose([(hx,y1-.40,1.355),(hx,y1-.31,1.405),(hx,y1-.20,1.443),(hx,y1-.10,1.405),(hx,y1-.03,1.358)],.007,26,10)); add('lever_black',cyl((hx,y1-.40,1.357),(hx,y1-.03,1.357),.004))
    # extinguisher and smoke hood in the niche
    xe,ye=x0+.085,-.95; zb=.606; add('red_plastic',lathe((xe,ye,zb),(xe,ye,zb+.30),[(0,0),(0,.045),(.01,.052),(.225,.052),(.262,.030),(.275,.016),(.292,.016),(.292,0)],36)); add('metal_dark',join([bbox((xe,ye,zb+.312),(.05,.022,.040),bev=.005),bbox((xe-.035,ye,zb+.336),(.085,.016,.010),bev=.004),bbox((xe,ye,zb+.14),(.112,.112,.018),bev=.003)])); add('white_paint',cyl((xe,ye,zb+.165),(xe,ye,zb+.215),.0526,cap=False)); add('rubber_black',hose([(xe-.01,ye-.02,zb+.31),(xe-.02,ye-.07,zb+.27),(xe-.02,ye-.07,zb+.16),(xe-.015,ye-.066,zb+.09)],.008,26,10))
    tadd('trim_side',bbox((x0+.09,-1.22,.735),(.13,.26,.25),bev=.012),11.); add('metal_dark',bbox((x0+.09,-1.22,.775),(.134,.264,.006),bev=.001)); add('red_plastic',bbox((x0+.022,-1.22,.72),(.006,.10,.035),bev=.002))
    # documentation and printer stowage in front of the coat room
    ya=-.86; z1=.30; yb=-(float(y_side(3.17,.2))-D-.0); tadd('trim_grey',bbox((3.17,(ya+yb)/2,(FLOOR+z1)/2),(.372,ya-yb,z1-FLOOR),bev=.008),11.); [add('black_plastic',bbox((3.17,ya+.0005,z),(.34,.002,.003),bev=0)) for z in(-.06,.10)]; add('black_plastic',bbox((3.17,ya+.002,.24),(.10,.006,.022),bev=.002)); tadd('trim_side',prism(rounded_poly([(3.0,ya-.02),(3.34,ya-.02),(3.34,ya-.30),(3.0,ya-.30)][::-1],.015),0,.006,o=(0,0,z1),bev=.002),11.); tadd('trim_side',prism(rounded_poly([(3.0,ya-.32),(3.34,ya-.32),(3.34,ya-.62),(3.0,ya-.62)][::-1],.015),0,.006,o=(0,0,z1),bev=.002),11.)
    # right side: console of the fourth occupant, console of the third occupant with oxygen mask and jack panel, life vest box
    xq=3.09; tadd('trim_grey',bbox((xq,1.20,(FLOOR+.40)/2),(.21,.46,.40-FLOOR),bev=.012),11.); add('black_plastic',bbox((xq,1.17,.402),(.15,.24,.006),bev=.002)); [add('trim_side',bbox((xq,1.17+s*.06,.405),(.13,.11,.008),bev=.002)) for s in(-1,1)]; [add('red_plastic',bbox((xq,1.17+s*.028,.412),(.022,.018,.010),bev=.003)) for s in(-1,1)]
    xc,yc,zq=3.755,.63,.44; tadd('trim_grey',bbox((xc,yc,(FLOOR+zq)/2),(.245,.30,zq-FLOOR),bev=.008),11.); tadd('trim_side',bbox((xc-.004,yc,zq+.012),(.262,.32,.024),bev=.006),11.); plate_x(xc-.1225,yc-.115,yc+.115,.18,.38,'black_plastic',t=.003,scale=None); [plate_x(xc-.1255,yc+s*.056-.052,yc+s*.056+.052,.19,.37,'trim_side',t=.005) for s in(-1,1)]; [add('red_plastic',bbox((xc-.134,yc+s*.022,.28),(.010,.020,.024),bev=.003)) for s in(-1,1)]; plate_x(xc-.1225,yc-.115,yc+.115,-.14,.14,'black_plastic',t=.003,scale=None); plate_x(xc-.1255,yc-.09,yc-.03,.03,.09,'trim_side',t=.003); [add('metal',cyl((xc-.128,yc-.06+s*.014,.06),(xc-.131,yc-.06+s*.014,.06),.006)) for s in(-1,1)]; add('black_plastic',bbox((xc-.02,yc,zq+.0255),(.14,.20,.004),bev=.001)); tadd('trim_side',bbox((xc+.02,yc-.27,FLOOR+.09),(.19,.18,.18),bev=.008),11.)
    for y in(.15,1.17): add('black_plastic',bbox((x-.0002,y,(FLOOR+1.80)/2 if y<1 else (FLOOR+1.52)/2),(.0016,.0028,(1.80 if y<1 else 1.52)-FLOOR),bev=0))       # panel joints of the rear wall
    # crash axe and rain repellent bottle cover on the right part of the rear wall
    add('red_plastic',cyl((x-.028,.98,.30),(x-.028,.98,.66),.012)); add('metal_dark',prism([(-.09,-.02),(-.03,-.022),(.05,-.012),(.075,-.045),(.085,.03),(.05,.018),(-.03,.020),(-.09,.022)],-.006,.006,o=(x-.028,.98,.66),ex=(0,1,0),ey=(0,0,1),bev=.002)); [add('metal_dark',bbox((x-.012,.98,z),(.026,.05,.018),bev=.003)) for z in(.36,.58)]; plate_x(x,.18,.32,1.50,1.72,'trim_side'); plate_x(x,-.10,.10,1.30,1.62,'trim_side'); add('black_plastic',bbox((x-.008,.07,1.46),(.004,.022,.05),bev=.001))
def compass():
    global_=np.array([-.655,0.,.098])
    with moved(global_): S350.compass()
    P,N=ins(1.935,y=0.); add('black_plastic',bbox((1.941,0,1.263),(.030,.034,.050),bev=.004)); P,N=ins(1.884,y=0.); add('black_plastic',prism(rrect(0,0,.070,.060,.010),-.004,.006,bev=.002).xf(frame_at(P,N),P))
def under_glareshield():
    """removes the lower parts of the window frames that lie inside the glareshield (closed off by its underside)"""
    from scipy.spatial import cKDTree
    T=np.concatenate([g.P for g,_ in sc.nodes['Cockpit']['glareshield']]); K=cKDTree(T[:,:2])
    for mt in('trim_frame',):
        L=sc.nodes['Cockpit'][mt]
        for i,(g,fx) in enumerate(L):
            c=g.P[g.F].mean(1); d,k=K.query(c[:,:2]); hide=(c[:,2]<T[k,2]-.006)&(c[:,0]<2.075)
            if hide.any(): L[i]=(Mesh(g.P,g.N,g.F[~hide],g.UV),fx)
def build():
    lining(); windows(); posts(.80); ceiling(); window_details(); glareshield(); under_glareshield(); front(); pedestal_body(); floor(); rear(); compass()
    for sd,sx in((-1,'l'),(1,'r')): side_console(sd,sx)
