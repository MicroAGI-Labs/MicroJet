"""Landing gear of the 737: main legs that fold inboard into open wells (the outer wheel with its hub cap closes the opening), doors carried by the leg, folding side strut, damper on the torsion links; nose gear that folds
forward behind two doors, which stay open with the gear down.   Rest pose = gear down, struts fully extended.  Axles, tyres, track: airport manual; hinge points: GEAR in the type file."""
import numpy as np
from geom import *; import fuselage as fus, wing as W, ty
from fuselage import F,fuse_uv_x,xU
from gearlib import *
_n,_m=ty.FDM['nose'],ty.FDM['main']; NA,MA=np.array(_n['axle_extended'],float),np.array(_m['axle_extended'],float); GM,GN=ty.GEAR['main'],ty.GEAR['nose']; NT_,MT=np.array(GN['hinge'],float),np.array(GM['hinge'],float)
X,Y,Z=np.eye(3)
def fold():
    """main gear: the one turn that takes leg and axle from down to up -> axis, angle (deg)"""
    d=MA-MT; L=np.linalg.norm(d); a=d/L; t=np.radians(GM['tilt']); bx=(GM['up'][0]-MT[0])/L; c=np.sqrt(1-bx*bx); b=np.array([bx,-c*np.cos(t),-c*np.sin(t)]); n=np.array([0,np.sin(t),-np.cos(t)]); R=np.stack([b,n,np.cross(b,n)],1)@np.stack([a,Y,np.cross(a,Y)],1).T
    w=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]]); an=np.degrees(np.arctan2(np.linalg.norm(w),np.trace(R)-1)); return unit(w),float(an)
