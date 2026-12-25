"""Shell and furnishing of the A380 flight deck: lining with the six window apertures (exactly the exterior panes), glareshield, side consoles, pedestal and footwell structure, tables, overhead housing, rear wall, seats, small equipment."""
from kit import *
import pedestal
D=.108; ZC=.40; N_=8.                                                                            # lining depth below the outer skin; centre and power of the box that limits it behind the windows
TR,WL,ND=11.,5.5,5.5                                                                              # tiles per metre: grained plastic, wall lining, padded leather
Q_=dict(FR='trim_frame',WALL='trim_side',CEIL='trim_light')
def wide(x): t=np.clip((np.asarray(x,float)-3.88)/.36,0,1); return 2.95+(WALL-2.95)*t*t*(3-2*t)
def Lin(d=D):
    """inner lining: the skin moved in by d, behind the windows limited by a rounded box (ceiling CEIL, half width WALL)"""
    def f(U,V): P=F(U,V)-fd_normal(F,U,V)*d; x,y,z=P[...,0],P[...,1],P[...,2]-ZC; h=CEIL+D-d-ZC; n=((np.abs(y)/(wide(x)+D-d))**N_+(np.clip(z,0,None)/h)**N_)**(1/N_); s=(1+n**26)**(-1/26); return np.stack([x,y*s,ZC+z*s],-1)
    return f
_ph=np.linspace(0,150,1501); _cache={}
def _ring(x):
    k=round(float(x),4)
    if k not in _cache:
        f=Lin(); U=np.full(1501,float(Ux(k)))                                                     # the lining moved in along the normal lies further aft: find the station that ends at x
        for _ in range(6): P=f(U,_ph); du=2e-3; g=(f(U+du,_ph)[:,0]-P[:,0])/du; U=np.maximum(U-np.clip((P[:,0]-k)/np.maximum(g,.15),-.08,.08),float(Ux(.9)))
        _cache[k]=(f(U,_ph),U)
    return _cache[k]
def ring(x): return _ring(x)[0]
def Uph(x,ph): return float(np.interp(abs(ph),_ph,_ring(x)[1]))                                   # station of the lining point (x, angle)
def phi_z(x,z): P=ring(x); i=int(np.argmax(P[:,1])); return float(np.interp(-z,-P[:,2],_ph)) if z<P[0,2] else 0.                      # angle of the lining point at height z
def phi_y(x,y): P=ring(x); i=int(np.argmax(P[:,1]))+1; return float(np.interp(y,P[:i,1],_ph[:i]))
def wall_y(x,z): return float(np.interp(-z,-ring(x)[:,2],ring(x)[:,1]))
def top_z(x,y): P=ring(x); i=int(np.argmax(P[:,1]))+1; return float(np.interp(abs(y),P[:i,1],P[:i,2]))
def on(x,y=None,z=None,sd=1,d=0.):
    """point on the lining (moved into the cabin by d) and the normal towards the cabin"""
    f=Lin(); ph=phi_y(x,abs(y))*(1 if y>=0 else -1) if y is not None else phi_z(x,z)*sd; U=np.array([Uph(x,ph)]); V=np.array([ph]); n=-fd_normal(f,U,V,1e-3)[0]; P=f(U,V)[0]; n=n if (n*[0,-P[1],ZC-P[2]]).sum()>0 else -n; return P+n*d,n
def up(m,s=None): return m if (m.N[:,2].mean() if s is None else (m.N*s).sum(1).mean())>0 else m.flip()
def lining():
    f=Lin(); us=np.unique(np.r_[Ux(np.linspace(1.78,3.84,72)),Ux(np.linspace(3.84,4.30,40)),Ux(np.linspace(4.30,REAR+.02,14))]); vs=np.linspace(-128,128,188); xs=np.linspace(1.78,REAR+.02,60); lo=[phi_z(x,FLOOR-.05) for x in xs]; body=Polygon(np.r_[np.c_[Ux(xs),lo],np.c_[Ux(xs),-np.array(lo)][::-1]]); holes=[Polygon(offset_uvphi(pane(i)*[1,sd],.041)) for sd in(1,-1) for i in(1,2,3)]
    hz=[(2.84,None),(2.92,1.15),(3.10,1.17),(3.50,1.17),(3.90,1.14)]; lw=[(3.90,.13),(3.0,.13),(1.9,.13)]; R=[(float(Ux(1.70)),0)]+[(float(Ux(x)),8. if z is None else phi_z(x,z)) for x,z in hz]+[(float(Ux(x)),phi_z(x,z)) for x,z in lw]; R.append((float(Ux(1.70)),R[-1][1])); belt=Polygon(R).union(Polygon(np.array(R)*[1,-1])).buffer(0); g=.0025; wall=body.difference(belt.buffer(g))
    xt=np.linspace(2.3,REAR+.1,40); xt_=np.clip(xt,2.3,REAR); top=Polygon([(float(Ux(a)),phi_z(b,min(1.17,top_z(b,0)-.02))) for a,b in zip(xt,xt_)]+[(float(Ux(a)),-phi_z(b,min(1.17,top_z(b,0)-.02))) for a,b in zip(xt[::-1],xt_[::-1])]).buffer(0)
    q=np.asarray(rr(OVH_W+26,OVH_H+26,20,OVH_W/2,OVH_H/2)); o=np.asarray(OVH_O); P=np.array([o+np.array([0,1.,0])*a*.001+OVH_V*b*.001 for a,b in np.vstack([np.linspace(a,b,6)[:-1] for a,b in zip(q,np.roll(q,-1,0))])]); ov=Polygon([(Uph(p[0],h),h*(1 if p[1]>=0 else -1)) for p in P for h in(phi_y(p[0],abs(p[1])),)]).buffer(0); holes.append(ov)
    for mat,reg in((Q_['FR'],belt.intersection(body)),(Q_['CEIL'],wall.intersection(top)),(Q_['WALL'],wall.difference(top.buffer(g)))): tadd(mat,trim(f,us,vs,reg,holes,eps=1e-3).flip(),TR)
    add('black_plastic',trim(Lin(D-.006),us,vs,body,holes,eps=1e-3).flip())
    for x,z0 in((3.62,1.19),(4.30,.0)):                                                              # covers over the joints of the ceiling panels
        for sd in(-1,1):
            y0=.47 if x<3.7 else 0.; p1=phi_z(x,z0); p0=phi_y(x,y0); T=[on(x,sd=1)[0] if False else Lin()(np.array([float(Ux(x))]),np.array([sd*(p0+(p1-p0)*t)]))[0] for t in np.linspace(0,1,40)]; tadd('trim_grey',sweep(np.array([[p+np.array([dx,0,0])-unit(np.array([0,p[1],p[2]-ZC]))*dz for dx,dz in((-.018,-.001),(-.013,.006),(.013,.006),(.018,-.001))] for p in T]),None,closed=False),TR)
