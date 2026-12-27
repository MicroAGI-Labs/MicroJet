"""Cabin of the 727-200 flight deck: nose, glareshield, side ledges and pedestal bodies as in shell737.py (same skin, same windshields), with the two eyebrow windows on each side, a longer cabin, the flight engineer's station on the right,
circuit breaker panels on the left wall and at the rear wall.  Aircraft frame, metres.  Places and shapes behind the pilots are estimates between eye points, windows, skin and the general look of the type."""
from lay727 import *
import main727,shell737 as S7
use(S7,GS=main727.GS,HH=[.088,.088,.080,.079,.072],TAIL=[*S7.TAIL,(2.052,.845,.500)]); S7.PANES=(1,2,3,4,5); S7.HEADSETS=(); S7.OVX=(float(OVH_F[0]),float(AFT_O[0])); OVX=S7.OVX
from shell737 import *
import eng727
from bkit import BP
C1=.0125                                                                     # thickness of the station's cheeks
def lining():
    us=Ux(np.linspace(X0,REAR+.03,150)); lim=lambda x: phi_at_z(np.asarray(x,float),FLOOR-.05); vs=np.linspace(-130,130,176); holes=[Polygon(offset_uvphi(pane(i)*[1,sd],.046)) for sd in(1,-1) for i in S7.PANES]
    xs=np.linspace(X0,REAR+.03,70); lo=lim(xs); body=Polygon(np.r_[np.c_[Ux(xs),lo],np.c_[Ux(xs),-lo][::-1]])
    sp=lambda *q: [(float(Ux(x)),float(phi_at_z(x,z))) for x,z in q]
    a=smooth_line(np.array([lin_uv(x,y) for x,y in((2.800,.335),(2.800,.42),(2.828,.52),(2.88,.62))]+sp((3.02,1.05),(3.16,1.03),(3.29,.97),(3.375,.87),(3.42,.72),(3.427,.56),(3.415,.40),(3.39,.24+.05*1.19))),241,6.)          # joint of the window lining and the ceiling: from the overhead panel round the eyebrow windows
    lowz=lambda x: .24+max(0,x-2.2)*.05; low=sp(*[(x,lowz(x)) for x in np.linspace(3.38,1.70,60)]); pf=float(phi_at_z(1.60,.24)); two=lambda R: Polygon(R).union(Polygon(np.array(R)*[1,-1])).buffer(0); fr=(float(Ux(X0-.02)),0.); fp=(float(Ux(X0-.02)),pf); b0=[(float(Ux(2.76)),0.),lin_uv(2.78,.20),lin_uv(2.795,.30)]
    belt=two([fr]+b0+[tuple(q) for q in a]+low+[fp]); region=two([fr]+[(float(Ux(2.97)),0.)]+[lin_uv(2.97,y) for y in(.12,.24,.36,.48,.60)]+sp((3.08,1.10),(3.27,1.05),(3.41,.93),(3.455,.72))+sp((3.455,.52))+[tuple(q) for q in a if q[1]>float(phi_at_z(3.425,.50))]+low+[fp]).union(belt).intersection(body); belt=belt.union(two([(float(Ux(2.0)),float(phi_at_z(2.0,.45)))]+sp((3.30,.45),(3.30,.20),(2.0,.20)))); g=.0025; wall=body.difference(region); zs=.50
    top=Polygon([(us[0],-1)]+[(float(Ux(x)),float(phi_at_z(x,zs))) for x in np.linspace(1.6,REAR+.1,24)]+[(float(Ux(x)),-float(phi_at_z(x,zs))) for x in np.linspace(REAR+.1,1.6,24)])
    c=[(OVX[0]+.03,-.325),(OVX[1]-.03,-.325),(OVX[1]-.03,.325),(OVX[0]+.03,.325)]; ov=[np.array(p)+(np.array(q)-p)*t for p,q in zip(c,c[1:]+c[:1]) for t in np.linspace(0,1,9)[:-1]]; cut=[Polygon([lin_uv(x,y) for x,y in ov]).buffer(0),Polygon([(float(Ux(1.0)),-130),(float(Ux(1.50)),-130),(float(Ux(1.50)),130),(float(Ux(1.0)),130)])]; holes=holes+cut[:1]
    lo_,up_=[(float(Ux(x)),float(phi_at_z(x,.045))) for x in np.linspace(X0-.01,1.915,16)],[(float(Ux(x)),float(phi_at_z(x,min(.46,float(z_top(x))-.09)))) for x in np.linspace(1.925,1.56,10)]; q=np.array(lo_+up_+[(float(Ux(1.50)),0.),(float(Ux(X0-.01)),0.)]); cut+=[Polygon(q*[1,k]).buffer(0) for k in(1,-1)]; holes=holes+cut[2:]
    for mat,reg in(('trim_light',wall.intersection(top)),('trim_side',wall.difference(top.buffer(g)))): tadd(mat,sheet(D,us,vs,reg,holes),11.)
    add('black_plastic',sheet(D-.006,us[::2],vs[::2],wall.buffer(.004),holes)); add('black_plastic',sheet(.068,us[::2],vs[::2],cut[0].buffer(.03),[])); frames(region,belt,cut,[a,a*[1,-1]])
    # behind the instrument panel: as on the 737
    ub,vb=Ux(np.linspace(1.50,2.06,60)),np.linspace(-112,112,190); fr=[(float(Ux(x)),float(phi_at_z(x,z))) for x,z in((2.05,.030),(2.05,.44),(1.93,.47),(1.80,min(.47,float(z_top(1.80))-.07)),(1.66,float(z_top(1.66))-.05))]; fr=Polygon(fr+[(float(Ux(1.52)),float(phi_at_z(1.52,float(z_top(1.52))-.05))),(float(Ux(1.52)),float(phi_at_z(1.52,.030)))]).buffer(0)
    lo=Polygon([(float(Ux(x)),float(phi_at_z(x,z))) for x,z in((2.05,.030),(2.05,.36),(1.90,.36),(1.60,.36),(1.60,.030))]).buffer(0); win=[Polygon(offset_uvphi(pane(i),.030)) for i in(1,2)]
    for k in(1,-1):
        fl=lambda g: Polygon(np.array(g.exterior.coords)*[1,k]) if k<0 else g
        tadd('soft_black',trim(Lin(.0656),ub,vb,fl(fr.difference(lo)),[fl(w) for w in win],eps=1e-3).flip(),9.); tadd('trim_frame',trim(Lin(.0656),ub,vb,fl(fr.intersection(lo)),[fl(w) for w in win],eps=1e-3).flip(),11.); molding(*S7.FAIR.along(a*[1,k]))
    for sd in(-1,1): xs=np.linspace(1.925,3.39 if sd<0 else FX0-.02,60); U,ph=Ux(xs),sd*np.array([float(phi_at_z(x,lowz(x))) for x in xs]); P,N=lined(U,ph); molding(P,-N)
    x=REAR-.008; pm=float(phi_at_z(x,-.10)); ph=np.linspace(-pm,pm,150); U=np.full(150,Ux(x)); P,N=F(U,ph),fd_normal(F,U,ph); m=sweep([np.array([p+np.array([dx,0,0])-n*dz for dx,dz in((-.016,D-.001),(-.012,D+.011),(.014,D+.011))]) for p,n in zip(P,N)],None,closed=False); tadd('trim_grey',face(m,(2.9,0,.3)),11.)          # strip in the corner of ceiling and rear wall
    for x in(3.17,3.62):                                                     # ribs of the ceiling behind the overhead panel
        pm=float(phi_at_z(x,1.09 if x<3.5 else 1.06)); ph=np.linspace(-pm,pm,70); U=np.full(70,Ux(x)); P,N=F(U,ph),fd_normal(F,U,ph); m=sweep([np.array([p+np.array([dx,0,0])-n*dz for dx,dz in((-.014,D),(-.010,D+.005),(.010,D+.005),(.014,D))]) for p,n in zip(P,N)],None,closed=False); tadd('trim_grey',face(m,(2.9,0,.3)),11.)