AXM,ANG=fold(); UP=rot(AXM,ANG); AXU=MT+UP@(MA-MT)                                    # AXU: middle of the axle when it is up
def build_main(sc,sd):
    S='R' if sd>0 else 'L'; R=Rig(sd); G='gear/'+('right' if sd>0 else 'left')+'/'; T,A=MT,MA; a=unit(A-T); L=np.linalg.norm(A-T); wy=_m['twin_spacing']/2; n=nq(44); f=np.cross(Y,a); f=f if f[0]>0 else -f            # a: down the leg, f: aft, square to it
    def add(node,mat,*ms,parent=None): m=join(ms); sc.add(node,mat,m if sd>0 else m.mirror(),parent=parent)
    leg,pis='MainGearLeg'+S,'MainGearPiston'+S; c=lambda s,df=0.,dy=0.: T+a*s+f*df+Y*dy; Lt=lambda pr,nn=n: revolve(np.array(pr,float),nn,T,a,crease=28)                                                                # c: point s metres down the leg
    R.rot(leg,AXM,T,G+'pos',table=[[0,round(ANG,3)],[1,0]]); R.move(pis,-a,G+'compression-m',factor=1.,offset=0.); se=.62*L
    # outer cylinder with collars, cross tube on the trunnion line, drag brace to the front trunnion
    add(leg,'gear_paint',Lt([(-.09,0),(-.09,.075),(-.05,.105),(.04,.112),(.16,.098),(.52,.096),(.56,.108),(.66,.108),(.70,.098),(se-.16,.098),(se-.12,.112),(se-.02,.112),(se,.104),(se,.082)]),*[Lt([(s-.012,.097),(s-.010,.105),(s+.010,.105),(s+.012,.097)]) for s in (.30,.44,.84,.98)],parent='Wing'+S)
    h0,h1=T-X*.235,T+X*.375; add(leg,'gear_paint',revolve(np.array([(-.235,.0),(-.235,.052),(-.16,.056),(-.14,.075),(-.02,.092),(.10,.092),(.26,.070),(.34,.056),(.375,.052),(.375,0)]),nq(32),T,X,crease=28)); add(leg,'steel',cyl(h0-X*.035,h0+X*.03,.036,n=22),cyl(h1-X*.03,h1+X*.035,.036,n=22))
    add(leg,'gear_paint',beam(c(.66,-.085),h0+[.05,0,-.03],.055,.085,up=Y,bev=.014),beam(c(.40,.055),h1+[-.085,0,-.03],.05,.060,up=Y,bev=.014),lug(c(.62,-.10),Y,.06,.10)); add('Wing'+S,'primer_bay',*[bbox(p+[s*.055,0,.05],(.05,.20,.26)) for p,s in ((h0,-1),(h1,1))])
    # piston, axle beam, jacking point
    add(pis,'chrome_oleo',Lt([(L-.13,.072),(se-.55,.072)],nq(44)),parent=leg); add(pis,'rubber_seal',Lt([(se+.012,.073),(se+.010,.090),(se-.004,.090)],nq(32))); add(pis,'gear_paint',Lt([(L+.085,0),(L+.085,.055),(L+.06,.088),(L-.05,.098),(L-.12,.094),(L-.16,.080),(L-.165,.072)]),revolve(np.array([(-.235,.060),(-.22,.082),(-.10,.094),(.10,.094),(.22,.082),(.235,.060)]),nq(32),A,Y,crease=30)); add(pis,'steel',cyl(A-Y*(wy+.10),A+Y*(wy+.10),.046,n=26),cyl(A+a*.085,A+a*.125,.030,.020,n=18))
    # torsion links behind the leg, damper at their apex
    sa,sb=se-.07,L-.05; TA,TB=c(sa,.146),c(sb,.146); add(leg,'gear_paint',*[prism([(.05,-.055),(.165,-.045),(.198,0),(.165,.045),(.05,.055)],-.018,.018,o=c(sa,0,s*.095),ex=f,ey=-a,ez=Y,bev=.005) for s in (1,-1)]); add(pis,'gear_paint',*[prism([(.05,-.050),(.165,-.040),(.195,0),(.165,.040),(.05,.050)],-.018,.018,o=c(sb,0,s*.088),ex=f,ey=-a,ez=Y,bev=.005) for s in (1,-1)])
    tu,tl='MainTorqueUpper'+S,'MainTorqueLower'+S; ll=.5*(sb-sa)*1.014; K=torque(R,tu,tl,TA,TB,ll,f,G+'compression-m',.40,0.,None,-a); p,q=tlink(TA,K,.115,.045,.026,.030); add(tu,'gear_paint',*p,parent=leg); add(tu,'steel',*q); p,q=tlink(TB,K,.108,.045,.026,.030); add(tl,'gear_paint',*p,parent=pis); add(tl,'steel',*q); add(tu,'gear_dark',cyl(K+Y*.05,K+Y*.19,.040,n=22),cyl(K+Y*.19,K+Y*.215,.028,n=18)); add(tu,'steel',bolt(K+Y*.215,Y,.014,.012))
    # wheels (never mirrored: the lettering on the side walls stays readable) and brakes
    wh=wheel_of('M',_m['tyre_radius'],_m['tyre_w'],_m['rim']); wc=wheel_of('M',_m['tyre_radius'],_m['tyre_w'],_m['rim'],True); bk=brake_of(_m['rim'],_m['tyre_w'])
    for q in (1,-1):
        M=np.eye(3) if q>0 else rot(Z,180); [add(pis,k,m.xf(M,A+Y*q*wy)) for k,m in bk.items()]; ax=A+Y*q*(wy-.24); add(pis,'hose_black',hose([ax+[-.05,0,.12],ax+[-.11,-q*.05,.20],c(L-.28,-.11,q*.06),c(L-.42,-.105,q*.05)],.008,nq(22)),hose([ax+[-.02,0,.13],ax+[-.08,-q*.05,.22],c(L-.27,-.095,q*.085),c(L-.42,-.09,q*.07)],.006,nq(22))); add(pis,'gear_paint',beam(ax+[.02,0,-.11],c(L-.02,.06,q*.10),.03,.05,up=X))
    for i,q in ((1,1),(2,-1)):                                                # 1 outboard (hub cap), 2 inboard
        p=(A+Y*q*wy)*[1,sd,1]; o=q*sd; nd=f'MainWheel{S}{i}'; [sc.add(nd,k,m.xf(np.eye(3) if o>0 else rot(Z,180),p),parent=pis) for k,m in (wc if q>0 else wh).items()]; R.A.append(dict(node=nd,type='spin',axis=[0,-1,0],pivot=g3(p),prop=G+'wheel-angle-deg',factor=1.))
    # side strut in two halves, lock strut with springs, retraction actuator
    ks=np.linspace(0,1,25); LR=[(rot(AXM,ANG*(1-k)),T) for k in ks]; LF=c(.92,0.,-.165); add(leg,'gear_paint',*[prism([(-.075,-.05),(.075,-.05),(.035,.15),(0,.175),(-.035,.15)],-.022,.022,o=c(.92+s*.045,0,-.04),ex=f,ey=-Y,ez=a,bev=.006) for s in (1,-1)]); U=np.array(GM.get('strut',(19.42,1.93,-.98))); D=np.linalg.norm(LF-U); bend=np.array(GM.get('bend',(0,-.55,.83)))
    nu,nl='MainStayUpper'+S,'MainStayLower'+S; K,hx,Ks,Ru=folding(R,nu,nl,U,LF,.50,bend,LR,ks,G+'pos',sag=.025); p,q=stay(U,K,hx,.080,.095,.055); add(nu,'gear_paint',*p,parent='Fuselage'); add(nu,'steel',*q); p,q=stay(K,LF,hx,.068,.085,.050); add(nl,'gear_paint',*p,parent=leg); add(nl,'steel',*q); add('Fuselage','primer_bay',bbox(U+[0,-.09,.02],(.26,.05,.22)))
    lk=c(.34,0.,-.13); k0=K+unit(bend-(bend@unit(LF-U))*unit(LF-U))*.055; bd=np.array([0,-.2,1.]); d=lk-k0; b_=unit(bd-(bd@unit(d))*unit(d)); m0=k0+d*.45+b_*.010; l1,l2=np.linalg.norm(m0-k0),np.linalg.norm(lk-m0); _,h0_=link2(k0,lk,l1,l2,bd); ua=[];ub=[]
    for (M,T_),Ru_ in zip(LR,Ru): p0=U+Ru_@(k0-U); q0=T_+M@(lk-T_); DD=np.linalg.norm(q0-p0); kn,hh=link2(p0,q0,max(l1,DD-l2+1e-4) if DD>l1+l2 else l1,l2,bd); ua.append(Ru_.T@fr(kn-p0,hh)@fr(m0-k0,h0_).T); ub.append(M.T@fr(q0-kn,hh)@fr(lk-m0,h0_).T)
    nA,nB='MainLockA'+S,'MainLockB'+S; R.pose(nA,k0,ks,np.array(ua),G+'pos'); R.pose(nB,lk,ks,np.array(ub),G+'pos'); p,q=stay(k0,m0,h0_,.035,.045,.028); add(nA,'gear_dark',*p,parent=nu); add(nA,'steel',*q); p,q=stay(m0,lk,h0_,.032,.042,.028); add(nB,'gear_dark',*p,parent=leg); add(nB,'steel',*q,helix(m0+unit(lk-m0)*.05+f*.05,lk-unit(lk-m0)*.05+f*.05,.014,.0035,16)); add(leg,'gear_paint',lug(lk,h0_,.034,.06)); add(nu,'gear_paint',beam(K,k0,.035,.05,up=hx))
    pr=T+a*.30-Y*.10+f*.13; aw=np.array(GM.get('ram',(19.66,1.95,-.93))); add(leg,'gear_paint',beam(c(.30,.05,-.03),pr,.05,.08,up=a,bev=.012),lug(pr,X,.045,.06)); pp=[T_+M@(pr-T_) for M,T_ in LR]; d=unit(pr-aw); LL=np.linalg.norm(pr-aw); na,nr='MainRetractActuator'+S,'MainRetractRod'+S; R.pose(na,aw,ks,np.array([fr(q-aw,X)@fr(pr-aw,X).T for q in pp]),G+'pos'); R.move(nr,d,G+'pos',table=[[round(float(k),4),round(float(np.linalg.norm(q-aw)-LL),4)] for k,q in zip(ks,pp)])
    lmin=min(np.linalg.norm(q-aw) for q in pp); add(na,'gear_paint',cyl(aw,aw+d*lmin*.80,.046,n=22),lug(aw,X,.05,.07),parent='Fuselage'); add(nr,'chrome_oleo',cyl(aw+d*(LL-lmin*.95),pr,.022,n=16),parent=na); add(nr,'steel',lug(pr,X,.036,.045)); add('Fuselage','primer_bay',bbox(aw+[0,-.03,.07],(.16,.12,.05)))
    # lines, boxes, downlock sensor
    for i,(df,dy) in enumerate(((.06,.090),(.085,.065),(-.07,.085),(-.09,.055))): add(leg,'hose_black' if i%2 else 'steel',hose([c(.02,df*.8,dy*.8),c(.25,df,dy),c(.60,df*1.12,dy*1.12),c(se-.18,df,dy),c(se-.05,df*1.25,dy*1.25)],.0065 if i%2 else .0045,nq(34)))
    add(leg,'gear_dark',bbox(c(.50,-.02,-.125),(.10,.05,.15)),bbox(c(.80,.12,-.03),(.05,.08,.10)))
    # doors on the leg: the pieces of belly, body side and wing skin that cover the slot, swung down with the leg
    Dn=lambda m: m.xf(UP.T,T-UP.T@T); us,vs=fus.skin_grid(); w=fus.well(-.006,'slot'); w=max(w.geoms,key=lambda g_: g_.area) if w.geom_type=='MultiPolygon' else w; w=w.difference(fus.well(.012,'wheel')); w=max(w.geoms,key=lambda g_: g_.area) if w.geom_type=='MultiPolygon' else w; b=w.bounds
    o,i=fus.panel(F,w,np.linspace(b[0],b[2],nq(14)),np.linspace(b[1],b[3],nq(30)),.022,lambda U_,p_: fuse_uv_x(xU(U_),p_)); m1=[(k,Dn(m)) for k,m in zip(('paint_fuselage','primer_bay','rubber_seal'),(o,*seal(i,o)))]; dn='MainGearDoorLeg'+S; m1.append(('rubber_seal',Dn(fus.wheel_lip(True)))); m1+=[(k,Dn(m)) for k,m in zip(('paint_wing2','steel'),fus.lip_frame(True))]
    for k,m in m1: sc.add(dn,k,m if sd>0 else mirror_uv(m),parent=leg)
    Lw=W.L; sl=W.gear_slot(); yo=ty.GSLOT[2]; sy=lambda y: float(Lw.s_of(np.array([y]),Lw.t_of(np.array([.5*sum(ty.GSLOT[:2])]),np.array([y]),False))[0]); ys=sy(GM.get('split',2.50)); sg=lambda g: (lambda q: Polygon(np.c_[Lw.s_of(q[:,1],t_:=Lw.t_of(q[:,0],q[:,1],False)),t_]).buffer(0))(W.gear_slot(g)); pg=lambda y0,y1,g: sg(g).intersection(sbox(y0,-1,y1,0)); uvw=lambda S_,t: Lw.uv(Lw.yst(S_,t),t)
    def pan(q,th=.022):
        b=q.bounds; o=trim(Lw.W,np.linspace(b[0],b[2],nq(20)),np.linspace(b[1],b[3],nq(16)),q,uvfn=uvw); o=o if o.N[:,2].mean()<0 else o.flip(); i=o.copy(); i.P=o.P-o.N*th; r=ring_uv(q)[0]; P=Lw.W(r[:,0],r[:,1]); N=fd_normal(Lw.W,r[:,0],r[:,1]); N=N if N[:,2].mean()<0 else -N; g_=np.stack([P,P-N*th],1); e=grid(g_,cu=True); c_=g_.mean((0,1)); e=e if ((e.P-c_)*e.N).sum(1).mean()>0 else e.flip(); return o,join([i.flip(),e])
    o,i=pan(pg(sy(float(fus.y_side(19.5,-1.30))-.03),ys-.003,.007)); add(dn,'paint_wing',Dn(o)); i,e_=seal(i,o); add(dn,'primer_bay',Dn(i)); add(dn,'rubber_seal',Dn(e_))
    ho='MainGearHingedDoor'+S; o,i=pan(pg(ys+.003,yo+1,.007)); add(ho,'paint_wing',o,parent='Wing'+S); i,e_=seal(i,o); add(ho,'primer_bay',i); add(ho,'rubber_seal',e_); hA=Lw.pt(np.array([ty.GSLOT[0]+.10,ty.GSLOT[1]-.10]),np.array([yo-.03,yo-.03]),0.)+[0,0,.02]; R.rot(ho,unit(hA[1]-hA[0]),hA[0],G+'pos',table=[[0,0],[.12,30],[.4,74],[1,78]])
    # dark seal strips 26 mm behind the gaps round the leg doors
    r1=fus.well(.004,'slot').difference(fus.well(-.034,'slot')).difference(fus.well(.05,'wheel'))
    for g_ in getattr(r1,'geoms',[r1]):
        if g_.area<1e-6: continue
        b=g_.bounds; o,_=fus.panel(F,g_,np.linspace(b[0],b[2],nq(8)),np.linspace(b[1],b[3],nq(30)),.022,lambda U_,p_: fuse_uv_x(xU(U_),p_)); o.P=o.P-o.N*.027; add('Fuselage','rubber_seal',o)
    r2=sg(-.002).difference(sg(.034)).intersection(sbox(sy(float(fus.y_side(19.5,-1.30))),-1,9,0))
    for g_ in getattr(r2,'geoms',[r2]):
        if g_.area<1e-6: continue
        b=g_.bounds; o=trim(Lw.W,np.linspace(b[0],b[2],nq(20)),np.linspace(b[1],b[3],nq(16)),g_,uvfn=uvw); o=o if o.N[:,2].mean()<0 else o.flip(); o.P=o.P-o.N*.027; add('Wing'+S,'rubber_seal',o)
    dl=lambda p_: T+UP.T@(np.asarray(p_,float)-T)
    for (x,y),lz in zip(((ty.GSLOT[0]+.075,1.95),(ty.GSLOT[1]-.075,1.95),(ty.GSLOT[0]+.075,2.40),(ty.GSLOT[1]-.075,2.40)),(.98,.98,.52,.52)): P=dl((x,y,min(float(Lw.zq(max(y,ty.ROOT),x,0.)),skin(x,y) if y<1.9 else 9)+.035)); add(leg,'gear_paint',cyl(P,c(lz,(.07 if x>19.4 else -.07),.05),.012,n=10),bbox(P,(.07,.02,.07),bev=.004))
    bays(sc,sd,add); return R.A