def windows():
    moved(shell350,(0,0,0)); c=shell350.posts.__code__; shell350.posts.__code__=c.replace(co_consts=tuple(((1,2),) if k==((0,1),(1,2)) else k for k in c.co_consts)); shell350.windows(); shell350.posts()          # only the post between the side windows is covered: the one beside the windscreen is a wide panel here
    moved(shell350,(.055,0,-.108)); shell350.compass()
    # dark padded cover above the windows, from the centre post to behind the last pane
    for sd in(-1,1):
        P=[]
        for i in(1,2,3):
            p,n,w=shell350.ring3(pane(i)*[1,sd]); k=np.flatnonzero(w[:,2]>.55); k=k[np.argsort(np.abs(p[k,1]) if i==1 else p[k,0])]; q=(p-n*(D+.006)+w*.172)[k]; P+=[tuple(a) for a in q[2:-2:4]]
        P=np.array(P); P=P[np.argsort(np.abs(P[:,1])*.5+P[:,0])]; P=np.vstack([[[P[0][0]-.012,0,P[0][2]+.018]],P,[P[-1]+[.10,0,-.01]]]); 
        for _ in range(3): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; C_=np.stack([np.interp(np.linspace(0,d[-1],70),d,P[:,j]) for j in range(3)],1); from scipy.ndimage import gaussian_filter1d as gf; C_=gf(C_,3,axis=0,mode='nearest'); sec=[]
        for i,p in enumerate(C_):
            t=unit(C_[min(i+1,69)]-C_[max(i-1,0)]); n=unit(np.array([0,-p[1],ZC-p[2]])+np.array([.35,0,0])); n=unit(n-t*(n@t)); w=np.cross(t,n)*sd; w=w if w[2]>0 else -w; e=min(1,(69-i)/3+.35); a=np.linspace(0,np.pi,13); sec.append(np.array([p+w*.066*np.cos(b)*e+n*(.034*np.sin(b)**.7*e-.004) for b in a]+[p-w*.066*e-n*.03,p+w*.066*e-n*.03]))
        m=sweep(np.array(sec),None); tadd('navy',m if m.volume()>0 else m.flip(),ND)
        sec=[]                                                                                     # sun visor, folded up behind the cover
        for i in range(9,31): p=C_[i]; t=unit(C_[i+1]-C_[i-1]); n=unit(np.array([.35,-p[1],ZC-p[2]])); n=unit(n-t*(n@t)); w=np.cross(t,n)*sd; w=w if w[2]>0 else -w; sec.append(np.array([p+w*a_+n*b_ for a_,b_ in((.066,.012),(.190,.020),(.190,.024),(.066,.016))]))
        m=sweep(np.array(sec),None); add('visor',m if m.volume()>0 else m.flip()); q=np.array(sec); add('black_plastic',tube(q[:,1:3].mean(1),.006,10)); add('metal_dark',join([cyl(q[k,0],q[k,0]+unit(q[k,1]-q[k,0])*.03,.007) for k in(2,-3)]))
        for i in(8,24,52): p=C_[i]; n=unit(np.array([.35,-p[1],ZC-p[2]])); add('metal_dark',cyl(p+n*.026,p+n*.0325,.006))
