"""Flight controls (sidesticks, pedals), pilot seats, HUD.   (The windshield wipers belong to the exterior model.)"""
from ck import *
from layout import *
import fuselage as fu
from fuselage import F,Ux,pane
def loft(secs,mat,node=None,parent=None,tile=None,caps=True):
    m=sweep(np.array(secs),None,caps=caps); m=m if m.volume()>0 else m.flip(); (tadd(mat,m,tile,node,parent) if tile else add(mat,m,node,parent)); return m
def sidestick(sd,sx):
    c=np.array([2.765,sd*.885,.1235]); I=np.eye(3); nd='Sidestick_'+sx; J=c+[0,0,.020]                      # gimbal centre
    # recessed base plate and concertina gaiter
    add('black_plastic',prism(rrect(0,0,.150,.150,.022),-.006,.006,o=c,bev=.003)); prof=[]; r0=.055
    for i in range(6): r=r0-.0072*i; prof+=[(r,.006+.0066*i),(r+.0015,.0085+.0066*i),(r-.0042,.0112+.0066*i)]
    g=turned([(0,.004)]+prof+[(0,.006+.0066*6)],48); add('rubber_black',g.xf(I,c),'Gaiter_'+sx); 
    for ax,pr,f in(((1,0,0),'controls/roll',-9.),((0,1,0),'controls/pitch',7.)): anim('Gaiter_'+sx,'rotate',ax,J,pr,factor=f)
    # grip: handed ergonomic loft (leans forward), palm rest, thumb shelf
    k=-sd                                                                                                  # thumb side = inboard for both seats
    ctrl=[(.040,(0,0),(.017,.017),0),(.056,(.001,0),(.0185,.0195),0),(.064,(.004,0),(.030,.026),0),(.074,(.004,0),(.029,.0255),0),(.090,(-.001,0),(.0225,.0205),0),(.112,(-.004,0),(.0205,.0190),0),(.134,(-.009,0),(.0225,.0205),0),(.152,(-.016,0),(.0265,.0235),0),(.170,(-.024,0),(.0275,.0255),0),(.184,(-.030,0),(.0245,.0245),0),(.1925,(-.0335,0),(.0165,.0185),0),(.196,(-.035,0),(.006,.007),0)]
    from scipy.interpolate import PchipInterpolator as PC
    Z=np.array([q[0] for q in ctrl]); f=[PC(Z,[q[1][0] for q in ctrl]),PC(Z,[q[2][0] for q in ctrl]),PC(Z,[q[2][1] for q in ctrl])]; zz=np.unique(np.r_[np.linspace(.040,.184,34),np.linspace(.184,.196,9)]); th=np.linspace(0,2*np.pi,40,endpoint=False); secs=[]
    for z in zz:
        a,b=float(f[1](z)),float(f[2](z)); xo=float(f[0](z)); ct,st=np.cos(th),np.sin(th); e=.86; px=np.sign(ct)*np.abs(ct)**e*a; py=np.sign(st)*np.abs(st)**e*b
        groove=.0016*np.clip(np.sin((z-.086)/.0155*np.pi*2/1.35),0,1)*np.clip(-ct,0,1)*(z<.140)*(z>.080); px=px*(1-groove/a); secs.append(c+np.c_[xo+px,py+k*.0*z,np.full(40,z)])
    loft(secs,'grip_black',nd,tile=14.)
    top=c+[-.034,0,.186]; R=rot((0,1,0),-24)
    # take-over / priority (red) push-button on the thumb face, PTT trigger on the front, side stowage cup
    add('red_plastic',turned([(0,0),(.0075,0),(.0075,.0035),(.0062,.0052),(0,.0055)],30).xf(rot((0,1,0),18),c+[-.014,k*.004,.1900]),f'Pb_Takeover_{sx}',parent=nd); ctl(f'Pb_Takeover_{sx}','ap/cmd/disconnect','set','Sidestick take-over / autopilot disconnect',value=1); add('black_plastic',turned([(.0078,-.001),(.0105,-.001),(.0105,.0022),(.0078,.0022),(.0078,-.001)],30).xf(rot((0,1,0),18),c+[-.014,k*.004,.1895]),nd)
    add('black_plastic',bbox(c+[-.0505,0,.163],(.010,.013,.026),rot((0,1,0),14),bev=.003),f'Pb_Ptt_{sx}',parent=nd); ctl(f'Pb_Ptt_{sx}','com/ptt','set','Push to talk',value=1)
    for ax,pr,fa in(((1,0,0),'controls/roll',18.),((0,1,0),'controls/pitch',16.)): anim(nd,'rotate',ax,J,pr,factor=fa)
    ctl(nd,'controls/pitch','drag','Sidestick',axes=['controls/roll','controls/pitch'])