H2=.037                                                                      # half the depth of the edge at its outer end
def bull(LIP,n,r=.060,gap=.0008):
    """points along the lip of the glareshield with its rounded end: positions, place on the line 0..1, and a factor that falls from 1 as a quarter of an ellipse to 0 (lip and lower edge close towards each other by it) where the middle of the lip comes
    as near as gap to the finished side lining (1 mm: measured, the lining still cuts the round outline nowhere; with 12 mm as on the 777 the thread was seen in the gap as a thorn).  The last 6 cm have points at equal angles of the ellipse; what follows dives into the lining as a thin thread"""
    from scipy.spatial import cKDTree
    g=[(m.P,m.N) for k in('trim_side','trim_frame') for m,_ in sc.nodes['Cockpit'].get(k,[])]; P=np.concatenate([a for a,_ in g]); N=np.concatenate([b for _,b in g]); k=(P[:,1]>.6)&(P[:,0]>1.8)&(P[:,0]<2.3)&(P[:,2]>.05)&(P[:,2]<.9)&(N[:,1]<0); P,N=P[k],N[k]
    Q=curve(LIP,1200); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; d,k=cKDTree(P).query(Q-[0,0,H2]); h=((Q-[0,0,H2]-P[k])*N[k]).sum(1); i=[q for q in range(len(Q)) if Q[q,1]>.70 and h[q]<gap and d[q]<.06][0]; L=s[i]
    a=np.linspace(0,np.pi/2,19)[1:]; ss=np.r_[np.linspace(0,L-r,n-24),L-r+r*np.sin(a)]; e=np.r_[np.ones(n-24),np.cos(a),np.zeros(6)]; T=np.linspace(0,1,7)[1:]
    return np.r_[np.stack([np.interp(ss,s,Q[:,k]) for k in range(3)],1),Q[i]-N[k[i]]*.015*T[:,None]],np.r_[ss,L+(s[-1]-L)*T]/s[-1],np.clip(e,.02,1)