LIP=[(2.2255,0.,.5145),(2.2255,.30,.5145),(2.2265,.335,.5135),(2.262,.47,.509),(2.299,.615,.506),(2.337,.70,.5025),(2.366,.765,.499),(2.44,.885,.480),(2.53,1.015,.452),(2.63,1.15,.420),(2.72,1.29,.388),(2.79,1.43,.358)]
def glareshield():
    n=180; cv=shell350.curve; P,N,W=shell350.ring3(pane(1)); j=sorted([i for i in range(len(P)) if P[i,2]<.605 and W[i,2]<-.15 and P[i,1]>.10],key=lambda i:P[i,1]); B1=(P-N*.085+W*.040)[j]; P2,N2,W2=shell350.ring3(pane(2)); j2=sorted([i for i in range(len(P2)) if W2[i,2]<-.5 and P2[i,0]>2.50],key=lambda i:P2[i,0]); B2=(P2-N2*.085+W2*.040)[j2]
    B=np.vstack([[B1[0][0]-.012,0,B1[0][2]],B1[::3],B2[::4]]); B=B[np.r_[True,np.linalg.norm(np.diff(B,axis=0),axis=1)>.012]]; e=np.argmin(np.abs(B[:,0]-2.84)); B=cv(B[:e+1],n); A=cv(LIP+[tuple(B[-1]+[-.004,-.004,.004])],n); globals()['LIPC']=A; T=[]
    for a,b in zip(A,B):
        d=b-a; L=np.hypot(d[0],d[1]); fw=np.r_[d[:2]/max(L,1e-6),0]; r=min(.015,L*.3); T.append([a+fw*.05+[0,0,-.0145],a+fw*.012+[0,0,-.0145]]+[a+fw*(r-r*np.cos(t))+np.array([0,0,-r+r*np.sin(t)]) for t in np.linspace(-.9,np.pi/2,10)]+[a+fw*r+(b-a-fw*r)*t+np.array([0,0,1])*(np.sin(np.pi*t)*.012*min(1,L/.35)**2) for t in np.linspace(0,1,34)[1:]])
    G=np.array(T); tadd('glareshield',up(grid(np.concatenate([G[::-1]*[1,-1,1],G[1:]]))),9.)
    lip=lambda y: np.array([np.interp(abs(y),LIPC[:,1],LIPC[:,i]) for i in(0,)]+[y]+[np.interp(abs(y),LIPC[:,1],LIPC[:,2])]); hh=lambda y: np.interp(abs(y),[0,.326,.335,.62,.765,1.05,1.4,1.55],[.100,.100,.086,.082,.070,.045,.030,.010]); mx,mz=2.128,.392
    U_=np.unique(np.r_[np.linspace(-1.555,1.555,126),[-.331,-.327,.327,.331]]); rows=[]
    for y in U_:
        a=lip(y); h=hh(y); q=np.clip((abs(y)-.70)/.35,0,1); bx=mx+(a[0]-mx-.02)*q; k=np.interp(abs(y),[.77,.90],[0,1]); rows.append([a+[-.004+.0045*k,0,-.012],a+[.004+.0145*k,0,-h],a+[.002+.012*k,0,-h-.007],a+[-.004,0,-h-.010],[a[0]*.55+bx*.45,y,(a[2]-h-.010)*.55+(mz-.004)*.45 if q<1 else a[2]-h-.012],[bx,y,mz if q<1 else a[2]-h-.012]])
    tadd('soft_black',up(grid(np.array(rows)),[1.,0,-.6]),9.)
    for y0 in(-.52,0.,.52): a=lip(y0); add('metal_dark',bbox(a+[-.05,0,-hh(y0)-.018],(.030,.055,.010),bev=.003)); add('metal',cyl(a+[-.05,-.018,-hh(y0)-.026],a+[-.05,.018,-hh(y0)-.026],.004))      # clips under the glareshield
    sec=[np.array([lip(y)+[-.030+dx,0,-hh(y)-.0125+dz] for dx,dz in((-.005,0),(-.004,-.0022),(.004,-.0022),(.005,0))]) for y in np.linspace(-.74,.74,60)]; add('flood_light',sweep(np.array(sec),None,closed=False))
def surround():
    """lining between the main panel, the terminals in the side panels, the glareshield and the walls"""
    lx=lambda y,i: np.interp(y,LIPC[:,1],LIPC[:,i])
    for sd in(-1,1):
        u=np.array([S(YAW),C(YAW),0]); v=np.array([C(YAW)*S(TILT),-S(YAW)*S(TILT),-C(TILT)]); e=np.array(OIT_O); A=lambda z: e+u*(OIT_W/1000-.004)+v*((e[2]-z)/C(TILT)); rows=[]
        for w in np.linspace(0,1,22):
            row=[]
            for t in np.linspace(0,1,16):
                zt=float(np.interp(w,[0,.1,.2,.3,.4,.5,.6,.7,.8,.88,1],[.418,.405,.393,.380,.367,.354,.341,.324,.292,.242,.176])); z=zt+(-.034-zt)*t; a=A(z)-[0,0,0]; xb=2.90-.10*t; b=np.array([xb,wall_y(xb,z)+.012,z]); c=a+u*.26+[0,0,0]; p=a*(1-w)**2+2*c*w*(1-w)+b*w*w; row.append(p*[1,sd,1])
            rows.append(row)
        G=np.array(rows); m=grid(G); m=up(m,[1.,-.6*sd,0]); tadd('trim_grey',m,TR)
        # round air outlet and hand microphone below / beside the terminal
        def frame_at(i,j): n=unit(np.cross(G[i+1,j]-G[i-1,j],G[i,j+1]-G[i,j-1])); n=n if n[0]>0 else -n; a=unit(G[i+1,j]-G[i-1,j]); return G[i,j],np.stack([a,np.cross(n,a),n],1)
        q,R=frame_at(5,11); add('black_plastic',turned([(.028,-.004),(.040,-.004),(.040,.004),(.036,.0075),(.030,.0075),(.028,.003),(.028,-.004)],48).xf(R,q)); add('metal_dark',join([bbox((0,k*.009,.001),(.054*np.sqrt(1-(k*.32)**2),.0016,.008),bev=.0003) for k in(-2,-1,0,1,2)]).xf(R,q)); add('black_gloss',turned([(0,-.003),(.028,-.003),(.028,-.002),(0,-.002)],36).xf(R,q))
        q,R=frame_at(12,7); add('black_plastic',prism(rrect(0,0,.052,.105,.014),0,.034,bev=.006).xf(R,q+R[:,2]*.004)); add('black_gloss',prism(rrect(0,.030,.030,.024,.004),.034,.0355).xf(R,q+R[:,2]*.004)); add('rubber_black',hose([q+R@[0,-.05,.02],q+R@[.01,-.09,.03],q+R@[.03,-.13,.03],q+R@[.035,-.17,.012]],.0035,40,8))
        # strip above the terminal, up to the glareshield; sill from the terminal down to the console top
        g=[]
        for t in np.linspace(-.02,1.03,16): a=e+u*OIT_W/1000*t-v*(OIT_H/2000-.004); b=np.array([lx(a[1],0)-.010,a[1]+.004,lx(a[1],2)-.060]); g.append([(a*(1-s)+b*s)*[1,sd,1] for s in np.linspace(0,1,6)])
        tadd('trim_grey',up(grid(np.array(g)),[1.,0,0]),TR); g=[]
        for t in np.linspace(-.05,1.04,18): a=e+u*OIT_W/1000*t+v*(OIT_H/2000-.004); b=a*[1,1,0]+[.115,-.01,-.034]; g.append([(a*(1-s)**2+2*(a+v*.085)*s*(1-s)+b*s*s)*[1,sd,1] for s in np.linspace(0,1,10)])
        tadd('navy',up(grid(np.array(g)),[1.,0,1.]),ND)
    add('black_plastic',join([bbox((2.045,0,.25),(.02,1.9,.27),bev=.001),bbox((2.13,0,.385),(.18,1.62,.004),bev=.0005)]))
    tadd('soft_black',bbox((1.835,0,-.18),(.012,2.6,.70),rot((0,1,0),-12),bev=.001),8.); tadd('navy',bbox((2.05,0,.112),(.32,1.50,.012),bev=.003),ND)
