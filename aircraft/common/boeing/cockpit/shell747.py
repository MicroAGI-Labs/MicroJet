"""Cabin of the 747-400 flight deck, in the frame of lay747.py: the parts of shell777.py laid round the nose of the 747 (three windows on each side, none opens), with its own lining, glareshield, window fittings and the escape hatch in the roof."""
from lay747 import *
import shell777 as S7,ped747; use(S7)
from shell777 import *
import shell as S350,shell737 as H7
use(sys.modules[__name__])
from main777 import GS
S7.CHK=45.; S7.X0=X0=.98; S7.XW=XW=REAR+.03; S7.OVR=OVR=float(AFT_O[0]); S7.YL=YL=.822; S7.ped777=ped747
def lining():
    us=Ux(np.linspace(X0,XW,140)); lim=lambda x: phi_at_z(np.asarray(x,float),FLOOR-.05); vs=np.linspace(-122,122,176); holes=[Polygon(offset_uvphi(pane(i)*[1,sd],.046)) for sd in(1,-1) for i in(1,2,3)]
    xs=np.linspace(X0,XW,76); lo=lim(xs); body=Polygon(np.r_[np.c_[Ux(xs),lo],np.c_[Ux(xs),-lo][::-1]])
    a=[lin_uv(x,y) for x,y in((2.02,0.),(2.02,.12),(2.025,.26),(2.055,.36),(2.12,.46),(2.21,.56),(2.30,.65),(2.38,.72),(2.46,.78))]+[(float(Ux(x)),float(phi_at_z(x,z))) for x,z in((2.56,1.195),(2.88,1.195),(3.05,1.11),(3.135,.97),(3.17,.82))]; a[0]=(a[0][0],0.)
    low=[(float(Ux(x)),float(phi_at_z(x,z))) for x,z in((3.16,.62),(3.11,.42),(3.03,.25),(2.90,.17),(2.0,.17),(1.58,.17))]; pf=float(phi_at_z(1.48,.17)); hc=np.array(a+low[:5])*[1.,.01]; bq=curve(np.r_[hc[::-1]*[1,-1],hc[1:]],560)*[1.,100.]; R=np.array([(float(Ux(X0-.02)),0),(float(np.interp(0.,bq[250:311,1],bq[250:311,0])),0.)]+[tuple(v) for v in bq[bq[:,1]>1e-3]]+[low[5],(float(Ux(X0-.02)),pf)]); belt=Polygon(R).union(Polygon(R*[1,-1])).buffer(0); g=.0025; wall=body.difference(belt.buffer(g)); zs=.98
    top=Polygon([(us[0],-1)]+[(float(Ux(x)),float(phi_at_z(x,min(zs,float(z_top(x))-.05)))) for x in np.linspace(1.5,XW+.07,26)]+[(float(Ux(x)),-float(phi_at_z(x,min(zs,float(z_top(x))-.05)))) for x in np.linspace(XW+.07,1.5,26)]).buffer(0)
    ys=np.linspace(-.28,.28,9); ov=[(ofx(y)+.03,y) for y in ys]+[(x,.28) for x in np.linspace(ofx(.28)+.08,OVR-.08,7)]+[(OVR-.03,y) for y in ys[::-1]]+[(x,-.28) for x in np.linspace(OVR-.08,ofx(.28)+.08,7)]; holes=holes+[Polygon([lin_uv(x,y) for x,y in ov]).buffer(0)]
    lo_,up_=[(float(Ux(x)),float(phi_at_z(x,.155))) for x in np.linspace(X0-.01,S7.FEX,20)]+[(float(Ux(x)),float(phi_at_z(x,z))) for x,z in((S7.FEX,.24),(S7.FEX,.32),(S7.FEX,S7.skz(S7.FEZ)-.05),(S7.FEX,S7.skz(S7.FEZ)),(S7.FEX,.575))],[(float(Ux(x)),float(phi_at_z(x,min(float(np.interp(x,[1.1,1.34,1.42,1.88],[.525,.555,.57,.65])),float(z_top(x))-.09)))) for x in np.linspace(1.805,1.44,10)]; q=np.array(lo_+up_+[(float(Ux(1.24)),13.),(float(Ux(X0-.01)),13.)]); holes=holes+[Polygon(q*[1,k]).buffer(0) for k in(1,-1)]                                     # nothing between the instrument panel and the windshield
    for mat,reg in(('trim_light',wall.intersection(top)),('trim_side',wall.difference(top.buffer(g)))): tadd(mat,sheet(0.,us,vs,reg,holes),11.)
    add('black_plastic',sheet(-.006,us[::2],vs[::2],wall.buffer(.004),holes)); H7.frames(belt.intersection(body),belt,holes[6:]+[Polygon([(us[0]-1,-130),(float(Ux(X0+.03)),-130),(float(Ux(X0+.03)),130),(us[0]-1,130)])],LIN=LIN(0.))
    ub,vb=Ux(np.linspace(1.38,1.95,60)),np.linspace(-112,112,190); fr=[(float(Ux(x)),float(phi_at_z(x,z))) for x,z in((1.93,.16),(1.93,.60),(1.81,.625),(1.68,min(.60,float(z_top(1.68))-.07)),(1.54,float(z_top(1.54))-.05))]; fr=Polygon(fr+[(float(Ux(1.40)),float(phi_at_z(1.40,float(z_top(1.40))-.05))),(float(Ux(1.40)),float(phi_at_z(1.40,.16)))]).buffer(0)
    lw=Polygon([(float(Ux(x)),float(phi_at_z(x,z))) for x,z in((1.93,.16),(1.93,.43),(1.78,.43),(1.58,.43),(1.58,.16))]).buffer(0); win=[Polygon(offset_uvphi(pane(i),.030)) for i in(1,2)]; LB=lambda d: (lambda U,V: F(U,V)-fd_normal(F,U,V)*d)
    for k in(1,-1):
        fl=lambda g: Polygon(np.array(g.exterior.coords)*[1,k]) if k<0 else g
        tadd('soft_black',trim(LB(.0656),ub,vb,fl(fr.difference(lw)),[fl(w) for w in win],eps=1e-3).flip(),9.); tadd('trim_grey',trim(LB(.0656),ub,vb,fl(fr.intersection(lw)),[fl(w) for w in win],eps=1e-3).flip(),11.)
    def strip(U,ph,w=.008,h=.0028,mat='trim_grey'):
        P=LIN()(U,ph); N=fd_normal(LIN(),U,ph); m=sweep(np.array([[p-n*k+unit(np.cross(n,t))*q for q,k in((-w,-.001),(-w+.0015,h),(w-.0015,h),(w,-.001))] for p,n,t in zip(P,N,np.gradient(P,axis=0))]),None,closed=False); tadd(mat,face(m,(2.7,0,.4)),11.)
    strip(bq[:,0],bq[:,1])
    for x in(3.42,):                                                         # joint of the ceiling panels
        p1,p0=float(phi_at_z(x,1.2)),float(phi_at_y(x,.292)); [strip(np.full(50,float(Ux(x))),k*np.linspace(p0,p1,50),.010,.004) for k in(1,-1)]     # interrupted by the escape hatch