S7.SZ=.414; S7.UND=.036; S7.RISE=lambda t: 1-(1-t)**2.6                                              # steeper than on the 737: from the seat the joint with the lining stays hidden behind the round end
def glareshield():
    """as on the 737, but its outer ends are rounded off just before the side lining"""
    n=180; P,N,W=ring3(pane(1)); j=sorted([i for i in range(len(P)) if P[i,2]<.60 and W[i,2]<-.15 and P[i,1]>.085],key=lambda i:P[i,1]); B1=(P-N*.085+W*.040)[j]
    LIP=S7.lip_line(); B=np.vstack([[B1[0][0]-.012,0,B1[0][2]],B1[::3],[(2.022,.812,.448),(2.040,.838,.482),(2.050,.862,.496)]]); B=B[np.r_[True,np.linalg.norm(np.diff(B,axis=0),axis=1)>.012]]; B=curve(B,n); A,tA,eA=bull(LIP,n); B=np.stack([np.interp(tA,np.linspace(0,1,n),B[:,k]) for k in range(3)],1)
    w=np.clip((A[:,1]-.69)/.06,0,1); w=w*w*(3-2*w); B[:,2]+=(np.maximum(B[:,2],A[:,2]+.004)-B[:,2])*w; T=[]
    for a,b,e_ in zip(A,B,eA):
        a=a-[0,0,(1-e_)*H2]; d=b-a; Lh=np.hypot(d[0],d[1]); fw=np.r_[d[:2]/Lh,0] if Lh>.012 else fw; r=min(.012,Lh*.13); k=min(1.,Lh/.10); r,k=max(.0006,r*e_),k*e_
        T.append([a+fw*min(.055,Lh*.45)+[0,0,-.0135*k],a+fw*min(.012,Lh*.2)+[0,0,-.0135*k]]+[a+fw*(r-r*np.cos(t))+np.array([0,0,-r+r*np.sin(t)]) for t in np.linspace(-.9,np.pi/2,10)]+[a+fw*r+(b-a-fw*r)*t+np.array([0,0,1])*(np.sin(np.pi*t)*.010*min(1,Lh/.35)**2) for t in np.linspace(0,1,30)[1:]])
    G=np.array(T); m=grid(np.concatenate([G[::-1]*[1,-1,1],G[1:]])); tadd('glareshield',m if m.N[:,2].mean()>0 else m.flip(),9.)
    K,tK,eK=bull(LIP,160); t=np.gradient(K[:,:2],axis=0); nr=np.c_[t[:,1],-t[:,0]]; nr/=np.linalg.norm(nr,axis=1,keepdims=True); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K[:,:2],axis=0),axis=1))]; sy=lambda y: np.interp(y,K[:,1],s); k1,k2=sy(.41),sy(.62); hh=np.interp(s,[0,k1-.004,k1+.004,k2,s[-1]],S7.HH); of=np.interp(s,[0,k1,k2,k2+.03,s[-1]],[.0125,.0125,.012,.010,.008]); f=[]; S7.SOF=[]
    for p,n_,h,o,e_ in zip(K,nr,hh,of,eK): v=np.r_[n_,0]; c_=p-[0,0,H2]; S7.SOF.append(c_+(p-v*.012+[0,0,-h-.0085]-c_)*e_); f.append([c_+(t_-c_)*e_ for t_ in(p-v*.010+[0,0,-.012],p-v*.001+[0,0,-.013],p+v*o+[0,0,-h],p+v*(o-.004)+[0,0,-h-.006],p-v*.012+[0,0,-h-.0085])])
    f=np.array(f); m=grid(np.concatenate([f[::-1]*[1,-1,1],f[1:]])); tadd('soft_black',m if m.N[:,0].mean()>0 else m.flip(),9.)
    for sd in(-1,1): add('flood_light',sweep([np.array([p+np.r_[-v*.020,0]+[dx,0,-h-.0125+dz] for dx,dz in((-.005,0),(-.004,-.002),(.004,-.002),(.005,0))])*[1,sd,1] for p,v,h in list(zip(K,nr,hh))[:int(np.searchsorted(s,k1-.035))]],None,closed=False))