def tables():
    """sliding tables with keyboard under the displays (stowed: under the panel; sheet CTL table-l/r), column with foot rests, side cheeks"""
    for sd,s in((-1,'l'),(1,'r')):
        nd='Table_'+s; o=np.array([2.262,sd*.53-.20,.092]); q=Panel('table_'+s,o-np.array([.225,0,0]),(0,1,0),(1,0,0),400.,225.,3.2,bg=0x2F343C,rough=.45); k=13; CUR[0]=nd
        q.put(slab(400,225,-13,0,16,2.4),200,112.5,None,nd); q.rect(48,20,304,104,0x20242A,3.,glow=False); q.put(slab(110,16,-15,-4,4,1.5),200,226,'black_plastic',nd)
        for r,row in enumerate(('1234567890-=<','QWERTYUIOP[]|','ASDFGHJKL;\'# ','ZXCVBNM,./   ')):
            for i,ch in enumerate(row): q.key(62+i*21+r*5-(5 if r else 0),32+r*19,17.5,15.5,2.,face=KEY,well=.3,r=1.2,node=nd); q.text(62+i*21+r*5-(5 if r else 0),32+r*19,ch.strip(),5.,glow=False)
        for x,w in((78,40),(196,150),(306,40)): q.key(x,108,w,13.,2.,face=KEY,well=.3,r=1.2,node=nd)
        q.rect(160,142,80,44,0x1D222A,3.,glow=False); CUR[0]='Cockpit'; anim(nd,'translate',(1,0,0),None,f'controls/table-{s}',factor=.265); ctl(nd,f'controls/table-{s}','toggle','Sliding table with keyboard: stow / pull out')
        for d in(-.19,.19): add('metal',bbox((2.13,sd*.53+d,.082),(.28,.012,.014),bev=.002)); add('metal',bbox((2.16,sd*.53+d,.076),(.24,.007,.008),bev=.002),nd)
        tadd('navy',bbox((2.225,sd*.53-sd*.0,.122),(.012,.96,.018),bev=.004),ND)
        # foot rest column between the pedals
        y=sd*.53; pr=[(2.13,.085),(2.225,.085),(2.262,-.02),(2.318,-.20),(2.395,-.36),(2.450,FLOOR),(2.13,FLOOR)]; tadd('navy',prism(rounded_poly(pr,[.01,.03,.05,.1,.1,.01,.01]),-.066,.066,o=(0,y,0),ex=(1,0,0),ey=(0,0,1),bev=.008),ND); a,b=np.array([2.268,y,-.03]),np.array([2.394,y,-.352])
        for t in np.linspace(.28,.98,15): p=a+(b-a)*t; add('rubber_black',bbox(p+[.0065 if t<.55 else .0075,0,.002],(.010,.108,.007),rot((0,1,0),-22),bev=.002))
        add('metal_dark',bbox((2.258,y,.028),(.012,.050,.040),rot((0,1,0),-18),bev=.003)); add('black_plastic',bbox((2.268,y,.024),(.010,.030,.012),bev=.003))
        for k in(-1,1):                                                                               # ridged foot rests outside the pedals
            c=np.array([2.16,y+k*.255,-.23]); R=rot((0,1,0),-32); tadd('navy',bbox(c,(.018,.115,.33),R,bev=.006),ND); add('rubber_black',join([bbox((.011,0,z),(.006,.100,.008),bev=.002).xf(R,c) for z in np.linspace(-.145,.145,14)])); tadd('navy',beam(c+[0,0,-.14],c+[-.10,0,-.27],.05,.03),ND)
def pedestal_body():
    x0,x1,x2=PED_O[0],PED_O[0]+AFT_Y/1000*C(4),PED_O[0]+PED_H/1000*C(4); top=lambda x: PED_O[2]-.0065-(x-PED_O[0])*np.tan(np.radians(4))
    for sd in(-1,1):
        q=[(2.10,.12),(2.196,.12),(2.215,.098),(x0-.02,top(x0)-.004),(x1+.012,top(x1)+.004),(x1+.012,FLOOR),(2.10,FLOOR)]; tadd('navy',prism(q,-.008,.008,o=(0,sd*.279,0),ex=(1,0,0),ey=(0,0,1),bev=.003),ND)
        tadd('navy',prism([(x1-.01,top(x1)+.004),(x2+.016,top(x2)+.004),(x2+.016,FLOOR),(x1-.01,FLOOR)],-.007,.007,o=(0,sd*.236,0),ex=(1,0,0),ey=(0,0,1),bev=.003),ND)
        tadd('floor_metal',join([bbox(((x0+x1)/2-.10,sd*.290,FLOOR+.05),(x1-x0+.20,.005,.10),bev=.002),bbox(((x1+x2)/2+.004,sd*.2455,FLOOR+.05),(x2-x1,.005,.10),bev=.002)]),8.)
        for x in np.linspace(x0+.05,x2-.03,7): y=.2875 if x<x1 else .2435; add('metal',cyl((x,sd*y,top(x)-.045),(x,sd*(y+.0025),top(x)-.045),.0055))
        for x in np.linspace(x0+.05,x2-.03,7): y=.2875 if x<x1 else .2435; add('metal',cyl((x,sd*y,FLOOR+.13),(x,sd*(y+.0025),FLOOR+.13),.0055))
    for sd in(-1,1): tadd('navy',bbox((x1+.006,sd*.258,(top(x1)+FLOOR)/2),(.014,.050,top(x1)-FLOOR),bev=.003),ND)
    tadd('navy',bbox((x2+.012,0,(top(x2)+FLOOR)/2),(.014,.486,top(x2)-FLOOR+.004),bev=.004),ND); tadd('navy',bbox(((x0+x2)/2,0,top(x2)-.05),(x2-x0,.46,.006),bev=.001),ND)