def mirror_uv(m):
    """mirror image of a piece of the body skin with the texture of the other side"""
    o=m.mirror(); o.UV=fuse_uv_x(o.P[:,0],np.degrees(np.arctan2(o.P[:,1],o.P[:,2]-fus.z_mid(o.P[:,0])))) if 0 else np.c_[m.UV[:,0],_vm(m.UV[:,1])]; return o
def _vm(v):
    """v of a body point -> v of its mirror image: the two texture strips have the crown line in their middle"""
    c=np.where(v>.5,.75,.25); return 2*c-v
def seal(i,o):
    """inner side of a door -> (inner skin, its narrow edges): the edges get the dark rubber seal"""
    from scipy.spatial import cKDTree
    t=i.P[i.F]; n=unit(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])+1e-15); e=np.abs((n*o.N[cKDTree(o.P).query(t.mean(1))[1]]).sum(1))<.6
    def part(k): u,f=np.unique(i.F[k],return_inverse=True); return Mesh(i.P[u],i.N[u],f.reshape(-1,3),i.UV[u])
    return part(~e),part(e)
def bays(sc,sd,add):
    """wheel well: ceiling, walls, ribs, keel beam, tunnel of the leg into the wing root, reservoirs and lines"""
    x0,x1,zr,yi=ty.WELL['bay'] if 'bay' in ty.WELL else (18.70,20.25,-.62,.30); yk,yw,zk=.060,.04,-1.30; s0,s1=ty.WELL['slot']; t0,t1=s0-.02,s1+.17; yo=ty.GSLOT[2]; Lw=W.L; yb=lambda z: fus.y_side(.5*(x0+x1),np.asarray(z,float))-.05; bm=.5*(x0+x1); o=[]
    def q4(P,out,nu=2,nv=2): P=np.asarray(P,float); u=np.linspace(0,1,nu)[:,None,None]; v=np.linspace(0,1,nv)[None,:,None]; m=grid((1-u)*(1-v)*P[0]+u*(1-v)*P[1]+u*v*P[2]+(1-u)*v*P[3]); return m if (m.N.mean(0)@np.asarray(out,float))>0 else m.flip()
    ye=1.70; o+=[q4([(x0,0,zr),(x1,0,zr),(x1,ye,zr),(x0,ye,zr)],(0,0,-1)),q4([(x0,yk,skin(bm,yk,.02)),(x1,yk,skin(bm,yk,.02)),(x1,yw,zk),(x0,yw,zk)],(0,1,0)),q4([(x0,yw,zk),(x1,yw,zk),(x1,yw,zr),(x0,yw,zr)],(0,1,0))]
    for x,s in ((x0,1),(x1,-1)):                                              # front and rear wall stand on the belly
        y=np.linspace(yw,ye,16); m=grid(np.array([[(x,v,skin(x,v,.02)),(x,v,zr)] for v in y])); o.append(m if m.N[:,0].mean()*s>0 else m.flip())
    zt=-1.02                                                                 # outer wall: beside the leg tunnel down to the belly, above it only the upper part
    for a,b,lo in ((x0,t0,None),(s1+.02,x1,None),(t0,s1+.02,-.86)): o.append(q4([(a,ye,lo if lo else skin(.5*(a+b),ye,.02)),(b,ye,lo if lo else skin(.5*(a+b),ye,.02)),(b,ye,zr),(a,ye,zr)],(0,-1,0)))
    zu=lambda x,y: np.minimum(Lw.zq(np.maximum(y,ty.ROOT+.05),x,1.)-.07,-.80); zl=lambda x,y: max(float(Lw.zq(max(y,ty.ROOT),x,0.))+.012,-9) if y>1.857 else skin(x,y,.02)
    yw_=np.linspace(1.98,yo+.02,10); ys=np.r_[np.linspace(ye,1.855,4),1.862,1.92,yw_]; xs=np.linspace(t0,t1,8); m=grid(np.array([[(x,y,float(zu(x,y))) for y in ys] for x in xs])); o.append(m if m.N[:,2].mean()<0 else m.flip())
    m=grid(np.array([[(x,y,zl(x,y)+.06) for y in yw_] for x in (s1+.004,t1)])); o.append(m if m.N[:,2].mean()>0 else m.flip())                       # floor beside the slot in the wing: room for the rear trunnion
    for x,s,yy in ((t0,1,ys),(s1+.02,-1,ys[ys<1.99]),(t1,-1,yw_)): m=grid(np.array([[(x,y,zl(x,y)),(x,y,float(zu(x,y)))] for y in yy])); o.append(m if m.N[:,0].mean()*s>0 else m.flip())
    o.append(q4([(s1+.02,yw_[0],zl(s1+.02,yw_[0])),(t1,yw_[0],zl(t1,yw_[0])),(t1,yw_[0],-.80),(s1+.02,yw_[0],-.80)],(0,1,0)))
    m=grid(np.array([[(x,yo+.02,zl(x,yo)),(x,yo+.02,float(zu(x,yo)))] for x in xs])); o.append(m if m.N[:,1].mean()<0 else m.flip())
    o+=[bbox((x,(yi+ye)/2,zr-.03),(.025,ye-yi-.04,.06)) for x in np.linspace(x0+.12,x1-.12,8)]+[bbox((bm,y,zr-.025),(x1-x0-.05,.022,.05)) for y in (yi+.30,ye-.25)]+[beam((x,yk-.015,skin(bm,yk,.03)),(x,yw+.005,zk),.03,.03,up=X) for x in np.linspace(x0+.15,x1-.15,6)]+[bbox((x+s*.02,y,-1.25),(.04,.03,1.0)) for x,s in ((x0,1),(x1,-1)) for y in np.linspace(yi+.25,ye-.15,5)]; add('Fuselage','primer_bay',*o)
    add('Fuselage','steel',*[tube(np.array([(x0+.01,y,zr-.075-.008*i),(x1-.01,y,zr-.075-.008*i)]),r,8) for i,(y,r) in enumerate(((yi+.08,.012),(yi+.13,.009),(yi+.17,.014),(ye-.18,.010),(ye-.12,.008)))],*[tube(np.array([(x0+.035,y,skin(x0,y,.10)),(x0+.035,y,zr-.02)]),.009,8) for y in (.62,.70,1.15)]); add('Fuselage','cable',tube(np.array([(x0+.02,yi+.05,zr-.30),(bm,yi+.05,zr-.34),(x1-.02,yi+.05,zr-.30)]),.016,8))
    add('Fuselage','gear_dark',cyl((x0+.13,yi+.30,zr-.17),(x0+.13,yi+.72,zr-.17),.10,n=26),*([cyl((x0+.13,yi+.84,zr-.16),(x0+.13,yi+1.12,zr-.16),.085,n=24)] if sd>0 else [bbox((x0+.12,yi+.95,zr-.15),(.18,.26,.22))]),bbox((x1-.09,yi+.55,zr-.16),(.14,.40,.22)))
