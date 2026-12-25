"""Cockpit shell: lining with the six window apertures (exactly the exterior panes), frames, glareshield, consoles, floor, rear wall."""
from ck import *
from layout import *
import fuselage as fu
from fuselage import F,Ux,xU,pane,side_poly,plan_poly,phi_at_z,phi_at_y,y_side,z_top,offset_uvphi
D=.10                                                                       # lining depth below the outer skin
def Lin(d): return lambda U,V: F(U,V)-fd_normal(F,U,V)*d
def ring3(q,ref=None):
    """3-D ring data: points, surface normal, in-surface outward direction"""
    P=F(q[:,0],q[:,1]); N=fd_normal(F,q[:,0],q[:,1]); T=np.roll(P,-1,0)-np.roll(P,1,0); W=unit(np.cross(T,N)); c=P.mean(0); W=W if ((P-c)*W).sum()>0 else -W; return P,N,W
def windows():
    """thick moulded frames: glass seat, inner reveal, rounded bead landing on the lining"""
    prof=[(.026,-.006),(.034,-.011),(.040,-.012),(.062,-.011),(.084,-.007),(.098,.000),(.108,.008),(.1145,.018),(.117,.028),(.1155,.037),(.110,.044),(.103,.049),(.092,.052)]
    for sd in(1,-1):
        for i in(1,2,3):
            q=pane(i)*[1,sd]; P,N,W=ring3(q); s=1. if i>1 else 1.
            G=np.stack([P-N*d+W*g for d,g in prof],1); m=grid(G,cu=True); c=P.mean(0)-N.mean(0)*.3; m=m if ((c-m.P)*m.N).sum()>0 else m.flip(); tadd('trim_frame',m,11.)
            G=np.stack([P-N*d+W*g for d,g in((.020,-.004),(.0262,-.0105),(.0345,-.0135))],1); m=grid(G,cu=True); m=m if ((c-m.P)*m.N).sum()>0 else m.flip(); add('rubber_black',m)   # seal
def posts(zlow=.562):
    """one-piece padded covers over the posts between neighbouring panes: bridge the crests of the two frame beads"""
    from scipy.spatial import cKDTree
    dens=lambda X,m=8: np.concatenate([X+(np.roll(X,-1,0)-X)*k/m for k in range(m)],1).reshape(-1,3)
    for sd in(1,-1):
        R=[ring3(pane(i)*[1,sd]) for i in(1,2,3)]; cr=[(dens(P-N*.1170+W*.029),unit(dens(N)),unit(dens(W))) for P,N,W in R]
        for a,b in((0,1),(1,2)):
            A,Na,Wa=cr[a]; B,Nb,Wb=cr[b]; dd,j=cKDTree(B).query(A); k=np.where((dd<.185)&(A[:,2]>(zlow if a==0 else 0)))[0]; k=k[np.argsort(k)]; g=np.where(np.diff(k)>3)[0]
            if len(g): k=np.r_[k[g[0]+1:],k[:g[0]+1]]
            k=k[::4]; jj=j[k].astype(float); up=np.unwrap(jj*2*np.pi/len(B))*len(B)/(2*np.pi); from scipy.ndimage import gaussian_filter1d as gf; up=gf(up,3.,mode='nearest'); up=np.minimum.accumulate(up) if up[-1]<up[0] else np.maximum.accumulate(up); ii=np.floor(up).astype(int); fr=(up-ii)[:,None]; at=lambda X: X[ii%len(B)]*(1-fr)+X[(ii+1)%len(B)]*fr
            a0,n0,w0,b0,n1,w1=A[k],Na[k],Wa[k],at(B),unit(at(Nb)),unit(at(Wb)); L=np.linalg.norm(b0-a0,axis=1); w=np.clip((.175-L)/.075,0,1); w=w*w*(3-2*w); rows=[]
            for t in np.linspace(0,1,15):
                h0,h1,h2,h3=2*t**3-3*t*t+1,t**3-2*t*t+t,-2*t**3+3*t*t,t**3-t*t; n=unit(n0*(1-t)+n1*t); p=a0*h0+w0*L[:,None]*.9*h1+b0*h2-w1*L[:,None]*.9*h3; rows.append(p-n*((.0035*np.sin(np.pi*t)+.0006)*w-(1-w)*.030)[:,None])
            m=grid(np.array(rows).transpose(1,0,2)); m=m if (m.N*np.concatenate([n0,n1]).mean(0)).sum(1).mean()<0 else m.flip(); tadd('trim_frame',m,11.)