TOPZ=-.030
def side_console(sd,s):
    """side console: sidestick, tiller, oxygen mask box, cup holder, light controls, stowage lids"""
    y0=.795; X=np.r_[np.linspace(2.33,2.62,8),np.linspace(2.66,3.70,22)]; g=[]
    for x in X: yw=max(wall_y(x,TOPZ)+.015,y0+.2); r=.022; g.append([[x,sd*a,b] for a,b in [(y0+.03,FLOOR),(y0+.012,-.22),(y0,TOPZ-r-.01),(y0,TOPZ-r)]+[(y0+r-r*np.cos(t),TOPZ-r+r*np.sin(t)) for t in np.linspace(.2,np.pi/2,7)]+[(y0+.10,TOPZ),((y0+yw)/2,TOPZ),(yw,TOPZ+.001)]])
    G=np.array(g); tadd('navy',up(grid(G),[0,-sd,1.]),ND); tadd('navy',prism([(2.10,FLOOR),(2.36,FLOOR),(2.36,TOPZ-.012),(2.305,-.012),(2.258,.05),(2.232,.135),(2.10,.135)],-.006,.006,o=(0,sd*(y0-.004),0),ex=(1,0,0),ey=(0,0,1),bev=.003),ND)
    L=np.vstack([G[-1],[[X[-1],G[-1][-1][1],FLOOR]]]); c=cap_loop(L); tadd('navy',c if c.N[:,0].mean()>0 else c.flip(),ND)
    w,h=270.,690.; o=np.array([2.665,sd*.975 if sd>0 else -.975-w/1000,TOPZ+.004]); p=Panel('side_'+s,o,(0,1.,0),(1.,0,0),w,h,4.5,bg=0x30353D,rough=.5); X_=(lambda a:a) if sd>0 else (lambda a:w-a)
    def mod(x,y,ww,hh,**k): a=min(X_(x),X_(x+ww)); p.rect(a,y,ww,hh,PAN,2); p.module(a,y,ww,hh,**k)
    mod(2,2,140,150); tx,ty=X_(72),84.; p.c.drawCircle(tx,ty,46,p.paint(0x2E3237)); p.arc(tx,ty,51,-75,75,LEG,.6); p.poly([(tx-38,ty-40),(tx-46,ty-33),(tx-36,ty-32)]); p.poly([(tx+38,ty-40),(tx+46,ty-33),(tx+36,ty-32)]); p.line([(tx,ty-49),(tx,ty-55)],LEG,.9); p.text(tx,ty-66,'STEERING',3.2); nd='Tiller_'+s
    p.put(turned([(0,0),(40,0),(40,4),(34,9),(20,12),(20,24),(0,24)],56),tx,ty,'black_plastic'); a=np.linspace(-150,150,60); rg=[]
    for t in a: q=np.radians(t); r=33.; cc=np.array([r*np.sin(q),r*np.cos(q),40-4*np.cos(q)]); d=np.array([np.sin(q),np.cos(q),0]); k=7.5*(1 if abs(t)<140 else np.sqrt(max(.05,1-((abs(t)-140)/11)**2))); rg.append(np.array([cc+d*k*np.cos(f)+np.array([0,0,1])*k*1.05*np.sin(f) for f in np.linspace(0,2*np.pi,18,endpoint=False)]))
    p.put(join([sweep(np.array(rg),None),turned([(0,20),(17,20),(17,30),(13,36),(0,38)],40),slab(12,40,28,38,4,2,cy=16)]),tx,ty,'lever_black',nd); p.put(turned([(0,37.5),(8,37.5),(8,40),(7,41),(0,41)],30),tx,ty,'black_gloss',f'Pb_PedalDisc_{s}',parent=nd); ctl(f'Pb_PedalDisc_{s}','controls/nws-pedal-disc','toggle','Rudder pedal steering disconnect'); anim(nd,'rotate',-p.n,p.P(tx,ty),'controls/tiller',factor=75.); ctl(nd,'controls/tiller','drag','Nose-wheel steering tiller',range=[-1,1])
    mod(2,158,140,58)
    for i,(l,pr) in enumerate((('FLOOR LT','light-floor'),('MAP HOLDER','light-map'),('OIT LT','light-ois'))): p.pot(X_(26+i*46),189,13,f'controls/{pr}-{s}',f'Knob_Sc_{pr}_{s}',l,lo=None,hi=None,tip=l+' light')
    mod(2,222,140,196); bx=X_(72); p.put(slab(116,132,0,7,6,1.6),bx,298,'panel_plain'); p.put(slab(2,124,7,7.4,.5,0),bx,298,'black_plastic'); [p.put(slab(20,8,6.8,10,3,1),bx+k*20,298,'red_plastic') for k in(-1,1)]; p.text(bx,375,'OXYGEN MASK',3.6); p.text(bx,383,'PRESS TO TEST AND RESET',2.2); p.toggle(bx-28,402,f'controls/oxy-n100-{s}',f'Sw_OxyN_{s}',None,('100%','N'),(1,0),tip='Oxygen mask N / 100%',ts=2.4,sz=.8); p.put(turned([(0,0),(8,0),(8,4),(7,5),(0,5)],30),bx+26,402,'red_plastic')
    cx,cy=X_(205),70.; p.put(turned([(33,-1),(44,-1),(44,1.5),(42,3),(36,3),(34,1.5),(33,-1)],52),cx,cy,'black_plastic'); p.put(turned([(0,.2),(34,.2),(34,.3),(0,.3)],40),cx,cy,'black_gloss')
    for y,hh,n in((130,150,'HEADSET'),(290,180,'STOWAGE'),(480,200,'DOCUMENTS')): p.put(slab(112,hh,0,6,8,2.),X_(205),y+hh/2,'navy_plain'); p.put(slab(46,12,5.6,9,4,1.2),X_(205),y+hh-16,'black_plastic')
    p.put(slab(140,262,0,6,8,2.),X_(72),556,'navy_plain'); p.put(slab(46,12,5.6,9,4,1.2),X_(72),670,'black_plastic')