def armrest(sd):
    """articulated arm rest between seat and stick"""
    c=np.array([3.055,sd*.862,.245]); shp=lambda P: P*np.stack([np.ones(P.shape[:2]),1.-.16*(P[...,0]/.16),1.-.12*(P[...,0]/.16)],-1)+np.stack([0*P[...,0],0*P[...,0],-.012*(P[...,0]/.16)**2-.006*np.clip(1-(P[...,1]/.03)**2,0,1)*(P[...,2]>0)],-1)
    cushion(c,.325,.094,.056,mat='leather_dark',tile=5.5,ex=(5.,5.,3.2),shape=shp,n=72,m=30); add('black_plastic',tube(np.array([c+[a,b,-.002] for a,b in rrect(0,0,.318,.090,.030,n=8,ne=6)]+[c+[-.03,-.045,-.002]])[:-1],.0012,6)); add('black_plastic',bbox(c+[.02,0,-.030],(.20,.050,.018),bev=.005)); add('metal_dark',cyl(c+[.13,-sd*.052,-.03],c+[.13,sd*.03,-.03],.013))
def pedals(sd,sx):
    for k,b in((-1,'left'),(1,'right')):
        y=sd*SEAT_Y+k*.145; nd=f'Pedal_{sx}_{b[0]}'; tp=nd+'_toe'; c=np.array([2.225,y,-.200])
        for dy in(-.045,.045): add('metal',beam(c+[-.06,dy,.28],c+[-.005,dy,.0],.012,.020),nd)
        add('metal',cyl(c+[0,-.062,0],c+[0,.062,0],.010),nd); R=rot((0,1,0),-32)
        pl=prism(rounded_poly([(-.060,-.028),(.060,-.028),(.056,.158),(-.056,.158)],[.014,.014,.03,.03],n=8),-.006,.006,bev=.003).xf(np.array([[0,0,1.],[1,0,0],[0,1.,0]])).xf(R,c); tadd('pedal_pad',pl,41.7,tp,nd)
        for zz in np.linspace(.0,.135,7): add('rubber_black',bbox((.0085,0,zz),(.005,.096,.0075),bev=.002).xf(R,c),tp,nd)
        add('metal_dark',prism(rounded_poly([(-.064,-.032),(.064,-.032),(.060,.163),(-.060,.163)],[.016,.016,.033,.033],n=8),-.010,-.004,bev=.002).xf(np.array([[0,0,1.],[1,0,0],[0,1.,0]])).xf(R,c),tp,nd)
        anim(nd,'translate',(1,0,0),None,'controls/yaw',factor=-k*.075); anim(tp,'rotate',(0,1,0),c,'controls/brake-'+b,factor=-16.); ctl(tp,'controls/yaw','drag','Rudder pedal / toe brake',brake='controls/brake-'+b)
    # shroud, adjustment
    y=sd*SEAT_Y; tadd('trim_grey',join([bbox((2.13,y,.10),(.16,.44,.10),bev=.012)]),11.); tadd('floor_metal',bbox((2.245,y,FLOOR+.03),(.30,.42,.05),rot((0,1,0),9),bev=.006),8.)