def lining():
    us=Ux(np.linspace(1.78,REAR+.02,96)); lim=lambda x: phi_at_z(np.asarray(x,float),FLOOR-.05); vs=np.linspace(-128,128,170)
    holes=[Polygon(offset_uvphi(pane(i)*[1,sd],.046)) for sd in(1,-1) for i in(1,2,3)]
    xs=np.linspace(1.78,REAR+.02,60); lo=lim(xs); body=Polygon(np.r_[np.c_[Ux(xs),lo],np.c_[Ux(xs),-lo][::-1]])
    # colour zones: dark window belt, light ceiling, mid-grey side wall
    up=np.array([(2.86,None),(2.98,1.30),(3.12,1.285),(3.45,1.27),(3.70,1.17),(3.86,1.00),(3.92,.78)]); phu=[8. if z is None else float(phi_at_z(x,min(z,float(z_top(x))-.03))) for x,z in up]
    low=[(3.92,.20),(2.2,.20),(1.9,.2)]; phl=[float(phi_at_z(x,z)) for x,z in low]
    R=[(float(Ux(1.70)),0)]+[(float(Ux(2.84)),0)]+[(float(Ux(x)),p) for (x,_),p in zip(up,phu)]+[(float(Ux(x)),p) for (x,_),p in zip(low,phl)]+[(float(Ux(1.70)),phl[-1])]
    belt=Polygon(np.array(R)).union(Polygon(np.array(R)*[1,-1])).buffer(0); g=.0025; wall=body.difference(belt.buffer(g)); 
    top=Polygon([(us[0],-1)]+[(float(Ux(x)),float(phi_at_z(x,.70))) for x in np.linspace(2.3,REAR+.1,20)]+[(float(Ux(x)),-float(phi_at_z(x,.70))) for x in np.linspace(REAR+.1,2.3,20)])
    ov=np.array([(2.822,-.437),(3.566,-.437),(3.566,.437),(2.822,.437)]); ovh=Polygon(plan_poly(np.vstack([np.linspace(a,b,12)[:-1] for a,b in zip(ov,np.roll(ov,-1,0))]))); holes=holes+[ovh]                  # opening for the overhead panel housing
    for mat,reg,d in(('trim_frame',belt.intersection(body),D),('trim_light',wall.intersection(top),D),('trim_side',wall.difference(top.buffer(g)),D)):
        m=trim(Lin(d),us,vs,reg,holes,eps=1e-3).flip(); tadd(mat,m,11.)
    m=trim(Lin(D-.006),us[::3],vs[::3],body,holes,eps=1e-3).flip(); add('black_plastic',m)
    # frame joints across the ceiling panels
    for x in(3.75,4.12):
        pm=float(phi_at_z(x,1.27 if x<4 else .72)); ph=np.linspace(-pm,pm,70); P=F(np.full(70,Ux(x)),ph)-fd_normal(F,np.full(70,Ux(x)),ph)*(D+.001); tadd('trim_grey',sweep([np.array([p+np.array([dx,0,0])-unit(np.array([0,p[1],p[2]-.2]))*dz for dx,dz in((-.018,0),(-.013,.006),(.013,.006),(.018,0))]) for p in P],None,closed=False),11.)