def window_details():
    for sd in(-1,1):
        p,N=ins(2.495,z=.80,sd=sd,d=.018); n=-N; q,M=ins(2.470,z=.66,sd=sd,d=.020); add('black_plastic',prism(rrect(0,0,.030,.070,.010),-.02,.006,bev=.002).xf(frame_at(p,N),p)); add('metal',cyl(p,p+n*.022,.008)); add('lever_black',hose([p+n*.018,p*.7+q*.3+n*.024,q+n*.022],.008,16,12)); add('black_plastic',prism(rrect(0,0,.030,.050,.010),-.02,.006,bev=.002).xf(frame_at(q,M),q)); add('metal',cyl(q,q+n*.022,.008))
        for xa,xb,za,zb in((1.98,2.14,.405,.365),(2.56,2.94,.300,.375)):
            for off in(-.006,.002): add('black_plastic',tube(np.array([ins(x,z=za+(zb-za)*(x-xa)/(xb-xa)+off,sd=sd,d=.001)[0] for x in np.linspace(xa,xb,20)]),.0018,6))
        p,n=ins(3.27,z=1.02,sd=sd); R=np.stack([[1,0,0],np.cross(-n,[1,0,0]),-n],1); R[:,1]=unit(R[:,1]); R[:,1:2]*=np.sign(R[2,1]); c=p-n*.045; add('black_plastic',cyl(p,p-n*.05,.008)); add('black_plastic',cyl(p-n*.045,p-n*.052,.014)); a=np.radians(np.linspace(-105,105,30)); arc=np.array([[.078*np.sin(t),.086*np.cos(t)-.084,0] for t in a])@R.T+c; add('black_plastic',tube(arc,.0055,10)); add('leather_dark',tube(arc[8:22],.0095,10))     # headset
        for s in(-1,1): q0=(np.array([[s*.075,-.107,0],[s*.079,-.122,0]])@R.T)+c; add('black_plastic',tube(q0,.004,8)); ax=R@[s,0,0]; k=R@np.array([s*.079,-.122,0])+c; add('black_plastic',ellipsoid((0,0,0),(.016,.036,.028),20,12).xf(R,k+ax*.006)); add('leather_dark',ellipsoid((0,0,0),(.013,.038,.031),20,12).xf(R,k-ax*.010))
        add('metal_dark',hose([R@[-.079,-.145,.0]+c,R@[-.072,-.18,-.0]+c,R@[-.03,-.20,.01]+c],.0022,16,6)); add('black_plastic',ellipsoid(R@[-.022,-.201,.012]+c,(.010,.008,.008),12,8)); add('rubber_black',hose([R@[.081,-.155,0]+c,R@[.086,-.25,-.01]+c,R@[.05,-.34,-.02]+c,R@[.086,-.44,-.02]+c],.0028,40,6))