def cushion(c,sx,sy,sz,R=np.eye(3),mat='fabric',tile=16.7,puff=1.,ex=(4.2,4.2,3.0),node=None,shape=None,n=44,m=26):
    """superellipsoid upholstered pad, optional shaping fn(P unit)->offset"""
    u=np.linspace(-np.pi/2,np.pi/2,m); v=np.linspace(-np.pi,np.pi,n+1); V,U=np.meshgrid(v,u,indexing='ij'); sp=lambda w,e: np.sign(w)*np.abs(w)**(2/e); cu=sp(np.cos(U),ex[2]); P=np.stack([sx/2*cu*sp(np.cos(V),ex[0]),sy/2*cu*sp(np.sin(V),ex[1]),sz/2*sp(np.sin(U),ex[2])],-1)
    if shape: P=shape(P)
    P[-1]=P[0]; g=grid(P,N=None); N=grid_normals(P[:-1],cu=True); N=np.concatenate([N,N[:1]]); g=Mesh(P,N,grid_faces(n+1,m)).fix(); g=g if g.volume()>0 else g.flip(); q=g.xf(R,c); tadd(mat,q,tile,node); return q
def seat(sd,sx,x0=3.12,y0=None,full=True,z0=FLOOR,tag='Seat_'):
    """pilot seat: grey shell, blue-grey fabric cushions, sheepskin cover, headrest, harness, base column"""
    y=sd*SEAT_Y if y0 is None else y0; o=np.array([x0,y,z0]); nd=None
    B=lambda c,s,R=np.eye(3),b=.006,mat='seat_shell': tadd(mat,bbox(o+c,s,R,b),11.)
    # base
    B((.02,0,.030),(.46,.34,.05),b=.012); B((.02,0,.055),(.40,.30,.03),b=.008,mat='metal_dark'); tadd('seat_shell',prism(rrect(0,0,.26,.24,.05),0,.24,o=o+[.02,0,.06],bev=.01),11.); B((.0,0,.315),(.46,.44,.035),b=.012)
    for s in(-1,1): B((.0,s*.222,.33),(.40,.020,.075),b=.008); add('black_plastic',bbox(o+[-.12,s*.236,.335],(.07,.014,.022),bev=.005)); add('black_plastic',bbox(o+[-.02,s*.236,.335],(.05,.014,.022),bev=.005)); add('metal',cyl(o+[.10,s*.232,.33],o+[.10,s*.250,.33],.017))
    # cushion with thigh supports
    def shp(P): Q=P.copy(); t=P[...,0]/.25; Q[...,2]+=-.012*(1-np.clip(np.abs(P[...,1])/.2,0,1)**2)*(P[...,2]>0)-.018*np.clip(-t-.55,0,1)**1.4*2; return Q
    cushion(o+[-.02,0,.395],.50,.455,.125,mat='sheepskin',tile=8.3,shape=shp); cushion(o+[-.01,0,.362],.515,.47,.085,tile=16.7)
    # back rest: shell + shaped cushion with lateral bolsters
    R=rot((0,1,0),12.); bo=o+[.215,0,.40]
    def bshp(P): Q=P.copy(); w=np.clip(np.abs(P[...,1])/.23,0,1); Q[...,0]+=np.where(P[...,0]<0,-.030*w**3-.016*np.sin(np.clip((P[...,2]+.30)/.36,0,1)*np.pi)*(1-w**2),0.); Q[...,1]*=1-.12*np.clip((P[...,2]-.06)/.3,0,1); return Q
    cushion(bo+R@[-.01,0,.335],.115,.46,.66,R,mat='sheepskin',tile=8.3,ex=(3.,4.6,5.),shape=bshp); cushion(bo+R@[.018,0,.335],.10,.475,.675,R,tile=16.7,ex=(3.,4.6,5.))
    sec=[]
    for t in np.linspace(0,1,22): z=-.03+t*.76; w=.245*(1-.15*np.clip((t-.55)/.45,0,1)**1.5); dpt=.050+.020*np.sin(t*np.pi); e=np.sqrt(max(.03,1-max(0,(abs(t-.5)*2-.9)/.1)**2)); q=rrect(0,0,2*w*e,2*dpt*e,dpt*e*.75,n=8,ne=2); sec.append((np.c_[.070+q[:,1]*.9,q[:,0],np.full(len(q),z)])@R.T+bo)
    loft(sec,'seat_shell',tile=11.)
    for s in(-1,1): add('metal_dark',cyl(bo+[.03,s*.235,.0],bo+[.03,s*.262,.0],.030))
    # head rest
    cushion(bo+R@[-.020,0,.800],.105,.27,.185,R,mat='sheepskin',tile=8.3,ex=(3.,3.6,3.4)); add('metal',join([cyl(bo+R@[.03,s*.06,.66],bo+R@[.03,s*.06,.82],.007) for s in(-1,1)])); tadd('seat_shell',bbox(bo+R@[.035,0,.80],(.045,.20,.14),R,.012),11.)
    # harness: shoulder straps, lap belt, rotary buckle
    belt=lambda pts,w=.045: tadd('belt',(lambda P:(lambda T:sweep([np.array([p+s_*w/2+n_*h for s_,h in((a,.0012),(-a,.0012),(-a,-.0012),(a,-.0012))]) for p,a,n_ in T],None))([(p,)+tuple(fr) for p,fr in zip(P,_fr(P))]))(spline(pts,26)),16.7)
    def _fr(P):
        t=unit(np.gradient(P,axis=0)); out=[]
        for q in t: a=unit(np.array([0,1.,0])-q*q[1]); out.append((a,np.cross(q,a)))
        return out
    for s in(-1,1): belt([bo+R@[.02,s*.075,.665],bo+R@[-.060,s*.078,.660],bo+R@[-.084,s*.085,.52],bo+R@[-.096,s*.095,.33],bo+R@[-.092,s*.088,.17],bo+R@[-.115,s*.062,.105],bo+R@[-.150,s*.030,.082]])
    for s in(-1,1): belt([o+[.16,s*.235,.36],o+[.13,s*.232,.44],o+[.085,s*.175,.476],o+[.055,s*.09,.482],o+[.045,s*.012,.486]],.047)
    b=o+[.045,0,.486]; add('metal',turned([(0,0),(.026,0),(.028,.004),(.028,.012),(.024,.017),(0,.018)],40).xf(rot((0,1,0),-55),b)); add('red_plastic',turned([(0,.0175),(.013,.0175),(.012,.0195),(0,.020)],30).xf(rot((0,1,0),-55),b))
    if full:
        # inboard fold-down arm rest
        c=bo+[-.14,-sd*.262,.17]; cushion(c,.31,.060,.044,mat='leather_dark',tile=5.5,ex=(5.,4.,3.),n=64,m=26); add('metal_dark',cyl(bo+[-.0,-sd*.235,.17],bo+[-.0,-sd*.285,.17],.020)); armrest(sd)