def ceiling():
    """lamps, loudspeakers, air outlets, assist handles, escape rope lids, seat for them behind the eyebrow windows"""
    for sd in(-1,1):
        for x in(3.30,3.80): mount(prism(rrect(0,0,.17,.085,.02),0,.012,bev=.004,holes=[rrect(0,0,.140,.055,.012)]),x,sd*.30,'trim_grey',11.); mount(prism(rrect(0,0,.142,.057,.012),0,.007),x,sd*.30,'dome_light')
        mount(prism(rrect(0,0,.17,.17,.02),0,.010,bev=.004),3.045,sd*.52,'trim_grey',11.); mount(turned([(0,.0101),(.062,.0101),(.062,.011),(0,.011)],36),3.045,sd*.52,'grille',30.)                                                              # loudspeaker
        mount(turned([(0,0),(.034,0),(.034,.006),(.029,.011),(.021,.012),(.019,.006),(0,.006)],36),2.900,sd*.435,'black_plastic'); mount(turned([(0,.005),(.011,.005),(.013,.014),(.009,.018),(0,.018)],24),2.900,sd*.435,'metal_dark')                # air outlet
        P,n,R=mount(turned([(0,0),(.026,0),(.026,.008),(.022,.012),(0,.012)],36),MAPX[0],sd*MAPX[1],'black_plastic'); d=unit(np.array([2.16,sd*.55,.10])-P-n*.03); add('black_plastic',cyl(P+n*.014,P+n*.016+d*.048,.013,.019)); add('lens_reading',cyl(P+n*.016+d*.0482,P+n*.016+d*.0492,.0165))   # reading lamp
        a,Na=ins(2.86,y=sd*.780); b,Nb=ins(3.00,y=sd*.815); pts=[a+Na*.004,a-Na*.020,a*.84+b*.16-Na*.032,b*.84+a*.16-Nb*.032,b-Nb*.020,b+Nb*.004]; add('soft_black',hose(pts,.0075,34,14)); [add('black_plastic',cyl(p+n*.002,p-n*.008,.015,.012)) for p,n in((a,Na),(b,Nb))]        # assist handle
    P,N=ins(3.44,y=.62,sd=-1,d=D+.002); R=frame_at(P,N); tadd('trim_side',prism(rrect(0,0,.24,.085,.012),0,.004,bev=.0015).xf(R,P),11.); add('black_plastic',prism(rrect(0,-.028,.060,.014,.005),.003,.0055,bev=.001).xf(R,P))        # escape rope