def lip_line():
    ei,eo,f,v=GS['r']; o=lambda e,k=.007: tuple(np.r_[(e-f*k)[:2],HL]); w=np.array([2.062,lin_y(2.062,.500)+.055,.505])
    return np.array([(MCP_TOP[0]-.007,0.,HL),(MCP_TOP[0]-.007,.22,HL),(MCP_TOP[0]-.007,.41,HL),(MCP_TOP[0]-.004,.4395,HL)]+[o(ei+(eo-ei)*t) for t in(.06,.35,.7,.96)]+[(1.888,.728,HL-.008),(1.945,.784,HL-.022),(1.995,.826,HL-.050),(2.036,.868,HL-.084),(2.056,.918,HL-.114),tuple(w)])
def glareshield():
    n=180; P,N,W=ring3(pane(1)); j=sorted([i for i in range(len(P)) if P[i,2]<.665 and W[i,2]<-.15 and P[i,1]>.085],key=lambda i:P[i,1]); B1=(P-N*.085+W*.040)[j]; B1=B1[B1[:,2]<.510]; P2,N2,W2=ring3(pane(2)); j2=sorted([i for i in range(len(P2)) if W2[i,2]<-.5 and P2[i,0]>1.86],key=lambda i:P2[i,0]); B2=(P2-N2*.085+W2*.040)[j2]
    LIP=lip_line(); w_=LIP[-1]; B=np.vstack([[B1[0][0]-.012,0,B1[0][2]],B1[::3],B2[::2]]); B=B[np.r_[True,np.linalg.norm(np.diff(B,axis=0),axis=1)>.012]]; e=np.argmin(np.abs(B[:,0]-(w_[0]-.012))); B=curve(B[:e+1],n); B[-8:]=B[-8:]+(w_-B[-8:])*np.linspace(0,1,8)[:,None]; A=curve(LIP,n)
    T=[]; sA=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]; end=lambda q: np.ones(len(q))
    for a,b,e_ in zip(A,B,end(sA)):
        d=b-a; Lh=np.hypot(d[0],d[1]); fw=np.r_[d[:2]/Lh,0] if Lh>.012 else fw; r=min(.012,max(.003,Lh*.13)); k=min(1.,Lh/.10); pts=[a+fw*min(.055,Lh*.45)+[0,0,-.0135*k],a+fw*min(.012,Lh*.2)+[0,0,-.0135*k]]+[a+fw*(r-r*np.cos(t))+np.array([0,0,-r+r*np.sin(t)]) for t in np.linspace(-.9,np.pi/2,10)]+[a+fw*r+(b-a-fw*r)*t+np.array([0,0,1])*(np.sin(np.pi*t)*.006*min(1,Lh/.35)**2) for t in np.linspace(0,1,30)[1:]]; c_=a+[0,0,-.008]; T.append([c_+(t_-c_)*e_ for t_ in pts])
    S7.BE=B; G=np.array(T); m=grid(np.concatenate([G[::-1]*[1,-1,1],G[1:]])); tadd('glareshield',m if m.N[:,2].mean()>0 else m.flip(),9.)
    K=curve(LIP,150); t=np.gradient(K[:,:2],axis=0); nr=np.c_[t[:,1],-t[:,0]]; nr/=np.linalg.norm(nr,axis=1,keepdims=True); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K[:,:2],axis=0),axis=1))]; sy=lambda y: np.interp(y,K[:,1],s); k1,k2=sy(.44),sy(.655); hh=np.interp(s,[0,k1-.004,k1+.004,k2,k2+.12,s[-1]],[.108,.108,.090,.088,.060,.056]); of=np.interp(s,[0,k1,k2,k2+.03,s[-1]],[.0125,.0125,.012,.010,.009]); f=[]; global SOF; SOF=S7.SOF=[]
    for p,n_,h,o,e_,kk in zip(K,nr,hh,of,end(s),np.interp(np.linspace(0,1,len(K)),np.linspace(0,1,len(A)),np.clip(np.linalg.norm((B-A)[:,:2],axis=1)*.13/.012,.25,1.))): v=np.r_[n_,0]; c_=p+[0,0,-.008]; SOF.append(c_+(p-v*.012+[0,0,-h-.0085]-c_)*e_); f.append([c_+(t_-c_)*e_ for t_ in(p-v*.010+[0,0,-.011*kk],p-v*.001+[0,0,-.012*kk],p+v*o+[0,0,-h],p+v*(o-.004)+[0,0,-h-.006],p-v*.012+[0,0,-h-.0085])])
    f=np.array(f); m=grid(np.concatenate([f[::-1]*[1,-1,1],f[1:]])); tadd('soft_black',m if m.N[:,0].mean()>0 else m.flip(),9.)
    for sd in(-1,1):
        add('flood_light',sweep([np.array([p+np.r_[-v*.020,0]+[dx,0,-h-.0125+dz] for dx,dz in((-.005,0),(-.004,-.002),(.004,-.002),(.005,0))])*[1,sd,1] for p,v,h in list(zip(K,nr,hh))[:int(np.searchsorted(s,k1-.035))]],None,closed=False))
        # chart clip on the glareshield in front of each pilot
        i=int(np.argmin(np.abs(A[:,1]-SEAT_Y))); a,b=A[i],B[i]; c=a+(b-a)*.17+[0,0,.012]; add('lever_black',bbox(c*[1,sd,1],(.05,.20,.006),rot((0,0,1),-sd*np.degrees(np.arctan2(.101,.2175))),bev=.002)); add('metal_dark',bbox((c+[-.004,0,.007])*[1,sd,1],(.016,.10,.008),rot((0,0,1),-sd*np.degrees(np.arctan2(.101,.2175))),bev=.003))