def hud(sd,sx):
    """head-up display: ceiling projector and fold-down combiner glass; the image is conformal from the design eye point"""
    e=EYE*[1,1 if sd<0 else -1,1]; fov=35.; w=np.tan(np.radians(fov/2))*2; h=w*.75; by=.42; d0=.305; tilt=9.                 # combiner leans back at the top
    f=np.array([-1.,0,0]); r=np.array([0,1.,0]); up=np.array([0,0,1.])
    def hit(u,v):
        """point on the (slightly curved) combiner along the ray through image coordinate (u,v)"""
        dr=f+r*((u-.5)*w)+up*((by-v)*h); n=np.array([C(tilt),0,-S(tilt)]); c=e+f*d0+up*(-.012); t=((c-e)@n)/(dr@n); P=e+dr*t[...,None] if False else e+dr*t; q=P-c; return P+f*(-.10*(q[1]**2))
    us=np.linspace(0,1,17); vs=np.linspace(0,1,13); G=np.array([[hit(u,v) for v in vs] for u in us]); N=grid_normals(G); N=N if N[...,0].mean()>0 else -N; UV=np.stack(np.meshgrid(us,vs,indexing='ij'),-1); nm='HUD' if sd<0 else 'HUD_R'; add('display:'+nm,Mesh(G+N*.0004,N,grid_faces(17,13),UV).fix(),'DU_'+nm,'HudCombiner_'+sx); displays.append(dict(id=nm,size=[1600,1200]))
    # glass plate a little larger with rounded corners, thickness 6 mm
    ou=rounded_poly([(-.07,-.06),(1.07,-.06),(1.07,1.07),(-.07,1.07)],.10,n=8,ne=8); P=np.array([hit(u,v) for u,v in ou]); nn=unit(np.array([C(tilt),0,-S(tilt)])); g=Polygon(ou); pts,fc=[],[]
    gu=np.linspace(-.07,1.07,20); gv=np.linspace(-.06,1.07,16); fn=lambda U,V: np.array([hit(a,b) for a,b in zip(np.ravel(U),np.ravel(V))]).reshape(np.shape(U)+(3,)); m=trim(fn,gu,gv,g,eps=1e-3); m=m if m.N[:,0].mean()>0 else m.flip(); bk=m.copy(); bk.P=bk.P-m.N*.006; ed=Mesh(np.stack([P,P-nn*.006],1),np.repeat(unit(P-P.mean(0))[:,None],2,1),grid_faces(len(P),2,cu=True)).fix(); add('hud_glass',join([m,bk.flip()]),'HudCombiner_'+sx,'Cockpit'); add('hud_edge',ed,'HudCombiner_'+sx)
    # arm from the ceiling mount
    top=P[np.argmax(P[:,2])]*[1,0,1]+[0,sd*SEAT_Y,0]; tl,tr=[top+[0,s*.085,-.002] for s in(-1,1)]; mt=np.array([2.905,sd*SEAT_Y,1.195]); tl,tr=tl+[.004,0,.012],tr+[.004,0,.012]; add('black_plastic',beam(tl+[0,-.005,0],tr+[0,.005,0],.0075,.0075,bev=.0022),'HudCombiner_'+sx); [add('metal_dark',bbox(top+[-.001,s*.07,.003],(.008,.010,.017),bev=.0018),'HudCombiner_'+sx) for s in(-1,1)]
    for s in(-1,1): add('black_plastic',hose([top+[.004,s*.086,.012],top+[.022,s*.091,.055],mt+[-.075,s*.092,-.105],mt+[-.025,s*.091,-.040],mt+[0,s*.088,-.012]],.0052,28,12),'HudCombiner_'+sx)
    hub=mt+[0,0,-.010]; add('black_plastic',cyl(hub+[0,-.105,0],hub+[0,.105,0],.015),'HudCombiner_'+sx); ctl('HudCombiner_'+sx,f'controls/hud-stow-{sx}','toggle','HUD combiner: stow / deploy'); anim('HudCombiner_'+sx,'rotate',(0,1,0),hub,f'controls/hud-stow-{sx}',table=[[0,0.],[1,-86.]])
    # projector housing on the ceiling
    c=np.array([3.03,sd*.535,1.345]); R=rot((0,1,0),-30); secs=[]
    for t in np.linspace(0,1,20): x=-.21+.42*t; hh=.046+.020*np.sin(t*np.pi*.9); ww=.108+.012*np.sin(t*np.pi); e1=np.sqrt(max(.05,1-max(0,(abs(t-.5)*2-.86)/.14)**2)); q=rrect(0,0,2*ww*e1,2*hh*e1,.024*e1,n=8,ne=2); secs.append(np.c_[np.full(len(q),x),q[:,0],q[:,1]]@R.T+c)
    loft(secs,'trim_grey',tile=11.); L=c+R@[-.205,0,-.012]; add('black_gloss',bbox(L,(.012,.15,.050),R,bev=.003)); add('lens_dark',ellipsoid(L+R@[-.004,0,0],(.006,.050,.018),24,12))
def build():
    for sd,sx in((-1,'l'),(1,'r')): sidestick(sd,sx); pedals(sd,sx); seat(sd,sx); hud(sd,sx)
    seat(1,'o',x0=4.02,y0=.0,full=False)