def floor():
    g=[]
    for x in np.linspace(1.86,REAR,36): w=wall_y(x,FLOOR)+.02; g.append([[x,w*t,FLOOR] for t in np.linspace(-1,1,13)])
    tadd('carpet',up(grid(np.array(g))),6.67)
    for sd in(-1,1):
        tadd('floor_studs',bbox((2.24,sd*.545,FLOOR+.004),(.66,.44,.008),bev=.002),12.5)
        for dy in(-.13,.13): add('metal_dark',bbox((3.14,sd*SEAT_Y+dy,FLOOR+.006),(1.05,.034,.012),bev=.003)); add('black_plastic',bbox((3.14,sd*SEAT_Y+dy,FLOOR+.0125),(1.05,.010,.002),bev=.0004))
def rear_wall():
    x=REAR; zs=np.linspace(FLOOR,CEIL-.004,60); a=np.array([(wall_y(x-.02,z)+.02,z) for z in zs]+[(max(.002,wall_y(x-.02,CEIL-.004)*t),CEIL-.002) for t in(.8,.4,0)]); poly=np.r_[a,(a*[-1,1])[::-1]]; dw,dz=.33,1.36; R=dict(o=(x,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0)); hole=rounded_poly([(-dw,FLOOR+.012),(dw,FLOOR+.012),(dw,dz),(-dw,dz)],[.004,.004,.05,.05],n=8); tadd('trim_light',prism(poly,-.03,0.,holes=[hole],**R),TR)
    tadd('trim_side',prism(rounded_poly([(-dw+.004,FLOOR+.015),(dw-.004,FLOOR+.015),(dw-.004,dz-.004),(-dw+.004,dz-.004)],[.004,.004,.046,.046],n=8),-.034,-.004,bev=.004,**R),TR); tadd('trim_grey',prism(rounded_poly([(-dw-.035,FLOOR),(dw+.035,FLOOR),(dw+.035,dz+.035),(-dw-.035,dz+.035)],[.004,.004,.07,.07],n=8),-.012,.012,bev=.005,holes=[hole],**R),TR)
    for cy,cz,w,h in((0,.80,.44,.72),(0,-.03,.44,.56)): tadd('trim_grey',prism(rrect(cy,cz,w,h,.04),0,.004,o=(x-.003,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0),bev=.0015,holes=[rrect(cy,cz,w-.02,h-.02,.032)]),TR)
    add('black_plastic',bbox((x+.036,0,.45),(.004,.80,1.95),bev=0)); add('metal',join([bbox((x-.012,.255,.27),(.016,.05,.16),bev=.004),cyl((x-.012,.255,.31),(x-.06,.255,.31),.010),beam((x-.06,.262,.31),(x-.06,.15,.31),.018,.018)])); add('black_gloss',cyl((x,0,1.07),(x-.010,0,1.07),.011))
    for sd in(-1,1):                                                                                 # wardrobe and equipment stowage beside the door
        d=.40
        for ya,yb,z0,z1 in((.42,1.10,FLOOR,.10),(.42,1.10,.11,.86),(.42,1.10,.87,1.46),(1.11,1.80,FLOOR,.10),(1.11,1.80,.11,.86),(1.11,1.80,.87,1.46)): yb=min(yb,wall_y(x-.2,z1)+.01); tadd('trim_light',bbox((x-d/2,sd*(ya+yb)/2,(z0+z1)/2),(d,yb-ya,z1-z0-.006),bev=.006),TR); add('black_plastic',bbox((x-d-.001,sd*(ya+.05),(z0+z1)/2),(.006,.022,.09),bev=.002)); add('white_paint',bbox((x-d-.0005,sd*(ya+yb)/2,z1-.05),(.002,.09,.018),bev=.0004))
    # folded observer seats on the stowage fronts
    for sd in(-1,1): c=np.array([x-.40-.055,sd*1.45,.02]); furnish.cushion(c-SHIFT,.09,.40,.44,mat='fabric',tile=16.7,ex=(3.,4.6,5.)); furnish.cushion(c-SHIFT+[.01,0,.50],.07,.38,.44,mat='fabric',tile=16.7,ex=(3.,4.6,5.)); add('metal_dark',join([bbox(c+[.03,k*.215,.12],(.03,.018,.85),bev=.004) for k in(-1,1)])); add('belt_plain',join([bbox(c+[-.040,k*.09,.52],(.004,.045,.36),bev=.001) for k in(-1,1)]))