def compass():
    c=np.array([1.872,0.,1.010])
    with moved(c-np.array([2.60,0,1.105])): S350.compass()
    P,N=ins(1.868,y=0.); add('black_plastic',bbox((1.870,0,(P[2]+c[2]+.028)/2),(.024,.028,max(.02,P[2]-c[2]-.008)),bev=.003)); add('white_paint',bbox((1.8875,0,.958),(.0012,.062,.026),rot((0,1,0),14),bev=0)); add('black_plastic',bbox((1.8865,0,.958),(.0012,.068,.032),rot((0,1,0),14),bev=0))
def under_glareshield(n0):
    """removes the lower parts of the window frames that lie inside the glareshield"""
    from scipy.spatial import cKDTree
    if H7.FAIR is not None:                                                  # the smooth lining of liner.py stays closed; only the sill of the windshield would look out under the glareshield
        Ls=sc.nodes['Cockpit']['trim_frame']; T=np.concatenate([g.P for g,_ in sc.nodes['Cockpit']['glareshield']]); K=cKDTree(T[:,:2])
        for i,(g,fx) in enumerate(Ls):
            if g.P is not None and len(g.F)>4000:
                c=g.P[g.F]; d,k=K.query(c[...,:2].reshape(-1,2)); d,k=d.reshape(-1,3),k.reshape(-1,3); hide=((c[...,2]<T[k,2]+.036)&(c[...,2]<S7.FEZ+.068)&(c[...,2]>S7.FEZ+.004)&(c[...,0]<1.82)&(np.abs(c[...,1])>.14)&(d<.075)).all(1); Ls[i]=(Mesh(g.P,g.N,g.F[~hide],g.UV),fx)
        return
    T=np.concatenate([g.P for g,_ in sc.nodes['Cockpit']['glareshield']]); K=cKDTree(T[:,:2])
    for mt in('trim_frame','rubber_black'):
        Ls=sc.nodes['Cockpit'][mt]
        for i,(g,fx) in enumerate(Ls):
            if mt=='trim_frame' and i<n0: continue
            c=g.P[g.F]; d,k=K.query(c[...,:2].reshape(-1,2)); d,k=d.reshape(-1,3),k.reshape(-1,3); hide=((c[...,2]<T[k,2]-.005)&(c[...,0]<1.965)&(d<.05)).all(1)
            if hide.any(): Ls[i]=(Mesh(g.P,g.N,g.F[~hide],g.UV),fx)