MAPX=(2.865,.400)
# ------------------------------------------------------------------------------------------------ flight engineer's station
def station():
    x0,x1=FX0-.004,FX0+FW*.001+.004; up,lo=FUO,np.array([FX0,FY,FLZ]); zb=FLZ-FLH*.001; n=np.array([0,-C(FTILT),-S(FTILT)]); T=.010; pr=lambda x: [(up[1]-.002,up[2]+.004),(up[1]+FUV[1]*FUH*.001,up[2]+FUV[2]*FUH*.001),(FY,FLZ+.002),(FY,zb-.006)]
    for x,s in((x0-C1/2,-1),(x1+C1/2,1)):                                    # cheeks: profile of the panels 9 mm in front of them, rear edge behind the lining
        q=pr(x); q=[(q[0][0]-.010,q[0][1]+.012),(q[1][0]-.011,q[1][1]-.004),(q[2][0]-.011,q[2][1]-.006),(q[3][0]-.011,q[3][1])]; back=[(max(y+.02,lin_y(x,z)+.012),z) for y,z in((q[3][0],zb-.006),(q[3][0],.30),(q[3][0],FLZ),(q[1][0],.75),(up[1],.90),(up[1],up[2]+.012))]; P_=np.array(q+back); P_=P_ if Polygon(P_).exterior.is_ccw else P_[::-1]
        tadd('trim_grey',prism(P_,-C1/2,C1/2,o=(x,0,0),ex=(0,1,0),ey=(0,0,1),bev=.0025),11.)
    w=x1-x0+2*C1; xm=(x0+x1)/2
    y0,z0=up[1]-.012,up[2]+.010; g=[]                                          # lid from the upper edge of the panel to the ceiling
    for x in np.linspace(x0-C1,x1+C1,13): zt=lin_z(x,y0-.002)+.010; g.append([[x,y0,z0-.012],[x,y0-.002,z0-.004],[x,y0-.002,max(zt,z0+.004)]])
    m=grid(np.array(g)); tadd('trim_grey',m if m.N[:,1].mean()<0 else m.flip(),11.); add('black_plastic',bbox((xm,(y0+up[1])/2+.004,z0-.010),(w,.022,.004),bev=.001))
    add('black_plastic',bbox((xm,FY-.002,FLZ+.004),(x1-x0,.010,.010),bev=.002))                                                                                              # joint of the two panels
    # table with its lip, edge in light alloy, knee panel and cabinet below
    ta,tb=FY-TD,FY-.004; tadd('trim_side',bbox((xm,(ta+tb)/2,TZ-.011),(w,tb-ta,.022),bev=.004),11.); tadd('floor_metal',bbox((xm,ta-.002,TZ-.010),(w,.006,.026),bev=.002),8.); add('black_plastic',bbox((xm,tb-.010,TZ+.004),(x1-x0,.012,.010),bev=.002))
    yk=FY+.040; tadd('trim_side',bbox((xm,yk,(TZ-.02+FLOOR)/2),(w,.010,TZ-.02-FLOOR),bev=.002),11.)
    for x in(x0-C1/2,x1+C1/2): g=[(tb,TZ-.022),(ta+.05,TZ-.022),(ta+.08,TZ-.05),(yk-.05,-.06),(yk-.02,FLOOR),(lin_y(x,FLOOR)+.012,FLOOR),(lin_y(x,-.2)+.012,-.2),(lin_y(x,TZ)+.012,TZ-.022)]; P_=np.array(g); P_=P_ if Polygon(P_).exterior.is_ccw else P_[::-1]; tadd('trim_grey',prism(P_,-C1/2,C1/2,o=(x,0,0),ex=(0,1,0),ey=(0,0,1),bev=.0025),11.)
    for x in(FX0+.17,FX0+.56): tadd('trim_grey',bbox((x,yk-.007,-.235),(.30,.006,.34),bev=.002),11.); add('metal_dark',bbox((x,yk-.014,-.095),(.09,.010,.016),bev=.003))         # doors of the stowage under the table
    # log sheet, pencil, manuals in a pocket at the front cheek, ash tray lid, drawer handle
    R=rot((0,0,1),7.); c=np.array([FX0+.44,ta+.125,TZ+.0012]); add('paper',bbox(c,(.215,.150,.0012),R,bev=0)); add('lever_black',cyl(c+[-.05,-.082,.0045],c+[.09,-.074,.0045],.0035,n=10))
    for i in range(7): add('black_plastic',bbox(c+R@np.array([0,.052-i*.017,.0008]),(.185,.0008,.0004),R,bev=0))
    add('metal_dark',bbox((FX0+.10,ta+.10,TZ+.002),(.085,.060,.005),bev=.002)); add('lever_black',bbox((xm,ta+.004,TZ-.034),(.13,.018,.014),bev=.004)); tadd('trim_side',bbox((xm,ta+.115,TZ-.045),(.46,.22,.046),bev=.004),11.)
    tadd('leather_dark',bbox((x0-C1-.024,.955,.36),(.040,.17,.26),bev=.008),8.); [add('paper',bbox((x0-C1-.024+k*.011,.955,.50),(.008,.150,.045),bev=.001)) for k in(-1,0,1)]
    # reading lamp for the table: swivelling, at the upper edge of the panels (nothing in front of the dials)
    a=np.array([FX0+.52,up[1]-.016,up[2]+.030]); q=unit(np.array([-.10,.02,-1.])); h=a+[0,-.030,-.004]; add('soft_black',cyl(a+[0,.012,0],a+[0,-.012,0],.020)); add('black_plastic',cyl(a+[0,-.010,0],h,.007)); add('black_plastic',cyl(h-q*.022,h+q*.026,.013,.019)); add('lens_reading',cyl(h+q*.0262,h+q*.0270,.0165))