def build_nose(sc):
    k=GN.get('k',.62); T=NT_; A=T+(NA-T)/k; v=Scaled(sc,T,k); rk=float((T[0]-A[0])/(T[2]-A[2])); NLG=dict(axle=A,R=_n['tyre_radius']/k,tw=_n['twin_spacing']/k,T=T,ang=GN['ang'],roof=T[2]+(GN['roof']-T[2])/k-.10); w=wheel_of('N',_n['tyre_radius']/k,_n['tyre_w']/k,_n['rim']/k); AN,LT=nose_leg(v,NLG,rk,(T[2]-A[2])/2.93,1.,w); AN=v.rig(AN); LT=[(T+(p-T)*k,d) for p,d in LT]
    x0,x1,hw=ty.NB; AN+=pair_doors(sc,ty.NB,'NoseGearDoor','gear/nose/pos',[[0,0],[.06,30.],[.16,84.],[1,84.]]) if not hasattr(ty,'NB_F') else pair_doors(sc,ty.NB_F,'NoseGearDoorFwd','gear/nose/door',[[0,0],[1,ty.GEAR['nose'].get('door_deg',88.)]])+pair_doors(sc,ty.NB_A,'NoseGearDoorAft','gear/nose/pos',[[0,0],[.06,30.],[.16,84.],[1,84.]])                   # large types: front pair closes again when the leg is out, rear pair stays open
    # bay
    xa,za=GN.get('roof_aft',(x1+1,GN['roof'])); rf=lambda x: float(np.interp(x,[xa-.12,xa],[GN['roof'],za])); xs=np.linspace(x0-.03,x1+.03,nq(20)); xs=np.unique(np.r_[xs,xa-.12,xa]) if xa<x1 else xs; wa=hw+.012; sec=[]      # roof_aft: x, height of a higher ceiling at the back (room for the folded brace)
    for x in xs: roof=rf(x); z=np.linspace(skin(x,wa,.004),roof,8); y=np.minimum(wa,fus.y_side(np.full(8,x),z)-.03); q=np.linspace(1,-1,8)[1:-1]*float(y[-1]); sec.append(np.r_[np.c_[np.full(8,x),y,z],np.c_[np.full(6,x),q,np.full(6,roof)],np.c_[np.full(8,x),-y,z][::-1]])
    sec=np.array(sec); m=sweep(sec,None,smooth=30,caps=False,closed=False); mid=np.array([.5*(x0+x1),0,(rf(.5*(x0+x1))+skin(.5*(x0+x1)))/2]); m=m if ((m.P-mid)*m.N).sum(1).mean()<0 else m.flip(); sc.add('Fuselage','primer_bay',m)
    for e,o in ((0,1),(-1,-1)): cp=cap_loop(sec[e]); sc.add('Fuselage','primer_bay',cp if cp.N[0][0]*o>0 else cp.flip())
    sc.add('Fuselage','primer_bay',join([bbox((x,0,rf(x)-.02),(.022,hw*1.7,.04)) for x in np.linspace(x0+.12,x1-.1,8)])); sc.add('Fuselage','steel',join([tube(np.array([(x,y,rf(x)-.05) for x in ((x0+.05,.5*(x0+x1),x1-.05) if xa>x1 else (x0+.05,xa-.12,xa,x1-.05))]),.008,8) for y in (-hw+.05,-hw+.08,hw-.09,hw-.05)])); sc.add('Fuselage','gear_dark',bbox((x1-.25,hw-.10,rf(x1)-.22),(.26,.10,.20))); return AN,LT
def build(sc):
    A,LT=build_nose(sc)
    if 'bogie_axle' in _m or ty.GEAR.get('truck'):                            # closed bays: types with a bogie, and the 727
        import truck
        for sd in (1,-1): A+=truck.build(sc,sd)
        if 'body' in ty.FDM:                                                  # body gear of the 747: the same module once more
            import types,sys; b=types.ModuleType('truck_body'); b.KIND='body'; b.__file__=truck.__file__; sys.modules['truck_body']=b; exec(compile(open(truck.__file__).read(),truck.__file__,'exec'),b.__dict__)
            for sd in (1,-1): A+=b.build(sc,sd)
        return A,LT
    for sd in (1,-1): A+=build_main(sc,sd)
    return A,LT