def ceiling():
    for sd in(-1,1):
        mount(prism(rrect(0,0,.17,.085,.02),0,.012,bev=.004,holes=[rrect(0,0,.140,.055,.012)]),3.14,sd*.46,'trim_grey',11.); mount(prism(rrect(0,0,.142,.057,.012),0,.007),3.14,sd*.46,'dome_light'); mount(prism(rrect(0,0,.17,.17,.02),0,.010,bev=.004),2.78,sd*.70,'trim_grey',11.); mount(turned([(0,.0101),(.062,.0101),(.062,.011),(0,.011)],36),2.78,sd*.70,'grille',30.)
        mount(turned([(0,0),(.034,0),(.034,.006),(.029,.011),(.021,.012),(.019,.006),(0,.006)],36),2.46,sd*.66,'black_plastic'); mount(turned([(0,.005),(.011,.005),(.013,.014),(.009,.018),(0,.018)],24),2.46,sd*.66,'metal_dark')
        P,n,R=mount(turned([(0,0),(.026,0),(.026,.008),(.022,.012),(0,.012)],36),2.30,sd*.60,'black_plastic'); d=unit(np.array([2.0,sd*.56,.25])-P-n*.03); add('black_plastic',cyl(P+n*.014,P+n*.016+d*.048,.013,.019)); add('lens_reading',cyl(P+n*.016+d*.0482,P+n*.016+d*.0492,.0165))
        a,Na=ins(2.155,y=sd*.52); b,Nb=ins(2.27,y=sd*.66); pts=[a+Na*.004,a-Na*.020,a*.84+b*.16-Na*.032,b*.84+a*.16-Nb*.032,b-Nb*.020,b+Nb*.004]; add('soft_black',hose(pts,.0075,34,14)); [add('black_plastic',cyl(p+n_*.002,p-n_*.008,.015,.012)) for p,n_ in((a,Na),(b,Nb))]
        P=[ins(1.990+.150*t+.01*t*t,y=sd*(.425+.215*t)) for t in np.linspace(0,1,14)]; G=[]                                     # sun visor stowed along the upper edge of the windshield
        for p,n_ in P: tt=unit(P[-1][0]-P[0][0]); u=np.cross(tt,n_); u=u if u[0]>0 else -u; G.append((p-n_*.022,n_,u))
        for h0,h1,mat,th in((-.004,.085,'visor',.0032),(-.010,.004,'black_plastic',.008)): m=sweep(np.array([np.array([p+u*h0-n_*th/2,p+u*h1-n_*th/2,p+u*h1+n_*th/2,p+u*h0+n_*th/2]) for p,n_,u in G]),None); add(mat,m if m.volume()>0 else m.flip())
        for i in(2,-3): p,n_,u=G[i]; add('metal_dark',cyl(p-u*.003+n_*.018,p-u*.003-n_*.006,.007))
        for x,z,w,h in((2.60,1.33,.30,.10),(3.35,1.10,.20,.16)): P,N=ins(x,z=z,sd=sd,d=.002); R=frame_at(P,N); tadd('trim_side',prism(rrect(0,0,w,h,.012),0,.004,bev=.0015).xf(R,P),11.); add('black_plastic',prism(rrect(0,-h*.32,.060,.014,.005),.003,.0055,bev=.001).xf(R,P))      # lids: escape rope, locker
        for x in(3.42,3.80): mount(prism(rrect(0,0,.30,.034,.012),0,.006,bev=.002),x+.17,sd*.45,'grille',30.)