CBG=dict(p6u=['GENERATOR 1','GENERATOR 2','GENERATOR 3','ESSENTIAL BUS'],p6l=['FUEL','HYDRAULICS','ENGINE START','LANDING GEAR','AIR CONDITIONING','FIRE PROTECTION'],p6c=['BATTERY BUS','STANDBY BUS','WARNING LIGHTS','GALLEY AND CABIN','PASSENGER LIGHTS','EXTERIOR LIGHTS'],p18=['COMMUNICATION','NAVIGATION 1','NAVIGATION 2','AUTOPILOT','INSTRUMENTS','ANTI-ICE','FLIGHT CONTROL','LIGHTING'])
WORDS=('IGN','VLV','CONT','IND','XMTR','PUMP','LTS','FAN','ADC','XPDR','VHF','NAV','ADF','DME','GPWS','HEAT','TEMP','OXY','CSD','GCU','FLT DIR','COMP','GYRO','RAD ALT','CVR','FIRE','DET','WARN','FLAP','TRIM','PITOT','EPR')
def cbpanel(name,o,u,v,w,h,groups,nx,ny,seed):
    """panel full of circuit breakers: groups in nx columns and ny rows"""
    p=BP(name,np.asarray(o,float),u,v,w,h,2.4,ts=1.); r=np.random.default_rng(seed); W_,H_=(w-6)/nx-3,(h-6)/ny-3
    cap=turned([(5.2,.2),(5.2,2.4),(3.5,2.4),(3.5,7.9),(0,8.2)],8)
    for i,t in enumerate(groups):
        X_,Y_=4.5+(i%nx)*(W_+3),4.5+(i//nx)*(H_+3); p.mod(X_,Y_,W_,H_,screws=3); p.text(X_+W_/2,Y_+9,t,3.6); a,b=int((W_-14)//25),int((H_-30)//31); m0=[]; dx=(W_-14)/a; dy=(H_-26)/b
        for k in range(a):
            for l in range(b):
                x,y=X_+7+dx*(k+.5),Y_+26+dy*(l+.42); p.text(x,y-11.,WORDS[int(r.integers(len(WORDS)))],2.3)
                if r.random()<.93: m0.append((x,y))
                else: p.c.drawCircle(x,y,5,p.paint(0x2A3036))
        cx,cy=X_+W_/2,Y_+H_/2; ring=[]
        for x,y in m0: q=cap.copy(); q.P=q.P+[x-cx,cy-y,0]; ring.append(q)
        p.put(join(ring),cx,cy,'black_plastic'); p.put(join([(lambda g: Mesh(g.P+[x-cx,cy-y,0],g.N,g.F,g.UV))(flat_rect(2.6,1.9,8.25)) for x,y in m0]),cx,cy,'white_paint')
    return p
def breakers():
    """P6 on the rear wall: above and below the flight engineer's small panel on the right, one more left of the door; P18 on the left wall above the observer's seat"""
    x=REAR-.030; A0=eng727.AO; aw,ah=eng727.AW*.001,eng727.AH*.001; ya,yb=A0[1]-aw,A0[1]
    cbpanel('cb_p6u',(x,.955,1.075),(0,-1,0),(0,0,-1),515.,268.,CBG['p6u'],2,2,61); cbpanel('cb_p6l',(x,yb,A0[2]-ah-.006),(0,-1,0),(0,0,-1),560.,690.,CBG['p6l'],2,3,62); cbpanel('cb_p6c',(x,-.44,1.045),(0,-1,0),(0,0,-1),500.,690.,CBG['p6c'],2,3,63)
    for sd,a,b,zt,zb in((1,ya-.012,yb+.012,1.090,-.300),(-1,.428,.952,1.057,.340)):
        zs=np.linspace(zb,zt,24); out=np.array([(a,zb)]+[(min(b,lin_y(x,z)+.010),z) for z in zs]+[(a,zt)])*[sd,1]; out=out if Polygon(out).exterior.is_ccw else out[::-1]; tadd('trim_grey',prism(out,0,REAR+.01-x-.0095,o=(REAR+.01,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0),bev=.0015),11.)
    # left wall: panel leaning over the seat, in a shallow box
    o=np.array([P18X+P18W*.001,-P18Y,P18Z]); v=np.array([0,-S(P18T),-C(P18T)]); cbpanel('cb_p18',o,(-1,0,0),v,P18W,P18H,CBG['p18'],4,2,64); e=o+v*P18H*.001; n=np.array([0,C(P18T),-S(P18T)])
    for x in(P18X-.007,P18X+P18W*.001+.007): g=[(o[1]+.012,o[2]+.012),(e[1]+.012,e[2]-.010),(-lin_y(x,e[2]-.010)-.012,e[2]-.010),(-lin_y(x,.75)-.012,.75),(-lin_y(x,o[2])-.012,o[2]+.012)]; P_=np.array(g); P_=P_ if Polygon(P_).exterior.is_ccw else P_[::-1]; tadd('trim_grey',prism(P_,-.007,.007,o=(x,0,0),ex=(0,1,0),ey=(0,0,1),bev=.002),11.)
    for q,s in((o,1),(e,-1)):
        g=[]; z=q[2]+s*.010
        for x in np.linspace(P18X-.014,P18X+P18W*.001+.014,11): yw=-(lin_y(x,z)+.012); g.append([[x,q[1]+.012,z-s*.010],[x,q[1]+.010,z],[x,min(yw,q[1]-.01),z]])
        m=grid(np.array(g)); tadd('trim_grey',m if m.N[:,2].mean()*s>0 else m.flip(),11.)
P18X,P18W,P18Y,P18Z,P18T,P18H=3.30,640.,.800,1.000,33.,520.
def behind_rear():
    """second wall just behind the rear wall: closes the narrow gap between its upper edge and the ceiling"""
    U=np.full(121,float(Ux(REAR))); ph=np.linspace(-150,150,121); P=F(U,ph)-fd_normal(F,U,ph)*(D-.012); P=P[P[:,2]>FLOOR][:,1:]; P=P if Polygon(P).exterior.is_ccw else P[::-1]; w=.305
    hole=np.array([(-w,FLOOR-.2),(w,FLOOR-.2),(w,1.335),(-w,1.335)]); g=Polygon(P).difference(Polygon(hole)); g=max(g.geoms,key=lambda q:q.area) if hasattr(g,'geoms') else g; tadd('trim_light',prism(np.array(g.exterior.coords)[:-1],-.006,0.,o=(REAR+.0035,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0)),11.)
def floor():
    X=np.linspace(1.26,REAR+.02,40); g=[]
    for x in X: w=lin_y(x,FLOOR)+.03; g.append([[x,w*t,FLOOR] for t in np.linspace(-1,1,15)])
    m=grid(np.array(g)); tadd('carpet',m if m.N[:,2].mean()>0 else m.flip(),6.67)
    for sd in(-1,1):
        for dy in(-.135,.135): tadd('floor_metal',bbox((2.60,sd*SEAT_Y+dy,FLOOR+.006),(.78,.030,.012),bev=.002),8.); add('black_plastic',bbox((2.60,sd*SEAT_Y+dy,FLOOR+.0125),(.76,.010,.002),bev=.0005))
    for dx in(-.135,.135): tadd('floor_metal',bbox((FEYE[0]+.02+dx,.38,FLOOR+.006),(.030,.70,.012),bev=.002),8.); add('black_plastic',bbox((FEYE[0]+.02+dx,.38,FLOOR+.0125),(.010,.68,.002),bev=.0005))           # rails of the flight engineer's seat
    tadd('floor_studs',bbox((3.30,-.10,FLOOR+.003),(.34,.62,.006),bev=.002),12.5)
def lights(L):
    k=[L(f'dome-{s}{i}',ins(x,y=sd*.30,d=.135)[0],[-.1,-sd*.1,-1],150,3.6,'cockpit/dome') for i,x in enumerate((3.30,3.80)) for sd,s in SDS]
    k+=[L('flood-main-'+s,[1.845,y,.418],[-.62,0,-1],140,.12,'cockpit/flood') for y,s in((-.46,'l'),(0.,'c'),(.46,'r'))]
    k+=[L('flood-mcp',[2.10,0.,.79],[-.75,0,-1],70,.35,'cockpit/console-l'),L('flood-pedestal',[2.62,0.,.93],[-.05,0,-1],48,1.0,'cockpit/flood-ped')]
    k+=[L('map-'+s,ins(MAPX[0],y=sd*MAPX[1],d=.165)[0],[-.62,sd*.10,-1],36,2.6,'cockpit/map-'+s) for sd,s in SDS]
    k+=[L('eng-upper',[FX0+.37,.52,1.05],[0,.62,-1],100,1.0,'cockpit/console-r'),L('eng-table',[FX0+.517,float(FUO[1])-.044,float(FUO[2])-.004],[-.10,.02,-1],90,.55,'cockpit/console-r'),L('map-obs',ins(3.24,y=-.42,d=.075)[0],[-.25,-.1,-1],40,2.2,'cockpit/map-obs')]
    return k
def build():
    lining(); S7.overhead_housing(); ceiling(); S7.window_details(); glareshield(); S7.under_glareshield(0); S7.front(); S7.bodies(); floor(); S7.CABS=False; S7.rear(); behind_rear(); S7.compass()
    for sd,sx in SDS: S7.ledge(sd,sx)
    station(); breakers()