def housing():
    """raised frame around the overhead panel up to the ceiling and the padded hand rails at both sides"""
    n=np.cross(OVH_V,[0,1.,0]); o=np.array(OVH_O); W,H=OVH_W,OVH_H; R=np.stack([[0,1.,0],OVH_V,n],1)*.001; P=lambda x,y,z=0.: o+np.array([0,1.,0])*x*.001+OVH_V*y*.001+n*z*.001; out=rr(W+36,H+36,22,W/2,H/2,n=10)
    tadd('trim_grey',prism(out,-10,5,bev=4.,holes=[rr(W+4,H+4,4,W/2,H/2,n=10)]).xf(R,o),TR); q=np.vstack([np.linspace(a,b,8)[:-1] for a,b in zip(np.asarray(out),np.roll(np.asarray(out),-1,0))]); rows=[]
    for a,b in q:
        p=P(a,b,-6.); zt=max(top_z(p[0],p[1])+.03,p[2]+.004); e=(np.array([a,b])-[W/2,H/2]); e=np.array([0,np.sign(e[0])*min(1,abs(e[0])/(W/2)),0]); rows.append([np.array([p[0],p[1],p[2]+(zt-p[2])*t])+e*.030*np.sin(t*np.pi/2)**2 for t in np.linspace(0,1,7)])
    m=grid(np.array(rows),cu=True); c=P(W/2,H/2,-60); m=m if ((m.P-c)*m.N*[1,1,0]).sum()>0 else m.flip(); tadd('trim_grey',m,TR)
    for sd in(-1,1):
        sec=[]; ys=np.linspace(-10,H-6,40)
        for i,y in enumerate(ys): t=i/39; e=np.sqrt(np.clip(1-np.abs(2*t-1)**10,.02,1)); cc=P(W/2+sd*(W/2+58),y,-16-26*np.sin(t*np.pi)*.6); a=np.linspace(0,2*np.pi,22,endpoint=False); w=36+6*np.sin(t*np.pi); sec.append(np.array([cc+(np.array([0,1.,0])*np.sign(np.cos(b))*abs(np.cos(b))**.75*w*e+n*np.sign(np.sin(b))*abs(np.sin(b))**.75*26*e)*.001 for b in a]))
        m=sweep(np.array(sec),None); tadd('navy',m if m.volume()>0 else m.flip(),ND)
        for y in(150,430,710): c=P(W/2+sd*(W/2+58),y,18.); add('black_plastic',prism(rr(36,150,14),-4,1.6,bev=1.2).xf(R,c))                                              # hand holds
        for y in(40,H-60): add('metal_dark',turned([(0,0),(6,0),(6,1.6),(0,2.2)],20).xf(R,P(W/2+sd*(W/2+58),y,8.5)))
def ceiling():
    def mount(m,x,y,mat,scale=None,h=0.):
        P,n=on(x,y=y); e=unit(np.cross([1,0,0],n)); R=np.stack([np.cross(e,n),e,n],1); R=R if np.linalg.det(R)>0 else R@np.diag([-1,1,1]); q=m.xf(R,P+n*h); (tadd(mat,q,scale) if scale else add(mat,q)); return P,n
    for sd in(-1,1):
        mount(prism(rrect(0,0,.30,.11,.02),0,.010,bev=.004,holes=[rrect(0,0,.27,.08,.012)]),4.00,sd*.62,'trim_grey',TR); mount(prism(rrect(0,0,.272,.082,.012),0,.006),4.00,sd*.62,'dome_light'); mount(prism(rrect(0,0,.17,.17,.02),0,.009,bev=.004),3.82,sd*1.00,'grille',41.)
        mount(turned([(0,0),(.036,0),(.036,.006),(.031,.011),(.022,.012),(.020,.006),(0,.006)],40),3.30,sd*.80,'black_plastic'); mount(turned([(0,.005),(.011,.005),(.013,.014),(.009,.018),(0,.018)],24),3.30,sd*.80,'metal_dark')
        P,n=mount(turned([(0,0),(.026,0),(.026,.008),(.022,.012),(0,.012)],36),3.12,sd*.66,'black_plastic'); d=unit(np.array([2.60,sd*.56,-.15])-P); add('black_plastic',cyl(P+n*.014,P+n*.016+d*.045,.014,.019)); add('lens_reading',cyl(P+n*.016+d*.0452,P+n*.016+d*.0462,.0165))
        mount(prism(rrect(0,0,.10,.20,.02),0,.012,bev=.004),4.42,sd*1.25,'trim_side',TR)
    y=.28; f=Lin(D+.004); q=np.array([(float(Ux(a)),phi_y(a,abs(b))*(1 if b>=0 else -1)) for a,b in rounded_poly([(3.86,-y),(4.24,-y),(4.24,y),(3.86,y)],.05,n=7)]); tadd('trim_side',trim(f,np.linspace(float(Ux(3.86)),float(Ux(4.24)),8),np.linspace(-14,14,24),Polygon(q),eps=1e-3).flip(),TR); P=Lin(D+.004)(q[:,0],q[:,1]); add('rubber_black',tube(np.vstack([P,P[:2]]),.004,8,cap=False)); mount(prism(rrect(0,0,.05,.14,.02),0,.010,bev=.004),4.05,0.,'black_plastic'); mount(bbox((0,0,.013),(.022,.10,.012),bev=.004),4.05,0.,'red_plastic')     # escape hatch