def bent(W,H,r,w,h,x0,mat,scale=None):
    """rounded rectangular strip (width w, height h) that follows the curved ceiling round the middle point (x0,0)"""
    q=np.asarray(rrect(0,0,W,H,r),float); q=np.vstack([q,q[:1]]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; t=np.unique(np.r_[d,np.linspace(0,d[-1],80)]); q=np.c_[np.interp(t,d,q[:,0]),np.interp(t,d,q[:,1])]; G=[]
    for x,y in q: k=max(abs(x)/W,abs(y)/H)*2; f=1-2*w/min(W,H); (p,n),(i,m)=ins(x0+x,y=y),ins(x0+x*f,y=y*f); G.append([p+n*.002,p-n*h,i-m*h,i+m*.002])
    m=sweep(np.array(G),None); m=m if m.volume()>0 else m.flip(); tadd(mat,m,scale) if scale else add(mat,m)
def hatch():
    """escape hatch in the roof behind the overhead panel, with its handle and the escape reels beside it"""
    x=3.20; bent(.60,.56,.07,.026,.011,x,'trim_grey',11.); bent(.542,.502,.055,.004,.003,x,'soft_black'); P,n,R=mount(prism(rrect(0,0,.20,.070,.012),0,.010,bev=.003),x-.16,0.,'panel_plain')
    add('red_plastic',prism(rrect(.02,0,.13,.024,.008),.010,.024,bev=.004).xf(R,P)); add('metal_dark',turned([(0,.008),(.018,.008),(.018,.020),(.014,.026),(0,.026)],24).xf(R,P+R@np.array([-.055,0,0])))
    for sd in(-1,1): mount(prism(rrect(0,0,.17,.075,.010),0,.030,bev=.006),x+.02,sd*.345,'panel_plain'); [mount(turned([(0,.028),(.024,.028),(.024,.034),(0,.034)],24),x-.035+i*.055,sd*.345,'black_plastic') for i in range(3)]
def lights(L):
    k=[L('dome-'+s,ins(3.14,y=sd*.46,d=.035)[0],[-.1,-sd*.1,-1],150,6.,'cockpit/dome') for sd,s in SDS]+[L('flood-main-'+s,[1.725,y,.535],[-.62,0,-1],140,.12,'cockpit/flood') for y,s in((-.48,'l'),(0.,'c'),(.48,'r'))]
    k+=[L('flood-mcp',[1.965,0.,1.045],[-.55,0,-1],76,.45,'cockpit/console-l'),L('flood-pedestal',[2.44,0.,1.22],[-.10,0,-1],48,1.4,'cockpit/flood-ped')]+[L('map-'+s,ins(2.30,y=sd*.60,d=.065)[0],[-.45,-sd*.05,-1],36,3.0,'cockpit/map-'+s) for sd,s in SDS]+[L('map-obs',ins(2.95,y=.16,d=.065)[0],[-.12,0,-1],40,2.4,'cockpit/map-obs')]
    return k+[L('floor-'+s,[1.70,sd*.52,.10],[.12,0,-1],130,.30,'cockpit/flood') for sd,s in SDS]+[L('closet-'+s,[3.30,sd*.90,1.25],[1.,0,-.75],100,.7,'cockpit/floor-l') for sd,s in SDS]
def build():
    for n in('lining','window_details','lip_line','glareshield','compass','under_glareshield','ceiling'): setattr(S7,n,globals()[n])
    S7.build(); hatch()