def curve(P,n): P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; from scipy.interpolate import PchipInterpolator as PC; return PC(d,P)(np.linspace(0,d[-1],n))
LIP=[(2.418,0.,.662),(2.418,.30,.662),(2.4185,.47,.662),(2.4325,.60,.6605),(2.452,.755,.655),(2.476,.85,.636),(2.518,.950,.598),(2.585,1.045,.547),(2.675,1.140,.490),(2.77,1.222,.437)]
def glareshield():
    n=170; q=pane(1); P,N,W=ring3(q); xy=P[:,:2]; i0=np.argmin(((xy-[1.90,.09])**2).sum(1)); k=len(q)
    # forward edge: just below the windshield / lateral window sills on the lining
    j=[i for i in range(k) if (P[i,2]<.70 and W[i,2]<-.15 and P[i,1]>.10)]; j=sorted(j,key=lambda i:P[i,1]); B1=(P-N*.085+W*.040)[j]; q2=pane(2); P2,N2,W2=ring3(q2); j2=sorted([i for i in range(len(q2)) if W2[i,2]<-.5 and P2[i,0]>2.58],key=lambda i:P2[i,0]); B2=(P2-N2*.085+W2*.040)[j2]
    B=np.vstack([[B1[0][0]-.012,0,B1[0][2]],B1[::3],B2[::4]]); B=B[np.r_[True,np.linalg.norm(np.diff(B,axis=0),axis=1)>.012]]; e=np.argmin(np.abs(B[:,0]-2.86)); B=curve(B[:e+1],n); A=curve(LIP+[tuple(B[-1]+[-.004,-.004,.004])],n); lipP=A.copy(); globals().__setitem__('LIPC',lipP)
    s=np.linspace(0,1,34); T=[]
    for a,b in zip(A,B):
        d=b-a; L=np.hypot(d[0],d[1]); fw=np.r_[d[:2]/max(L,1e-6),0]; r=min(.014,L*.3)
        # lip nose (quarter round) then a gently crowned top surface down to the window sill
        nose=[a+fw*(r-r*np.sin(t))*1.+np.array([0,0,-r+r*np.sin(np.pi/2-t)*0-0]) for t in ()]
        pts=[a+fw*.055+[0,0,-.0145],a+fw*.012+[0,0,-.0145]]+[a+fw*(r-r*np.cos(t))+np.array([0,0,-r+r*np.sin(t)]) for t in np.linspace(-.9,np.pi/2,10)]+[a+fw*r+(b-a-fw*r)*t+np.array([0,0,1])*(np.sin(np.pi*t)*.010*min(1,L/.35)**2+.0*t) for t in s[1:]]; T.append(pts)
    G=np.array(T); full=np.concatenate([G[::-1]*[1,-1,1],G[1:]]); m=grid(full); m=m if m.N[len(m.N)//2][2]>0 or m.N[:,2].mean()>0 else m.flip(); tadd('glareshield',m,9.)
    # fascia behind/below the FCU (dark), underside back to the display row
    U_=np.linspace(-1.02,1.02,90); lip=lambda y: np.array([np.interp(abs(y),[p[1] for p in LIP],[p[0] for p in LIP]),y,np.interp(abs(y),[p[1] for p in LIP],[p[2] for p in LIP])])
    face=[]
    for y in U_: a=lip(y); hh=np.interp(abs(y),[0,.76,1.02],[.079,.076,.045]); face.append([a+[.002,0,-.012],a+[.0165,0,-hh],a+[.013,0,-hh-.006],a+[-.012,0,-hh-.0085],a+[-.10,0,-hh-.0085]])
    m=grid(np.array(face)); m=m if m.N[:,0].mean()>0 else m.flip(); tadd('soft_black',m,9.)
    # edge light strip under the lip that floods the main panel
    pts=[lip(y)+[-.018,0,-np.interp(abs(y),[0,.76,1.02],[.079,.076,.045])-.0095] for y in np.linspace(-.78,.78,60)]; sec=[np.array([p+[dx,0,dz] for dx,dz in((-.005,0),(-.004,-.002),(.004,-.002),(.005,0))]) for p in pts]; add('flood_light',sweep(sec,None,closed=False))
def panel_structure():
    """dark structure behind / between the panels so that no gap shows daylight"""
    # closing pieces between OIS panels and the side wall, with vent + speaker grille
    for sd in(-1,1):
        h=np.array([C(YAW),-sd*S(YAW),0]); u=np.array([sd*S(YAW),C(YAW),0])*sd; v=h*S(TILT)+np.array([0,0,-C(TILT)]); c=np.array([OIS_C[0],sd*OIS_C[1],OIS_C[2]]); e=c+u*.192-v*.131
        g=[]; 
        for t in np.linspace(0,1,14):
            y0=e+v*(-.03+.42*t); z=y0[2]; 
            # run along a widening arc to the lining
            row=[]; lx=lambda y,i: np.interp(y,LIPC[:,1],LIPC[:,i])
            for w in np.linspace(0,1,16): yt=.985+(1.285-.985)*w; xt=(1-w**.8)*2.470+w**.8*(lx(yt,0)-.004); zt=lx(yt,2)-.016-.012*(1-w); zz=zt+(.095-zt)*t; x=xt+(zt-zz)*np.tan(np.radians(TILT))*(1-.3*w); yl=float(y_side(x,zz))-D+.014; yy=.985+max(yl-.985,.02)*w; row.append([x,sd*yy,zz])
            g.append(row)
        m=grid(np.array(g)); m=m if (m.N[:,0].mean()>0) else m.flip(); tadd('trim_grey',m,11.)
        # grille and round air outlet
        G=np.array(g); mid=G[4,8]; nn=unit(np.cross(G[5,8]-G[3,8],G[4,10]-G[4,6])); nn=nn if nn[0]>0 else -nn; uu=unit(G[4,10]-G[4,6]); vv=np.cross(nn,uu); R=np.stack([uu,vv,nn],1)
        add('black_plastic',turned([(0,.0),(.040,0),(.040,.004),(.036,.0075),(.030,.0075),(.028,.003),(0,.003)],48).xf(R,mid+nn*.001)); 
        for a in(-.6,-.2,.2,.6): add('black_plastic',bbox((0,a*.028,.005),(.052*np.sqrt(1-a*a*.9),.0022,.006),bev=.0004).xf(rot(nn,18)@R,mid+nn*.001))
    # knee bolsters under the display row, bracket to the footwell
    for sd in(-1,1):
        P=[(2.402,.268),(2.424,.252),(2.424,.236),(2.40,.222),(2.20,.215)]; pr=curve([(a,0,b) for a,b in P],14); g=np.array([[[p[0]+(max(0,y-.66))**1.3*.42,sd*y,p[2]-(max(0,y-.70))*.05] for p in pr] for y in np.linspace(.315,1.08,26)]); m=grid(g); m=m if m.N[:,2].mean()<0 or True else m; s=(m.N[:,0].mean()); m=m if s>0 else m.flip(); tadd('trim_grey',m,11.)
        # stowed sliding table with finger grip
        c=np.array([2.452,sd*.53,.236]); add('table_top',prism(rounded_poly([(-.205,-.10),(.205,-.10),(.205,.012),(-.205,.012)],[.01,.01,.022,.022],n=8),-.009,.009,o=c,ex=(0,1,0),ey=(1,0,0),bev=.003)); add('black_plastic',bbox(c+[.010,0,-.0005],(.006,.11,.012),bev=.002)); add('metal',bbox(c+[-.06,sd*.20,-.014],(.12,.012,.010),bev=.002)); add('metal',bbox(c+[-.06,-sd*.20,-.014],(.12,.012,.010),bev=.002))
    # centre-lower panel side cheeks down to the pedestal and floor
    for sd in(-1,1):
        q=[(2.392,.270),(2.578,.100),(2.60,.09),(2.60,FLOOR),(2.30,FLOOR),(2.20,.0),(2.20,.268)]; m=prism(q,-.006,.006,o=(0,sd*.309,0),ex=(1,0,0),ey=(0,0,1),bev=.002); tadd('trim_grey',m,11.)
    # black back-box closing the view behind the instrument row
    add('black_plastic',join([bbox((2.17,0,.33),(.02,2.3,.38),bev=.001),bbox((2.27,0,.548),(.24,1.9,.004),bev=.0005)]))
    # footwell bulkhead
    tadd('soft_black',join([bbox((2.02,0,-.05),(.012,2.5,.70),rot((0,1,0),-12),bev=.001)]),8.)
def pedestal_body():
    x0,x1=2.585,2.585+.80*C(3); w=.262; top=lambda x: PED_O[2]-.0065-(x-PED_O[0])*np.tan(np.radians(3)); q=[(-w,FLOOR+.0),(-w-.004,FLOOR+.10),(-w,.0)]
    for sd in(-1,1): m=prism([(x0-.02,top(x0)+.004),(x1+.018,top(x1)+.004),(x1+.018,FLOOR),(x0-.02,FLOOR)],-.007,.007,o=(0,sd*(w+.006),0),ex=(1,0,0),ey=(0,0,1),bev=.004); tadd('trim_grey',m,11.); tadd('trim_grey',bbox((PED_O[0]+.40,sd*(w+.002),.077),(.80,.022,.012),rot((0,1,0),3),bev=.004),11.); tadd('floor_metal',bbox(((x0+x1)/2,sd*(w+.016),FLOOR+.055),(.79,.006,.10),bev=.002),8.)
    tadd('trim_grey',bbox((x1+.018,0,(top(x1)+FLOOR)/2+.002),(.014,2*w+.026,top(x1)-FLOOR),bev=.004),11.)
def side_console(sd,sx):
    """side console: sidestick shelf, tiller, stowage lids, oxygen mask box, legends"""
    y0=.795; X=np.linspace(2.50,3.66,30); top=lambda x: np.interp(x,[2.50,2.62,3.0,3.66],[.140,.128,.110,.092]); g=[]
    for x in X:
        yw=float(y_side(x,.10))-D+.02; h=top(x); r=.022; yi=y0+.012*np.interp(x,[2.5,3.66],[1,0]); p=[(yi+.035,FLOOR),(yi+.012,-.12),(yi,h-r-.01),(yi,h-r)]+[(yi+r-r*np.cos(t),h-r+r*np.sin(t)) for t in np.linspace(.2,np.pi/2,7)]+[(yi+.10,h),(yw,h+.002)]; g.append([[x,sd*a,b] for a,b in p])
    m=grid(np.array(g)); m=m if (m.N[:,2].mean()>0) else m.flip(); tadd('trim_grey',m,11.)
    e=[]; 
    for x,s in((X[-1],1),): L=np.array(g[-1]+[[x,g[-1][-1][1],FLOOR]]); c=cap_loop(L); c=c if c.N[:,0].mean()>0 else c.flip(); tadd('trim_grey',c,11.)
    L=np.array(g[0]+[[X[0],g[0][-1][1],FLOOR]]); c=cap_loop(L); c=c if c.N[:,0].mean()<0 else c.flip(); tadd('trim_grey',c,11.)
    # legend / control plate flush on the console top, outboard of the stick
    u=np.array([0,1.,0]); v=unit(np.array([1.,0,(top(3.40)-top(2.66))/.74])); w,h=300.,560.; o=np.array([2.69,(y0+.185) if sd>0 else -(y0+.185)-w/1000,top(2.69)+.0045]); p=Panel('side_'+sx,o,u,v,w,h,5.); p.c.clear(skia.Color(*rgb(PAN))); X_=(lambda a:a) if sd>0 else (lambda a:w-a)
    def mod(x,y,ww,hh,**k): p.rect(min(X_(x),X_(x+ww)),y,ww,hh,PAN,2); p.module(min(X_(x),X_(x+ww)),y,ww,hh,**k)
    mod(4,4,160,120); mod(4,128,160,150); mod(4,282,160,274); mod(168,4,128,274); mod(168,282,128,274)
    p.frame(min(X_(10),X_(158)),12,148,106,'LT'); 
    for i,(l,pr) in enumerate((('SIDE CONSOLE','light-console'),('CONSOLE/FLOOR','light-floor'),('MAP HOLDER','light-map'),('OIS','light-ois'))): p.pot(X_(46+(i%2)*76),42+(i//2)*50,14,f'controls/{pr}-{sx}',f'Knob_Sc_{pr}_{sx}',l,lo=None,hi=None,tip=l+' light')
    p.frame(min(X_(10),X_(158)),136,148,136,'OIS'); p.toggle(X_(46),196,f'controls/ois-ots-{sx}',f'Sw_OisOts_{sx}','DISPLAY',('AVNCS','OIS'),(0,1),tip='OIS avionics / laptop side',ts=2.2); p.rotary(X_(116),190,18,[(-60,'OFF',0),(0,'ON',1),(60,'RESET',2)],f'controls/ois-laptop-{sx}',f'Knob_Laptop_{sx}',tip='OIS laptop power',ts=2.2,title='LAPTOP'); p.korry(X_(82),250,None,'VIEW','INTERNAL',w=26,h=13,ls=2.2,prop=f'controls/ois-view-{sx}',name=f'Pb_OisView_{sx}',tip='OIS view: next page (folder, airport chart, approach chart)',act='inc')
    # tiller mounted on its own boss
    tx,ty=X_(228),96.; p.c.drawCircle(tx,ty,44,p.paint(0x2A3036)); p.arc(tx,ty,50,-75,75,LEG,.6); p.poly([(tx-34,ty-44),(tx-40,ty-36),(tx-30,ty-37)]); p.poly([(tx+34,ty-44),(tx+40,ty-36),(tx+30,ty-37)]); p.line([(tx,ty-47),(tx,ty-53)],LEG,.9); p.text(tx,ty-60,'STEERING',3.); nd='Tiller_'+sx
    p.put(turned([(0,0),(40,0),(40,4),(34,9),(20,12),(20,24),(0,24)],56),tx,ty,'black_plastic'); a=np.linspace(-150,150,60); ring=[]; 
    for t in a: q=np.radians(t); r=33.; cc=np.array([r*np.sin(q),r*np.cos(q),40-4*np.cos(q)]); d=np.array([np.sin(q),np.cos(q),0]); k=7.5*(1 if abs(t)<140 else np.sqrt(max(.05,1-((abs(t)-140)/11)**2))); ring.append(np.array([cc+d*k*np.cos(f)+np.array([0,0,1])*k*1.05*np.sin(f) for f in np.linspace(0,2*np.pi,18,endpoint=False)]))
    p.put(join([sweep(np.array(ring),None),turned([(0,20),(17,20),(17,30),(13,36),(0,38)],40),slab(12,40,28,38,4,2,cy=16)]),tx,ty,'lever_black',nd); p.put(turned([(0,37.5),(8,37.5),(8,40),(7,41),(0,41)],30),tx,ty,'red_plastic',f'Pb_PedalDisc_{sx}',parent=nd); ctl(f'Pb_PedalDisc_{sx}','controls/nws-pedal-disc','toggle','Rudder pedal steering disconnect'); anim(nd,'rotate',-p.n,p.P(tx,ty),'controls/tiller',factor=75.); ctl(nd,'controls/tiller','drag','Nose-wheel steering tiller',range=[-1,1])
    # cup holder, pen tray, stowage lids, oxygen mask stowage
    cx,cy=X_(232),220.; p.put(turned([(30.5,-8),(41,-8),(41,1.5),(39,3),(33,3),(31,1.5),(30.5,-8)],52),cx,cy,'black_plastic'); p.put(turned([(0,.2),(31,.2),(31,.3),(0,.3)],40),cx,cy,'black_plastic')
    bx=X_(232); p.rect(bx-56,294,112,130,0x7E1F1B if False else PAN,3); p.put(slab(112,130,0,7,6,1.6),bx,359,'panel_plain'); p.put(slab(2,122,7,7.4,.5,0),bx,359,'black_plastic'); 
    for s in(-1,1): p.put(slab(20,8,6.8,10,3,1),bx+s*20,359,'red_plastic')
    p.text(bx,434,'OXYGEN MASK',3.4); p.text(bx,442,'PRESS TO TEST AND RESET',2.); p.toggle(bx-28,476,f'controls/oxy-n100-{sx}',f'Sw_OxyN_{sx}',None,('100%','N'),(1,0),tip='Oxygen mask N / 100%',ts=2.4,sz=.8); p.put(turned([(0,0),(9,0),(9,4),(8,5),(0,5)],30),bx+26,476,'red_plastic'); p.put(join([slab(100,40,0,5,5,1.4)]),bx,526,'panel_plain'); p.put(slab(30,8,4.6,7.4,3,.8),bx,540,'black_plastic')
    for i,(x0_,x1_) in enumerate(((2.80,3.10),(3.115,3.36),(3.375,3.60))):                      # outboard stowage lids along the wall
        ya=y0+.505; q=[(x0_,ya),(x1_,ya),(x1_,float(y_side(x1_,.10))-D-.035),(x0_,float(y_side(x0_,.10))-D-.035)]
        if q[3][1]-ya>.05: r=rounded_poly([(a,sd*b) for a,b in q],.014,n=6); ang=np.degrees(np.arctan2(top(3.60)-top(2.80),.8)); m=prism(r,0,.0055,bev=.0018); m.P[:,2]+=np.interp(m.P[:,0],[2.5,2.62,3.0,3.66],[.140,.128,.110,.092]); tadd('trim_grey',m,11.); xm=(x0_+x1_)/2; add('black_plastic',bbox((xm,sd*(ya+.020),top(xm)+.0065),(.075,.016,.004),bev=.0015)); add('metal_dark',bbox((xm,sd*(ya+.020),top(xm)+.0085),(.050,.006,.002),bev=.0005))
    lx=X_(84); p.put(slab(146,186,0,8,8,2.),lx,384,'panel_plain'); p.put(slab(46,12,7.6,11.5,4,1.2),lx,466,'black_plastic'); p.put(slab(146,62,0,8,8,2.),lx,518,'panel_plain'); p.put(slab(46,12,7.6,11.5,4,1.2),lx,540,'black_plastic')
    return top
def floor():
    X=np.linspace(2.03,REAR,30); g=[]
    for x in X: w=float(y_side(x,FLOOR))-.05; g.append([[x,w*t,FLOOR] for t in np.linspace(-1,1,13)])
    m=grid(np.array(g)); m=m if m.N[:,2].mean()>0 else m.flip(); tadd('carpet',m,6.67)
    for sd in(-1,1): tadd('floor_studs',bbox((2.40,sd*.545,FLOOR+.004),(.62,.42,.008),bev=.002),12.5); 
    # seat rails
    for sd in(-1,1):
        for dy in(-.13,.13): add('metal_dark',bbox((3.32,sd*SEAT_Y+dy,FLOOR+.006),(1.05,.034,.012),bev=.003)); add('black_plastic',bbox((3.32,sd*SEAT_Y+dy,FLOOR+.0125),(1.05,.010,.002),bev=.0004))
def rear_wall():
    x=REAR; ph=np.radians(np.linspace(-128,128,90)); pg=[]
    for z in np.linspace(FLOOR,float(z_top(x))-D-.001,50): pg.append((float(y_side(x,z))-D+.035 if z<z_top(x)-D-.01 else .001,z))
    a=np.array(pg); poly=np.r_[a,(a*[-1,1])[::-1]]; dw,dz=.33,1.56; hole=rounded_poly([(-dw,FLOOR+.012),(dw,FLOOR+.012),(dw,dz),(-dw,dz)],[.004,.004,.05,.05],n=8)
    m=prism(poly,-.03,0.,o=(x,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0),holes=[hole]); m2=m.copy(); tadd('trim_light',m,11.)
    dr=prism(rounded_poly([(-dw+.004,FLOOR+.015),(dw-.004,FLOOR+.015),(dw-.004,dz-.004),(-dw+.004,dz-.004)],[.004,.004,.046,.046],n=8),-.034,-.004,o=(x,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0),bev=.004); tadd('trim_side',dr,11.); f=prism(rounded_poly([(-dw-.035,FLOOR),(dw+.035,FLOOR),(dw+.035,dz+.035),(-dw-.035,dz+.035)],[.004,.004,.07,.07],n=8),-.012,.012,o=(x,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0),bev=.005,holes=[hole]); tadd('trim_grey',f,11.)
    for (cy,cz,w,h) in((0,.95,.44,.72),(0,.12,.44,.56)): tadd('trim_grey',prism(rrect(cy,cz,w,h,.04),0,.004,o=(x-.003,0,0),ex=(0,1,0),ey=(0,0,1),ez=(-1,0,0),bev=.0015,holes=[rrect(cy,cz,w-.02,h-.02,.032)]),11.)
    add('black_plastic',bbox((x+.034,0,.6),(.004,2*(float(y_side(x,.1))-.10),2.0),bev=0)); add('metal',bbox((x-.012,.255,.42),(.016,.05,.16),bev=.004)); add('metal',cyl((x-.012,.255,.46),(x-.06,.255,.46),.010)); add('metal',beam((x-.06,.262,.46),(x-.06,.15,.46),.018,.018)); add('black_gloss',cyl((x-.0,0,1.22),(x-.010,0,1.22),.011))
    # wardrobe + equipment rack fronts beside the door
    for sd,(ya,yb) in((-1,(.40,1.60)),(1,(.40,1.60))):
        d=.42; w=yb-ya; zt=1.62; 
        for (a,b,z0,z1) in((ya,yb,FLOOR,.24),(ya,yb,.25,1.02),(ya,yb,1.03,zt)):
            yo=min(b,float(y_side(x-d,(z0+z1)/2))-D-.0); yo2=min(b,float(y_side(x-d,z1))-D-.0,float(y_side(x-d,z0))-D); yo2=max(yo2,a+.2); m=bbox((x-d/2,sd*(a+yo2)/2,(z0+z1)/2),(d,yo2-a,z1-z0-.006),bev=.006); tadd('trim_light',m,11.); add('black_plastic',bbox((x-d-.001,sd*(a+.05),(z0+z1)/2),(.006,.022,.09),bev=.002)); 
def ceiling():
    fa=Lin(D+.003); 
    def spot(x,y): ph=float(phi_at_y(x,abs(y)))*(1 if y>=0 else -1); U=np.array([float(Ux(x))]); N=fd_normal(F,U,np.array([ph]))[0]; P=F(U,np.array([ph]))[0]-N*D; e=unit(np.cross([1,0,0],N)); return P,-N,e
    def mount(m,x,y,mat,scale=None,h=0.):
        P,n,e=spot(x,y); R=np.stack([np.cross(e,n),e,n],1); R=R if np.linalg.det(R)>0 else R@np.diag([-1,1,1]); q=m.xf(R,P+n*h); (tadd(mat,q,scale) if scale else add(mat,q)); return P,n
    for sd in(-1,1):
        # flood/dome light panels, reading light, loudspeaker grille, gasper outlet
        mount(prism(rrect(0,0,.26,.10,.02),0,.010,bev=.004,holes=[rrect(0,0,.23,.07,.012)]),3.95,sd*.62,'trim_grey',11.); mount(prism(rrect(0,0,.232,.072,.012),0,.006),3.95,sd*.62,'dome_light')
        mount(prism(rrect(0,0,.17,.17,.02),0,.009,bev=.004),3.72,sd*.86,'grille',41.)
        mount(turned([(0,0),(.036,0),(.036,.006),(.031,.011),(.022,.012),(.020,.006),(0,.006)],40),3.42,sd*.66,'black_plastic'); mount(turned([(0,.005),(.011,.005),(.013,.014),(.009,.018),(0,.018)],24),3.42,sd*.66,'metal_dark')
        P,n=mount(turned([(0,0),(.026,0),(.026,.008),(.022,.012),(0,.012)],36),3.22,sd*.60,'black_plastic'); d=unit(np.array([2.75,sd*.56,.0])-P-n*.03); add('black_plastic',cyl(P+n*.014,P+n*.016+d*.045,.014,.019)); add('flood_light' if False else 'lens_reading',cyl(P+n*.016+d*.0452,P+n*.016+d*.0462,.0165))
    # emergency escape hatch
    f=Lin(D+.004); a,b=4.16,4.46; y=.27; q=plan_poly(rounded_poly([(a,-y),(b,-y),(b,y),(a,y)],.05,n=7)); us=np.linspace(float(Ux(a)),float(Ux(b)),8); vs=np.linspace(-14,14,14); tadd('trim_side',trim(f,us,vs,Polygon(q),eps=1e-3).flip(),11.)
    P=F(q[:,0],q[:,1])-fd_normal(F,q[:,0],q[:,1])*(D+.004); add('rubber_black',tube(np.vstack([P,P[:2]]),.004,8,cap=False)); mount(prism(rrect(0,0,.05,.14,.02),0,.010,bev=.004),4.31,0.,'black_plastic'); mount(bbox((0,0,.013),(.022,.10,.012),bev=.004),4.31,0.,'red_plastic')
def handles():
    """grab handles on the posts between windshield and lateral window; centre-post eye reference device and standby compass; sun visors"""
    for sd in(-1,1):
        a=np.array([2.36,sd*1.00,.60]); b=np.array([2.70,sd*.755,1.075]); 
        def ins(p,d=D+.0): 
            ph=np.degrees(np.arctan2(p[1],p[2]-fu.z_mid(p[0]))); U=np.array([float(Ux(p[0]))]); N=fd_normal(F,U,np.array([ph]))[0]; return F(U,np.array([ph]))[0]-N*d,N
        p0,n0=ins(a*.22+b*.78); p1,n1=ins(a*-.10+b*1.10); pts=[p0-n0*(-.004),p0-n0*.022,p0*.88+p1*.12-n0*.031,(p0+p1)/2-n0*.033,p0*.12+p1*.88-n1*.031,p1-n1*.022,p1-n1*(-.004)]; add('soft_black',hose(pts,.0078,34,16)); 
        for p,n in((p0,n0),(p1,n1)): add('black_plastic',cyl(p+n*.002,p-n*.009,.0155,.012))
        # roller sunshade cassette above the side windows
        P=[]; 
        for x in np.linspace(2.90,3.52,16): z=1.215-.02*((x-3.2)/.3)**2; ph=float(phi_at_z(x,z))*sd; U=np.array([float(Ux(x))]); N=fd_normal(F,U,np.array([ph]))[0]; P.append(F(U,np.array([ph]))[0]-N*(D+.014))
        tadd('trim_grey',tube(np.array(P),.017,18),11.); add('metal',tube(np.array(P)[1:-1]+np.array([0,-sd*.004,-.020]),.0035,10))
    # centre post: eye-reference indicator (three balls) and compass
    U=np.array([float(Ux(2.40))]); N=fd_normal(F,U,np.array([0.]))[0]; P=F(U,np.array([0.]))[0]-N*(D+.004); d=unit(np.array([1.,0,.0])); b=P+np.array([.012,0,-.022]); add('black_plastic',bbox(b,(.020,.052,.010),bev=.002)); 
    for i,(dy,mat,dx) in enumerate(((-.015,'ball_red',.004),(0,'ball_white',-.0045),(.015,'ball_red',.004))): add(mat,ellipsoid(b+[dx,dy,-.011],(.0048,)*3,16,10)); add('metal_dark',cyl(b+[dx,dy,-.007],b+[dx,dy,.0],.0011,n=8))
def compass():
    c=np.array([2.60,0.,1.105]); A=lambda mat,m,node=None: add(mat,m.xf(np.eye(3),c),node); A('black_plastic',join([prism(rrect(0,0,.070,.056,.010,n=6),-.031,.031,ex=(0,1,0),ey=(0,0,1),bev=.003,holes=[rrect(0,0,.052,.036,.005,n=6)]),prism(rrect(0,0,.060,.046,.006),-.031,-.027,ex=(0,1,0),ey=(0,0,1))])); A('black_plastic',bbox((-.004,0,.036),(.026,.030,.04),bev=.004)); A('black_plastic',prism(rrect(0,0,.058,.044,.008),0.,.006,o=(.030,0,-.001),ex=(0,1,0),ey=(0,0,1),bev=.0015,holes=[rrect(0,0,.048,.030,.004)]))
    # rotating card (cylinder) with N 3 6 E ... printed by the 'compass' texture
    th=np.linspace(0,2*np.pi,73); r=.0215; G=np.stack([np.stack([r*np.cos(th),r*np.sin(th),np.full(73,z)],-1) for z in(-.013,.013)],1); m=grid(G); m=m if (m.P*m.N*[1,1,0]).sum()>0 else m.flip(); v=(m.P[:,2]+.013)/.026; m.UV=np.c_[1-(np.arctan2(m.P[:,1],m.P[:,0])/(2*np.pi))%1,1-v]
    # seam-safe uv
    G2=np.stack([1-np.linspace(0,1,73),np.zeros(73)],-1); m=Mesh(G,np.stack([np.stack([np.cos(th),np.sin(th),0*th],-1)]*2,1),grid_faces(73,2),np.stack([np.stack([np.linspace(0,1,73),np.full(73,1.)],-1),np.stack([np.linspace(0,1,73),np.zeros(73)],-1)],1)).fix(); A('compass_card',m.xf(np.eye(3),(.0,0,-.001)),'CompassCard'); anim('CompassCard','rotate',(0,0,1),c,'att/hdg-mag-deg',factor=1.); A('needle_white',bbox((.0265,0,-.001),(.0006,.0008,.030),bev=0)); A('glass_instrument',bbox((.0335,0,-.001),(.0008,.048,.030),bev=0))
def details():
    """windshield sun visors, sill defog grilles, headsets, fire extinguisher, document pockets"""
    def on(x,y=None,z=None,sd=1,d=D):
        ph=float(phi_at_y(x,abs(y)))*np.sign(y) if y is not None else float(phi_at_z(x,z))*sd; U=np.array([float(Ux(x))]); N=fd_normal(F,U,np.array([ph]))[0]; return F(U,np.array([ph]))[0]-N*d,N
    for sd in(-1,1):
        # stowed sun visor following the upper edge of the windshield
        P=[on(2.52+.19*t,y=sd*(.17+.42*t))for t in np.linspace(0,1,14)]; G=[]
        for (p,n) in P: tt=unit(P[-1][0]-P[0][0]); up=np.cross(tt,n); up=up if up[0]>0 else -up; G.append((p-n*.018,n,up))
        for h0,h1,mat,th in((.052,.150,'visor',.0035),(.040,.056,'black_plastic',.009)):
            sec=[np.array([p+u*h0-n*th/2,p+u*h1-n*th/2,p+u*h1+n*th/2,p+u*h0+n*th/2]) for p,n,u in G]; m=sweep(np.array(sec),None); m=m if m.volume()>0 else m.flip(); add(mat,m)
        for i in(1,-2): p,n,u=G[i]; add('metal_dark',cyl(p+u*.048+n*.016,p+u*.048-n*.006,.008))
        # defog outlet along the lateral window sill
        q=[on(x,z=float(np.interp(x,[2.66,3.10],[.400,.262])),sd=sd,d=D+.0015) for x in np.linspace(2.70,3.06,24)]; 
        for off in(-.007,0,.007): add('black_gloss' if False else 'black_plastic',tube(np.array([p+np.array([0,0,off]) for p,n in q]),.0019,8))
        # side wall document pocket
        q=[on(x,z=.20,sd=sd,d=D+.006)[0] for x in np.linspace(3.12,3.52,16)]; sec=[np.array([p+[0,-sd*a,b] for a,b in((-.02,-.085),(.030,-.075),(.040,.040),(.036,.044),(.030,.040),(.020,-.060),(-.02,-.068))]) for p in q]; m=sweep(np.array(sec),None); m=m if m.volume()>0 else m.flip(); tadd('trim_side',m,11.)
        # headset on its hook on the aft post
        p,n=on(3.80,z=.92,sd=sd,d=D); R=np.stack([[1,0,0],np.cross(-n,[1,0,0]),-n],1); R[:,1]=unit(R[:,1]); R[:,1:2]*=np.sign(R[2,1]); c=p-n*.045; add('black_plastic',cyl(p,p-n*.05,.008)); add('black_plastic',cyl(p-n*.045+[0,0,.0],p-n*.052,.014))
        a=np.radians(np.linspace(-105,105,30)); arc=np.array([[.082*np.sin(t),.090*np.cos(t)-.088,0] for t in a])@R.T+c; add('black_plastic',tube(arc,.0055,10)); add('leather_dark',tube(arc[8:22]+0*n,.0095,10))
        for s in(-1,1): e=np.array([s*.083,-.128,0]); q0=(np.array([[s*.079,-.112,0],[s*.083,-.128,0]])@R.T)+c; add('black_plastic',tube(q0,.004,8)); ax=R@[s,0,0]; k=R@e+c; add('black_plastic',ellipsoid((0,0,0),(.016,.036,.028),20,12).xf(R,k+ax*.006)); add('leather_dark',ellipsoid((0,0,0),(.013,.038,.031),20,12).xf(R,k-ax*.010))
        add('metal_dark',hose([R@[-.083,-.150,.0]+c,R@[-.075,-.185,-.0]+c,R@[-.03,-.205,.01]+c],.0022,16,6)); add('black_plastic',ellipsoid(R@[-.022,-.206,.012]+c,(.010,.008,.008),12,8)); add('rubber_black',hose([R@[.085,-.16,0]+c,R@[.09,-.30,-.01]+c,R@[.05,-.45,-.02]+c,R@[.10,-.60,-.03]+c],.0028,40,6))
    # portable extinguisher and crash axe on the rear wall furniture
    x=REAR-.42-.055; y=-.60; add('red_plastic',lathe((x,y,-.30),(x,y,.12),[(0,0),(0,.045),(.01,.055),(.34,.055),(.385,.032),(.40,.016),(.42,.016),(.42,0)],36)); add('metal_dark',join([bbox((x,y,.150),(.05,.022,.045),bev=.005),bbox((x-.035,y,.180),(.085,.016,.010),bev=.004),bbox((x+.048,y,-.05),(.012,.13,.025),bev=.003),bbox((x+.048,y,-.22),(.012,.13,.025),bev=.003)])); add('rubber_black',hose([(x-.01,y+.02,.145),(x-.02,y+.075,.10),(x-.02,y+.075,-.08),(x-.02,y+.068,-.16)],.009,26,10)); add('white_paint',cyl((x,y,-.12),(x,y,.02),.0556,cap=False))
def build():
    lining(); windows(); posts(); glareshield(); details(); panel_structure(); pedestal_body(); floor(); rear_wall(); ceiling(); handles(); compass()
    for sd,sx in((-1,'l'),(1,'r')): side_console(sd,sx)