def small():
    """grab handles, window crank, sunshade cassettes, eye reference, headsets, extinguisher, axe"""
    for sd in(-1,1):
        p0,n0=on(2.505,z=.60,sd=sd,d=.034); p1,n1=on(2.665,z=.88,sd=sd,d=.034); add('soft_black',hose([p0-n0*.012,p0+n0*.020,p0*.86+p1*.14+n0*.030,(p0+p1)/2+n0*.034,p0*.14+p1*.86+n1*.030,p1+n1*.020,p1-n1*.012],.0085,34,16)); [add('black_plastic',cyl(p-n*.016,p+n*.004,.016,.013)) for p,n in((p0,n0),(p1,n1))]
        P=np.array([on(x,z=1.075-.015*((x-3.1)/.5)**2,sd=sd,d=.040)[0] for x in np.linspace(2.74,3.72,24)]); tadd('trim_grey',tube(P[1:-1],.018,18),TR); add('metal',tube(P[3:-3]+np.array([0,-sd*.004,-.021]),.0035,10))
        c,n=on(3.02,z=.165,sd=sd); t=np.array([1.,0,0]); b=np.cross(n,t); R=np.stack([t,b,n],1); add('black_plastic',turned([(0,0),(.034,0),(.034,.012),(.028,.018),(0,.018)],36).xf(R,c)); nd='WinCrank_'+('l' if sd<0 else 'r'); add('metal',join([beam((0,0,.026),(.085,0,.026),.016,.010,bev=.003),cyl((0,0,.010),(0,0,.034),.012)]).xf(R,c)); add('black_plastic',turned([(0,.030),(.012,.030),(.013,.060),(.010,.066),(0,.066)],24).xf(R,c+R@[.080,0,0]))                 # sliding window crank
        # headset on its hook behind the last window
        p,n=on(3.93,z=.70,sd=sd); R=np.stack([[1,0,0],np.cross(n,[1,0,0]),n],1); R[:,1]=unit(R[:,1]); R[:,1]*=np.sign(R[2,1]); c=p+n*.05; add('black_plastic',join([cyl(p-n*.01,p+n*.055,.008),cyl(p+n*.050,p+n*.058,.014)])); a=np.radians(np.linspace(-105,105,30)); arc=np.array([[.082*np.sin(t),.090*np.cos(t)-.088,0] for t in a])@R.T+c; add('black_plastic',tube(arc,.0055,10)); add('leather_dark',tube(arc[8:22],.0095,10))
        for k in(-1,1): e=np.array([k*.083,-.128,0]); add('black_plastic',tube(np.array([[k*.079,-.112,0],[k*.083,-.128,0]])@R.T+c,.004,8)); q=R@e+c; ax=R@[k,0,0]; add('black_plastic',ellipsoid((0,0,0),(.016,.036,.028),20,12).xf(R,q+ax*.006)); add('leather_dark',ellipsoid((0,0,0),(.013,.038,.031),20,12).xf(R,q-ax*.010))
        add('metal_dark',hose([R@[-.083,-.150,.0]+c,R@[-.075,-.185,0]+c,R@[-.03,-.205,.01]+c],.0022,16,6)); add('rubber_black',hose([R@[.085,-.16,0]+c,R@[.09,-.30,.01]+c,R@[.05,-.45,.02]+c,R@[.10,-.60,.03]+c],.0028,40,6))
    p,n=on(2.47,y=.0,d=.004); b=p+np.array([.016,0,-.020]); add('black_plastic',bbox(b,(.020,.056,.010),bev=.002))
    for dy,mat,dx in((-.017,'ball_red',.004),(0,'ball_white',-.0045),(.017,'ball_red',.004)): add(mat,ellipsoid(b+[dx,dy,-.012],(.0052,)*3,16,10)); add('metal_dark',cyl(b+[dx,dy,-.008],b+[dx,dy,0],.0011,n=8))
    x,y=REAR-.40-.06,-.72; add('red_plastic',lathe((x,y,-.46),(x,y,-.04),[(0,0),(0,.045),(.01,.055),(.34,.055),(.385,.032),(.40,.016),(.42,.016),(.42,0)],36)); add('metal_dark',join([bbox((x,y,-.010),(.05,.022,.045),bev=.005),bbox((x-.035,y,.020),(.085,.016,.010),bev=.004),bbox((x+.048,y,-.21),(.012,.13,.025),bev=.003)])); add('rubber_black',hose([(x-.01,y+.02,-.015),(x-.02,y+.075,-.06),(x-.02,y+.075,-.24),(x-.02,y+.068,-.32)],.009,26,10)); add('white_paint',cyl((x,y,-.28),(x,y,-.14),.0556,cap=False))
def seats():
    """sidesticks (blue concertina boots), pedals and seats of the A350 deck, which Airbus took over from this one; fabric with light stripes"""
    a0,t0=furnish.add,furnish.tadd
    def stripes(m,k): a=np.argmax(np.abs(m.N[m.F].sum(1)),1); P=m.P[m.F].reshape(-1,3); N=m.N[m.F].reshape(-1,3); ax=np.repeat(a,3)[:,None]; return Mesh(P,N,np.arange(len(P)).reshape(-1,3),np.where(ax==0,P[:,[1,2]],np.where(ax==1,P[:,[2,0]],P[:,[1,0]]))*k)
    def add_(mat,m,node=None,parent=None):
        if node and node.startswith('Gaiter_'):
            sd=-1 if node.endswith('l') else 1; c=np.array([2.765,sd*.885,.1235]); L=[]
            for i in range(6): w=.150-.0165*i; z=.004+.0072*i; L+=[(w,z),(w+.002,z+.0030),(w-.004,z+.0060)]
            sec=[np.c_[np.asarray(rrect(0,0,w*1.06,w,.022+.002*i,n=6,ne=2)),np.full(len(rrect(0,0,w*1.06,w,.022+.002*i,n=6,ne=2)),z)]+c for i,(w,z) in enumerate(L)]; q=sweep(np.array(sec),None); a0('bellows',q if q.volume()>0 else q.flip(),node,parent); return
        a0(mat,m,node,parent)
    def tadd_(mat,m,scale=1.,node=None,parent=None):
        if mat in('fabric','sheepskin'): furnish_add(('stripe'),stripes(m,8.333),node,parent)
        else: t0({'trim_grey':'navy','floor_metal':'floor_studs'}.get(mat,mat),m,scale,node,parent)
    furnish_add=a0; furnish.add,furnish.tadd=add_,tadd_
    for sd,s in((-1,'l'),(1,'r')): furnish.sidestick(sd,s); furnish.pedals(sd,s); furnish.seat(sd,s)
    furnish.seat(1,'o',x0=4.06,y0=0.,full=False)
def build():
    lining(); windows(); glareshield(); surround(); tables(); pedestal_body(); floor(); seats(); rear_wall(); housing(); ceiling(); small()
    for sd,s in((-1,'l'),(1,'r')): side_console(sd,s)
