"""Main legs with a bogie (four or six wheels) of the Boeing types: folds inboard into a closed bay; belly door over the wheels that closes again when the leg is out, door on the leg, small hinged door outboard of it, door over the front brace.
Rest pose = gear down, strut fully extended, bogie level.  Bogie angle = property bogie-pitch-deg (toes up +) of the flight model plus a table over the travel that brings the toes down for the bay.  A leg without 'bogie_axle' in FDM (727) has its two wheels on the piston.  Numbers: GEAR['main'], MB, LEGDOOR, HINGED, STRUTDOOR, WELL in the type file; the leg length only from FDM.
The file is loaded a second time with KIND = 'body' for the body gear of the 747 (GEAR['body'], BB): it swings forward about a cross tube behind the strut, its bogie steers, its doors are all in the belly."""
import numpy as np
from geom import *; import fuselage as fus, wing as W, ty
from fuselage import F,fuse_uv_x,xU
from gearlib import *
import clear
KIND=globals().get('KIND','main'); BODY=KIND=='body'; NM='Body' if BODY else 'Main'                                       # NM: beginning of the node names
_m=ty.FDM[KIND]; MA=np.array(_m['axle_extended'],float); GM=ty.GEAR[KIND]; MT=np.array(GM['hinge'],float); HP=np.array(GM.get('pivot',GM['hinge']),float); NA=_m.get('axles',2 if 'bogie_axle' in _m else 1); PITCH=_m.get('bogie_axle',0.); X,Y,Z=np.eye(3); TRIM,WTILT=GM['flight_tilt'],GM['well_tilt']                # PITCH: distance of neighbouring axles
Y0_=np.array([0,1.,0]); AXLES=[(k-(NA-1)/2)*PITCH for k in range(NA)]
def under(c,d,g=.030):
    """bearing block in the wing: as high as d says, but never closer than g to the upper skin"""
    c,d=np.array(c,float),np.array(d,float); x,y=np.meshgrid(c[0]+np.linspace(-.5,.5,5)*d[0],np.abs(c[1]+np.linspace(-.5,.5,5)*d[1])); t=float(np.nanmin(W.L.zq(y.ravel(),x.ravel(),1.)))-g; z0,z1=c[2]-d[2]/2,min(c[2]+d[2]/2,t); z0=min(z0,z1-.05); return clear.keep(bbox((c[0],c[1],.5*(z0+z1)),(d[0],d[1],z1-z0)))
def fold():
    """the one turn that takes leg and axle from down to up -> axis, angle (deg)"""
    if BODY: return Y0_,float(GM['ang'])
    d=MA-MT; L=np.linalg.norm(d); a=d/L; t=np.radians(GM['tilt']); bx=(GM['up'][0]-MT[0])/L; c=np.sqrt(1-bx*bx); b=np.array([bx,-c*np.cos(t),-c*np.sin(t)]); n=np.array([0,np.sin(t),-np.cos(t)]); R=np.stack([b,n,np.cross(b,n)],1)@np.stack([a,Y,np.cross(a,Y)],1).T
    w=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]]); an=np.degrees(np.arctan2(np.linalg.norm(w),np.trace(R)-1)); return unit(w),float(an)
AXM,ANG=fold(); UP=rot(AXM,ANG); AXU=HP+UP@(MA-HP)                                                  # MT: top of the strut, HP: hinge point (the same for the wing gear)
TILT_T=[[0,WTILT],[.5,round(WTILT-TRIM*.5,2)],[.80,round(WTILT-TRIM*.80,2)],[.90,round(WTILT+(TRIM-WTILT)*.22-TRIM*.90,2)],[.97,round(WTILT+(TRIM-WTILT)*.725-TRIM*.97,2)],[1,0]]                       # over the travel, on top of the property (which runs from TRIM to 0 with the travel)
def _tilt(k): return TRIM*k+float(np.interp(k,*np.array(TILT_T).T))
# heights of the skin on a grid (single points of the body surface are slow to compute)
from scipy.interpolate import RegularGridInterpolator as _RG
_bx=ty.WELL['bay'] if not BODY else (ty.BB['x0'],ty.BB['x1']); _gx=np.arange(_bx[0]-.6,_bx[1]+.6,.06); _gy=np.arange(0,ty.HALF*1.12,.04); _xx,_yy=np.meshgrid(_gx,_gy,indexing='ij'); _pp=fus.phi_at_y(_xx.ravel(),np.maximum(_yy.ravel(),1e-4),False); _zz=(fus.z_mid(_xx.ravel())+fus.radius(_xx.ravel(),_pp)*np.cos(np.radians(_pp))).reshape(_xx.shape); _SK=_RG((_gx,_gy),_zz,bounds_error=False,fill_value=None)
_ys=fus.y_side(_gx,np.full(len(_gx),ty.SLOT_TOP)); _side=lambda x: float(np.interp(x,_gx,_ys))
def skin(x,y=0.,dz=0.): return float(_SK((x,abs(y))))+dz
def _low(x,y):
    """height of the outer skin seen from below: belly fairing or wing, whichever is lower"""
    w=float(W.L.zq(max(y,ty.ROOT+.02),x,0.)) if y>ty.ROOT-.35 else 9.; b=skin(x,y) if y<_side(x)-.02 else 9.; return min(w,b)
def _joinline():
    """where the lower skin of the wing leaves the side of the fairing: y, z over x"""
    z=np.full(len(_gx),ty.SLOT_TOP-.2)
    for _ in range(26): y=fus.y_side(_gx,z); z=.5*z+.5*W.L.zq(np.maximum(y,ty.ROOT+.02),_gx,0.)
    return y,z
_JY,_JZ=_joinline(); _join=lambda x: (float(np.interp(x,_gx,_JY)),float(np.interp(x,_gx,_JZ)))
def build(sc,sd):
    S='R' if sd>0 else 'L'; R=Rig(sd); G='gear/'+('body-' if BODY else '')+('right' if sd>0 else 'left')+'/'; T,A=MT,MA; a=unit(A-T); L=np.linalg.norm(A-T); wy=_m['twin_spacing']/2; n=nq(48); f=np.cross(Y,a); f=f if f[0]>0 else -f; r0=GM['r']; q_=r0/.235; st_=GM.get('stroke',.50)             # a: down the leg, f: aft and square to it
    def add(node,mat,*ms,parent=None): m=join(ms); sc.add(node,mat,m if sd>0 else m.mirror(),parent=parent)
    leg,pis,bog=NM+'GearLeg'+S,NM+'GearPiston'+S,NM+'GearBogie'+S; ROOT_='Fuselage' if BODY else 'Wing'+S; c=lambda s,df=0.,dy=0.: T+a*s+f*df+Y*dy; Lt=lambda pr,nn=n: revolve(np.array(pr,float),nn,T,a,crease=28)                                              # c: point s metres down the leg
    R.rot(leg,AXM,HP,G+'pos',table=[[0,round(ANG,3)],[1,0]]); R.move(pis,-a,G+'compression-m',factor=1.,offset=0.); one=NA==1; bog=pis if one else bog; [R.rot(bog,Y,A,G+'bogie-pitch-deg',factor=1.),R.rot(bog,Y,A,G+'pos',table=TILT_T)] if not one else None; se=L-.30*q_-st_-.13; ks_=min(1.,(se-.68)/1.21)            # ks_: collars of a short leg closer together
    # ---- outer cylinder with collars, cross tube, braces from the cylinder to both trunnions
    p=lambda *v: [(s,r*q_) for s,r in v]
    add(leg,'gear_paint',Lt(p((-.16,.02),(-.16,.13),(-.10,.175),(.06,.195),(.22*ks_,.200),(.40*ks_,.186),(.95*ks_,.186),(1.00*ks_,.205),(1.16*ks_,.205),(1.21*ks_,.192),(se-.62,.196),(se-.56,.222),(se-.40,.222),(se-.35,.212),(se-.10,.214),(se-.06,.235),(se-.01,.235),(se,.225),(se,.17))),*[Lt(p((s-.020,.192),(s-.018,.205),(s+.018,.205),(s+.020,.192))) for s in ((.62,1.45,1.78) if L>3.6 else (.62*ks_,))],parent=ROOT_)
    if BODY: trunnion(add,leg,c,r0,q_)
    else:
        x0,x1=GM['trunnion']; h0,h1=T+X*x0,T+X*x1; add(leg,'gear_paint',revolve(np.array([(x0+.02,.085*q_),(x0+.10,.090*q_),(x0+.12,.115*q_),(-.30,.135*q_),(-.05,.175*q_),(.10,.175*q_),(.28,.135*q_),(x1-.12,.110*q_),(x1-.10,.085*q_),(x1-.02,.082*q_)]),nq(40),T,X,crease=28)); add(leg,'steel',cyl(h0-X*.10,h0+X*.06,.066*q_,n=28),cyl(h1-X*.06,h1+X*.10,.064*q_,n=28),*[revolve(np.array([(-.02,.0),(-.02,.050*q_),(.0,.050*q_)]),20,h0-X*.10,X)])
        s1=GM.get('gusset',1.05); add(leg,'gear_paint',beam(c(s1,-.12*q_),h0+[.16,0,-.02],.10*q_,.17*q_,up=Y,bev=.03),beam(c(s1*.82,.12*q_),h1+[-.14,0,-.02],.09*q_,.15*q_,up=Y,bev=.028)); add('Wing'+S,'primer_bay',*[under(p_+[s*.13,0,.19],(.10,.30,.36)) for p_,s in ((h0,-1),(h1,1))])
    # ---- piston, fork round the bogie beam
    add(pis,'chrome_oleo',Lt([(L-.30*q_,.142*q_),(se-.75,.142*q_)],nq(56)),parent=leg); add(pis,'rubber_seal',Lt([(se+.026,.144*q_),(se+.022,.176*q_),(se-.004,.176*q_)],nq(40))); add(pis,'gear_paint',Lt(p((L-.20*q_,.10),(L-.21*q_,.160),(L-.25*q_,.182),(L-.33*q_,.180),(L-.37*q_,.158),(L-.375*q_,.142)) if 0 else [(L-.18*q_,.05*q_),(L-.18*q_,.155*q_),(L-.24*q_,.184*q_),(L-.33*q_,.182*q_),(L-.38*q_,.160*q_),(L-.385*q_,.142*q_)]))
    if one: axle(add,pis,A,a,L,Lt,wy,q_,c)
    yk=[(x*q_,z*q_) for x,z in ((-.22,-.02),(-.17,-.15),(0,-.195),(.17,-.15),(.22,-.02),(.165,.21),(.13,.32),(-.13,.32),(-.165,.21))]; one or add(pis,'gear_paint',*[prism(rounded_poly(yk,.03,n=3,ne=3),-.040,.040,o=A+[0,s*.20*q_,0],ex=X,ey=Z,ez=Y,bev=.014) for s in (1,-1)],bbox(A-a*.275*q_,(.32*q_,.44*q_,.10*q_),bev=.03)); one or add(pis,'steel',cyl(A-Y*.275*q_,A+Y*.275*q_,.085*q_,n=32),*[cyl(A+Y*s*.262*q_,A+Y*s*.292*q_,.066*q_,n=24) for s in (1,-1)],*[bolt(A+[.068*q_*np.cos(v),s*.275*q_,.068*q_*np.sin(v)],Y*s,.009,.01) for s in (1,-1) for v in np.arange(6)*np.pi/3])
    # ---- torsion links behind the leg
    sa,sb=se-.22*q_,L-.27*q_; TA,TB=c(sa,.34*q_),c(sb,.29*q_); add(leg,'gear_paint',*[prism([(.10*q_,-.10),(.32*q_,-.055),(.40*q_,0),(.32*q_,.055),(.10*q_,.10)],-.030,.030,o=c(sa,0,s*.150*q_),ex=f,ey=-a,ez=Y,bev=.009) for s in (1,-1)]); add(pis,'gear_paint',*[prism([(.08*q_,-.08),(.28*q_,-.05),(.345*q_,0),(.28*q_,.05),(.08*q_,.08)],-.028,.028,o=c(sb,0,s*.130*q_),ex=f,ey=-a,ez=Y,bev=.009) for s in (1,-1)])
    tu,tl=NM+'TorqueUpper'+S,NM+'TorqueLower'+S; ll=.5*(sb-sa)*1.12; K=torque(R,tu,tl,TA,TB,ll,f,G+'compression-m',st_+.02,0.,None,-a); u_,v_=tlink(TA,K,.205*q_,.070*q_,.042*q_,.048*q_); add(tu,'gear_paint',*u_,parent=leg); add(tu,'steel',*v_); u_,v_=tlink(TB,K,.180*q_,.066*q_,.040*q_,.046*q_); add(tl,'gear_paint',*u_,parent=pis); add(tl,'steel',*v_)
    if not one:
        # ---- bogie: beam, axles, brakes, brake rods, lines
        h=-AXLES[0]; kb=GM.get('beam',1.)*q_; bp=[(-h-.15,.05*kb),(-h-.14,.120*kb),(-h+.15,.126*kb),(-h+.28,.108*kb)]+([(-.40,.118*kb),(-.18,.140*kb),(.18,.140*kb),(.40,.118*kb)])+[(h-.28,.108*kb),(h-.15,.126*kb),(h+.14,.120*kb),(h+.15,.05*kb)]; ste=NM+'GearSteer'+S if BODY else pis
        if BODY: R.rot(ste,-Z,A,G+'steer-deg',factor=1.); add(ste,'steel',cyl(A-Z*.10,A+Z*.12,.05*q_,n=16),parent=pis)
        add(bog,'gear_paint',revolve(np.array(bp),nq(44),A,X,crease=30),parent=ste); wh=wheel_of('M',_m['tyre_radius'],_m['tyre_w'],_m['rim']); bk=brake_of(_m['rim'],_m['tyre_w']); ib=_m['tyre_w']/2                 # ib: half width of a wheel
        for i,dx in enumerate(AXLES):
            ax=A+[dx,0,0]; s=np.sign(dx) or 1.; mid=abs(dx)<.01; add(bog,'steel',cyl(ax-Y*(wy+.13),ax+Y*(wy+.13),.060*q_,n=28)); add(bog,'gear_paint',*[revolve(np.array([(.29*q_ if mid else .10,.112*q_),(.31*q_ if mid else .20,.104*q_),(wy-ib-.02,.084*q_),(wy-ib+.02,.094*q_),(wy-ib+.05,.094*q_)]),nq(32),ax,Y*q,crease=25) for q in (1,-1)])
            for q in (1,-1):
                M=np.eye(3) if q>0 else rot(Z,180); [add(bog,k,m.xf(M,ax+Y*q*wy)) for k,m in bk.items()]; yb=q*(wy-ib-.045)
                tgt=A+[(s*.16 if not mid else .62)*q_,q*.33*q_,-.20*q_]; p0=ax+[0,yb,-.19*q_]; add(bog,'gear_paint',*stay(p0,tgt,Y,.034*q_,.072*q_,.040*q_)[0]); add(bog,'steel',cyl(p0-Y*.055,p0+Y*.055,.020,n=14)); add(bog,'gear_dark',bbox(ax+[-s*.02,yb,-.10*q_],(.06,.05,.17*q_)))
                e=A+[s*.24*q_,q*.10,.185*q_]; add(bog,'hose_black',*[hose([ax+[-s*(.05+.04*j),yb-q*.01,.17*q_-.02*j],ax+[-s*(.16+.05*j),q*(.36-.02*j)*q_,.215*q_-.03*j],A+[dx*.55,q*(.15-.02*j),.18*q_],e+[0,q*.02*j,0]],.010-.002*j,nq(24)) for j in (0,1)])
            if not mid: add(bog,'gear_paint',lug(ax+[s*.19,0,-.02],Y,.052,.055))
        add(bog,'steel',*[revolve(np.array([(-.012,.122*kb),(-.010,.138*kb),(.010,.138*kb),(.012,.122*kb)]),nq(32),A+[s*v,0,0],X,crease=30) for v in ((.46,.68) if h>.7 else (.40,)) for s in (1,-1)]); add(bog,'gear_paint',cyl(A+[0,-.35*q_,-.20*q_],A+[0,.35*q_,-.20*q_],.034*q_,n=20)); add(bog,'gear_dark',bbox(A+[-.62,0,.15*q_],(.28,.13,.05)),bbox(A+[.58,0,.15*q_],(.24,.11,.05)))
        [add(pis,'hose_black' if j%2 else 'steel',hose([c(se+.03,-.19*q_-.0,dy),c(se+.20,-.24*q_,dy*1.25),c(L-.42*q_,-.20*q_,dy*1.1),A+[-.16*q_,dy*1.6,.215*q_],A+[-.26*q_,dy*1.3,.175*q_]],.010 if j%2 else .007,nq(24))) for j,dy in enumerate((.07,.04,-.04,-.07))]
        # ---- actuator that holds the bogie (777-300ER: locks the front end so that the last wheels leave the ground later): cylinder on the leg, rod on the front end of the bogie; both keep pointing at each other over compression and angle
        P0,Q0=np.array(GM['slg'][0],float),A+np.array(GM['slg'][1],float); rs=GM['slg'][2]; e2=lambda v: float(np.degrees(np.arctan2(v[0],-v[2]))); ang=lambda c_,t_: e2((A-a*c_+rot(Y,t_)@(Q0-A))-P0); sg=-1.                                    # angle in the x-z plane; turning about Y by -d
        na,nb=NM+'PitchTrimA'+S,NM+'PitchTrimB'+S; z0=ang(0,0); cs=np.linspace(0,st_+.02,9); ts=np.linspace(min(-20,TRIM-6),max(20,TRIM+6),17); ks=np.unique(np.r_[np.linspace(0,.75,9),np.linspace(.8,1,9)]); al=lambda v: [[round(float(k),4),round(float(w),3)] for k,w in v]
        R.rot(na,Y,P0,G+'compression-m',table=al((v,sg*(ang(v,0)-z0)) for v in cs)); R.rot(na,Y,P0,G+'bogie-pitch-deg',table=al((v,sg*(ang(0,v)-z0)) for v in ts)); R.rot(na,Y,P0,G+'pos',table=al((k,sg*(ang(0,_tilt(k))-ang(0,TRIM*k))) for k in ks))
        R.rot(nb,Y,Q0,G+'compression-m',table=al((v,sg*(ang(v,0)-z0)) for v in cs)); R.rot(nb,Y,Q0,G+'bogie-pitch-deg',table=al((v,sg*(ang(0,v)-z0)-v) for v in ts)); R.rot(nb,Y,Q0,G+'pos',table=al((k,sg*(ang(0,_tilt(k))-ang(0,TRIM*k))-(_tilt(k)-TRIM*k)) for k in ks))
        d=unit(Q0-P0); LS=np.linalg.norm(Q0-P0); lm=min(np.linalg.norm(A-a*v+rot(Y,t_)@(Q0-A)-P0) for v,t_ in ((0,0),(0,TRIM),(st_,0),(st_*.5,TRIM*.3))); add(na,'gear_paint',cyl(P0+d*.03,P0+d*(lm*.74),rs,n=28),cyl(P0+d*(lm*.74-.05),P0+d*(lm*.74+.01),rs*1.14,n=28),lug(P0,Y,rs*1.05,rs*2.1),parent=leg); add(nb,'chrome_oleo',cyl(Q0-d*(LS-lm*.50),Q0-d*.05,rs*.56,n=22),parent=bog); add(nb,'steel',lug(Q0,Y,rs*.85,rs*1.5)); add(bog,'gear_paint',beam(Q0-[0,0,.03],Q0*[1,1,0]+[0,0,A[2]+.04],rs*1.7,rs*2.,up=X)); sP=float((P0-T)@a); add(leg,'gear_paint',*[prism([(-.10,-.02),(rs*1.0,-rs*.95),(rs*1.0,rs*.95),(-.10,.16)],-.018,.018,o=P0+Y*s*rs*1.35,ex=-unit(c(sP)-P0),ey=-a,ez=Y,bev=.005) for s in (1,-1)],beam(c(sP),P0+unit(c(sP)-P0)*.02,rs*2.9,rs*2.,up=a,bev=.02) if np.linalg.norm(c(sP)-P0)>r0+.12 else lug(P0,Y,rs*.6,rs*2.9)); add(na,'hose_black',hose([P0+d*.12+f*rs,P0+d*.05+f*(rs+.07)+a*-.10,c(sP-.35,-r0*.9,.06)],.008,14))
    wh=wheel_of('M',_m['tyre_radius'],_m['tyre_w'],_m['rim'])
    # ---- wheels (never mirrored: the lettering on the side walls stays readable): 1 front outboard, 2 front inboard, 3 ...
    for i,(dx,q) in enumerate(((dx,q) for dx in AXLES for q in (1,-1)),1):
        p_=(A+[dx,q*wy,0])*[1,sd,1]; o=q*sd; nd=f'{NM}Wheel{S}{i}'; [sc.add(nd,k,m.xf(np.eye(3) if o>0 else rot(Z,180),p_),parent=bog) for k,m in wh.items()]; R.A.append(dict(node=nd,type='spin',axis=[0,-1,0],pivot=g3(p_),prop=G+'wheel-angle-deg',factor=1.))
    # ---- folding braces with their lock links
    ks=np.linspace(0,1,25); LR=[(rot(AXM,ANG*(1-k)),HP) for k in ks]
    if BODY: drag(add,R,G,S,leg,c,r0,q_,ks,LR)
    for b in GM.get('braces',[]):
        nm=b['n']; U=np.array(b['U'],float); off=-(r0+b.get('off',.09)); LF=c(b['s'],b['dx'],off); bend=np.array(b['bend'],float); w,hh,rl=(v*q_ for v in b.get('size',(.115,.150,.085))); nu,nl=f'MainStay{nm}Upper{S}',f'MainStay{nm}Lower{S}'
        add(leg,'gear_paint',*[prism([(-.13,.10),(.13,.10),(.085,-.03),(.055,-.085),(-.055,-.085),(-.085,-.03)],-.030,.030,o=c(b['s'],b['dx']+s*w*.95,off),ex=a,ey=Y,ez=f,bev=.010) for s in (1,-1)],beam(c(b['s'],b['dx']-w*1.3,-r0*.55),c(b['s'],b['dx']+w*1.3,-r0*.55),.26,.20,up=a,bev=.03)); add(leg,'steel',cyl(LF-f*w*1.5,LF+f*w*1.5,rl*.42,n=20))
        K,hx,Ks,Ru=folding(R,nu,nl,U,LF,b['f'],bend,LR,ks,G+'pos',sag=.03); u_,v_=stay(U,K,hx,w,hh,rl); add(nu,'gear_paint',*u_,parent='Wing'+S); add(nu,'steel',*v_); u_,v_=stay(K,LF,hx,w*.84,hh*.88,rl*.92); add(nl,'gear_paint',*u_,parent=leg); add(nl,'steel',*v_); add('Wing'+S,'primer_bay',under(U+[0,-.12,.13],(.40,.08,.28)))
        lk=c(b['s']*.46,b['dx']*.6,-(r0+.06)); dn=unit(LF-U); be=unit(bend-(bend@dn)*dn); k0=K+be*.10*q_; bd=np.array(b.get('lbend',(0,-.2,1.)),float); d=lk-k0; b_=unit(bd-(bd@unit(d))*unit(d)); m0=k0+d*.45+b_*.012; l1,l2=np.linalg.norm(m0-k0),np.linalg.norm(lk-m0); _,h0_=link2(k0,lk,l1,l2,bd); ua=[]; ub=[]
        for (M,T_),Ru_ in zip(LR,Ru): p0=U+Ru_@(k0-U); q0=T_+M@(lk-T_); DD=np.linalg.norm(q0-p0); kn,h_=link2(p0,q0,max(l1,DD-l2+1e-4) if DD>l1+l2 else l1,max(l2,l1-DD+1e-4),bd); ua.append(Ru_.T@fr(kn-p0,h_)@fr(m0-k0,h0_).T); ub.append(M.T@fr(q0-kn,h_)@fr(lk-m0,h0_).T)
        nA,nB=f'MainLock{nm}A{S}',f'MainLock{nm}B{S}'; R.pose(nA,k0,ks,np.array(ua),G+'pos'); R.pose(nB,lk,ks,np.array(ub),G+'pos'); u_,v_=stay(k0,m0,h0_,.050*q_,.068*q_,.040*q_); add(nA,'gear_dark',*u_,parent=nu); add(nA,'steel',*v_); u_,v_=stay(m0,lk,h0_,.046*q_,.064*q_,.040*q_); e=unit(lk-m0); add(nB,'gear_dark',*u_,parent=leg); add(nB,'steel',*v_,*[helix(m0+e*.08+h0_*s*.075*q_,lk-e*.08+h0_*s*.075*q_,.020,.0048,18,nq(144),5) for s in (1,-1)]); add(leg,'gear_paint',lug(lk,h0_,.048*q_,.09*q_),beam(lk,c(b['s']*.46,b['dx']*.3,-r0*.7),.07,.09,up=a)); add(nu,'gear_paint',beam(K,k0,.05*q_,.07*q_,up=hx))
    # ---- retraction actuator
    if not BODY:
        rh=GM.get('ram_arm',(.42,.10,.24)); pr=T+a*rh[0]-Y*(r0+rh[1])+f*rh[2]*q_;                                          # ram_arm: on the leg, down, inwards, to the rear
        aw=np.array(GM['ram'],float); add(leg,'gear_paint',beam(c(.42,.10*q_,-.08),pr,.075*q_,.13*q_,up=a,bev=.02),lug(pr,X,.066*q_,.09*q_)); pp=[T_+M@(pr-T_) for M,T_ in LR]; d=unit(pr-aw); LL=np.linalg.norm(pr-aw); na,nr='MainRetractActuator'+S,'MainRetractRod'+S; R.pose(na,aw,ks,np.array([fr(q-aw,X)@fr(pr-aw,X).T for q in pp]),G+'pos'); R.move(nr,d,G+'pos',table=[[round(float(k),4),round(float(np.linalg.norm(q-aw)-LL),4)] for k,q in zip(ks,pp)])
        lmin=min(np.linalg.norm(q-aw) for q in pp); add(na,'gear_paint',cyl(aw,aw+d*lmin*.80,.070*q_,n=26),lug(aw,X,.074*q_,.10*q_),parent='Wing'+S); add(nr,'chrome_oleo',cyl(aw+d*max(.02,LL-(LL-lmin*.8)-.10),pr,.034*q_,n=20),parent=na); add(nr,'steel',lug(pr,X,.055*q_,.07*q_)); add('Wing'+S,'primer_bay',under(aw+[0,-.05,.10],(.24,.18,.08)))
    # ---- lines, boxes, sensors on the leg
    for i,(df,dy) in enumerate(((.10,.185),(.14,.155),(-.10,.185),(-.14,.150),(.17,.10))): add(leg,'hose_black' if i%2 else 'steel',hose([c(.10,df*.8*q_,dy*.85*q_),c(.50,df*q_,dy*1.04*q_),*([c(1.10,df*1.08*q_,dy*1.16*q_)] if se>1.85 else []),c(se-.60,df*1.06*q_,dy*1.10*q_),c(se-.48,df*1.2*q_,dy*1.28*q_),c(se-.05,df*1.2*q_,dy*1.26*q_)],.0090 if i%2 else .0062,nq(40)))
    add(leg,'gear_dark',bbox(c(1.62 if L>3.6 else 1.0,-r0-.04,.05),(.09,.18,.26)),bbox(c(se-.80,-r0-.03,-.05),(.08,.12,.20))); add(leg,'steel',*[cyl(c(s_,r0*.8),c(s_,r0+.05),.016,n=10) for s_ in (.8,1.3,se-.3)])
    if BODY: body_doors(sc,sd,add,R,G); body_bay(add)
    else: doors(sc,sd,add,R,G,leg,c); bay(sc,sd,add)
    return R.A
def axle(add,pis,A,a,L,Lt,wy,q_,c):
    """lower end of a leg with one axle: axle beam, jacking point, brakes with their lines"""
    add(pis,'gear_paint',Lt([(L+.150*q_,0),(L+.150*q_,.11*q_),(L+.10*q_,.17*q_),(L-.10*q_,.19*q_),(L-.24*q_,.184*q_),(L-.30*q_,.160*q_)]),revolve(np.array([(-.25,.115*q_),(-.23,.150*q_),(-.10,.180*q_),(.10,.180*q_),(.23,.150*q_),(.25,.115*q_)]),nq(40),A,Y,crease=30)); add(pis,'steel',cyl(A-Y*(wy+.12),A+Y*(wy+.12),.088*q_,n=28),cyl(A+a*.15*q_,A+a*.21*q_,.055*q_,.036*q_,n=20))
    bk=brake_of(_m['rim'],_m['tyre_w'])
    for q in (1,-1):
        M=np.eye(3) if q>0 else rot(Z,180); [add(pis,k,m.xf(M,A+Y*q*wy)) for k,m in bk.items()]; ax=A+Y*q*(wy-.25); add(pis,'gear_paint',beam(ax+[.02,0,-.12],c(L-.02,.07,q*.12*q_),.034,.055,up=X))
        add(pis,'hose_black',*[hose([ax+[-.05+.03*j,0,.13],ax+[-.12+.03*j,-q*.05,.22],c(L-.42*q_,-.20*q_+.015*j,q*(.12+.03*j)*q_),c(L-.62*q_,-.19*q_+.015*j,q*(.10+.03*j)*q_)],.009-.002*j,nq(24)) for j in (0,1)])
# ================ body gear of the 747
def trunnion(add,leg,c,r0,q_):
    """cross tube behind the strut with the arms that carry it"""
    e=.47; add(leg,'gear_paint',revolve(np.array([(-e,.0),(-e,.085*q_),(-.31,.092*q_),(-.29,.125*q_),(-.10,.140*q_),(.10,.140*q_),(.29,.125*q_),(.31,.092*q_),(e,.085*q_),(e,0)]),nq(36),HP,Y,crease=28),*[beam(c(.10,.02,s*.10*q_),HP+Y*s*.20*q_,.11*q_,.24*q_,up=Z,bev=.03) for s in (1,-1)],*[beam(c(1.12,.13*q_,s*.05*q_),HP+Y*s*.17*q_+[-.02,0,-.05],.09*q_,.15*q_,up=Y,bev=.025) for s in (1,-1)],bbox(.5*(c(.10,.02)+HP),(.30,.26*q_,.12*q_),bev=.02))
    add(leg,'steel',*[cyl(HP+Y*s*(e-.03),HP+Y*s*(e+.10),.062*q_,n=24) for s in (1,-1)]); add('Fuselage','primer_bay',*[clear.keep(bbox(HP+[.02,s*(e+.07),.16],(.34,.10,.62))) for s in (1,-1)])
def drag(add,R,G,S,leg,c,r0,q_,ks,LR):
    """folding drag brace ahead of the strut, actuator on a horn of the cross tube"""
    b=GM['drag']; U=np.array(b['U'],float); LF=c(b['s'],-(r0+.08)); bend=np.array(b['bend'],float); nu,nl='BodyDragUpper'+S,'BodyDragLower'+S; w,hh,rl=.125*q_,.155*q_,.085*q_
    add(leg,'gear_paint',*[prism([(-.12,.10),(.12,.10),(.08,-.03),(.05,-.085),(-.05,-.085),(-.08,-.03)],-.028,.028,o=c(b['s'],-(r0+.08),s*w*.95),ex=unit(MA-MT),ey=Z*0+X,ez=Y,bev=.010) for s in (1,-1)]); add(leg,'steel',cyl(LF-Y*w*1.5,LF+Y*w*1.5,rl*.42,n=20))
    K,hx,Ks,Ru=folding(R,nu,nl,U,LF,b['f'],bend,LR,ks,G+'pos',sag=.03); u_,v_=stay(U,K,hx,w,hh,rl); add(nu,'gear_paint',*u_,parent='Fuselage'); add(nu,'steel',*v_); u_,v_=stay(K,LF,hx,w*.84,hh*.88,rl*.92); add(nl,'gear_paint',*u_,parent=leg); add(nl,'steel',*v_); add('Fuselage','primer_bay',clear.keep(bbox(U+[0,0,.11],(.30,.46,.24))))
    aw=np.array(GM['ram'],float); pr=HP+np.array(GM['horn'],float); yo=pr*[1,0,1]+HP*[0,1,0]; add(leg,'gear_paint',beam(HP+Y*(pr[1]-HP[1]),pr,.07*q_,.15*q_,up=X,bev=.02),lug(pr,Y,.062*q_,.09*q_)); pp=[T_+M@(pr-T_) for M,T_ in LR]; d=unit(pr-aw); LL=np.linalg.norm(pr-aw); na,nr='BodyRetractActuator'+S,'BodyRetractRod'+S; R.pose(na,aw,ks,np.array([fr(q-aw,Y)@fr(pr-aw,Y).T for q in pp]),G+'pos'); R.move(nr,d,G+'pos',table=[[round(float(k),4),round(float(np.linalg.norm(q-aw)-LL),4)] for k,q in zip(ks,pp)])
    lmin=min(np.linalg.norm(q-aw) for q in pp); add(na,'gear_paint',cyl(aw,aw+d*lmin*.80,.070*q_,n=26),lug(aw,Y,.074*q_,.10*q_),parent='Fuselage'); add(nr,'chrome_oleo',cyl(aw+d*max(.02,LL-(LL-lmin*.8)-.10),pr,.034*q_,n=20),parent=na); add(nr,'steel',lug(pr,Y,.055*q_,.07*q_)); add('Fuselage','primer_bay',clear.keep(bbox(aw+[0,0,.10],(.22,.24,.12))))
def body_doors(sc,sd,add,R,G):
    """four leaves on each side: the two ahead of the strut close again when the gear is out (door), the two beside it stay open (pos); outer skin and inner side come from fuselage.py"""
    S='R' if sd>0 else 'L'; H=lambda x,y,dz=0.: np.array([x,y,skin(x,y,dz)]); fx=lambda m: m if m.volume()>0 else m.flip(); strip=lambda pts,w,h: fx(sweep(np.array([[p+[-w/2,0,0],p+[w/2,0,0],p+[w/2,0,h],p+[-w/2,0,h]] for p in pts]),None,smooth=20)); strx=lambda pts,w,h: fx(sweep(np.array([[p+[0,-w/2,0],p+[0,w/2,0],p+[0,w/2,h],p+[0,-w/2,h]] for p in pts]),None,smooth=20))
    for nm,x0,x1,yh,yf in fus.body_leaves():                                      # yh: hinge side, yf: free edge
        o=np.sign(yf-yh); nd=nm+S; a_,b_=H(x0+.12,yh+o*.035,.09),H(x1-.12,yh+o*.035,.09); dg=-o*GM.get('door_deg',88.); R.rot(nd,unit(b_-a_),a_,G+('door' if 'Fwd' in nm else 'pos'),table=[[0,0],[1,dg]] if 'Fwd' in nm else [[0,0],[.12,round(dg*.40,2)],[.42,round(dg*.96,2)],[1,dg]])
        y0,y1=min(yh,yf)+.07,max(yh,yf)-.07; n=max(3,int((x1-x0)/.5)); add(nd,'primer_bay',*[strip([H(x,y,.045) for y in np.linspace(y0,y1,8)],.034,.060) for x in np.linspace(x0+.12,x1-.12,n)],*[strx([H(x,y,.045) for x in np.linspace(x0+.10,x1-.10,6)],.034,.042) for y in np.linspace(y0+.08,y1-.05,3)]); xs=np.linspace(x0+.30,x1-.30,3); add(nd,'gear_paint',*[bbox(H(x,yh+o*.05,.085),(.13,.10,.11),bev=.02) for x in xs])
        add('Fuselage','primer_bay',*[bbox(H(x,yh-o*.035,.10),(.10,.07,.14)) for x in xs+.11])
def body_bay(add):
    B=ty.BB; x0,x1,y0,y1,zr=(B[k] for k in ('x0','x1','y0','y1','roof')); o=[]; g=.012; xs=np.linspace(x0-g,x1+g,14); ys=np.linspace(y0-g,y1+g,14); zt=lambda x,y: zr
    def out(m,v): v=np.asarray(v,float); return m if (m.N@v).mean()>0 else m.flip()
    o.append(out(grid(np.array([[(x,y,zr) for y in ys] for x in xs])),(0,0,-1))); o+=[out(grid(np.array([[(x,y,skin(x,y,.02)),(x,y,.5*(zr+skin(x,y))),(x,y,zr)] for x in xs])),(0,s,0)) for y,s in ((y0-g,1),(y1+g,-1))]; o+=[out(grid(np.array([[(x,y,skin(x,y,.02)),(x,y,zr)] for y in ys])),(s,0,0)) for x,s in ((x0-g,1),(x1+g,-1))]
    wall=lambda x,y,w: bbox((x,y,.5*(zr+skin(x,y))),(*w,zr-skin(x,y)-.10)); add('Fuselage','primer_bay',*o,*[bbox((x,.5*(y0+y1),zr-.045),(.035,y1-y0,.09)) for x in np.linspace(x0+.25,x1-.25,8)],*[bbox((.5*(x0+x1),y,zr-.035),(x1-x0,.03,.07)) for y in (y0+.45,y1-.45)],*[wall(x,y,(.035,.06)) for x in np.linspace(x0+.3,x1-.3,7) for y in (y0+.02,y1-.02)],*[wall(x,y,(.06,.035)) for x in (x0+.02,x1-.02) for y in np.linspace(y0+.3,y1-.3,4)])
    add('Fuselage','steel',*[tube(np.array([(x0+.02,y,zr-.115-.01*i),(x1-.02,y,zr-.115-.01*i)]),r_,8) for i,(y,r_) in enumerate(((y0+.10,.017),(y0+.17,.012),(y1-.10,.019),(y1-.18,.013)))]); add('Fuselage','gear_dark',cyl((x1-.20,y0+.16,zr-.50),(x1-.20,y0+.16,zr-1.30),.13,n=24),bbox((x1-.18,y1-.25,zr-.55),(.24,.34,.46)))
# ================ doors and bay of the main (wing) gear
def panel_w(q,th=.030,upl=True):
    """piece of the lower skin of the wing (polygon in s, t) -> outer face, inner face with edges"""
    L=W.L; b=q.bounds; o=trim(L.W,np.linspace(b[0],b[2],nq(24)),np.linspace(b[1],b[3],nq(18)),q,uvfn=lambda S_,t: L.uv(L.yst(S_,t),t)); o=o if o.N[:,2].mean()<0 else o.flip(); i=o.copy(); i.P=o.P-o.N*th; r=ring_uv(q)[0]; P=L.W(r[:,0],r[:,1]); N=fd_normal(L.W,r[:,0],r[:,1]); N=N if N[:,2].mean()<0 else -N; g_=np.stack([P,P-N*th],1); e=grid(g_,cu=True); c_=g_.mean((0,1)); e=e if ((e.P-c_)*e.N).sum(1).mean()>0 else e.flip(); return o,join([i.flip(),e])
def stpoly(p,g=0.):
    """polygon in x, y on the lower skin -> polygon in s, t; g: smaller by this much"""
    p=p.buffer(-g) if g else p; p=max(p.geoms,key=lambda k: k.area) if p.geom_type=='MultiPolygon' else p; q=np.array(p.exterior.segmentize(.10).coords)[:-1]; t=W.L.t_of(q[:,0],q[:,1],False); return Polygon(np.c_[W.L.s_of(q[:,1],t),t]).buffer(0)
def _wing_part(p):
    """the part of a polygon in x, y that lies in the wing: outboard of the side of the fairing"""
    x0,_,x1,_=p.bounds; xs=np.linspace(x0-.05,x1+.05,24); return p.intersection(Polygon(np.r_[[(x,_join(x)[0]+.012) for x in xs],[(xs[-1],99),(xs[0],99)]]).buffer(0))
def doors(sc,sd,add,R,G,leg,c):
    from gear import seal,mirror_uv
    S='R' if sd>0 else 'L'; T=MT; Dn=lambda m: m.xf(UP.T,T-UP.T@T); P=W.slot_parts(); g=.006
    # carried by the leg: side of the fairing below the wing, then the lower skin
    dn='MainGearDoorLeg'+S; m1=[]; pg=fus.leg_slot(-.006); b=pg.bounds; xs=np.linspace(float(xU(b[0]))-.05,float(xU(b[2]))+.05,24); zj=np.array([_join(x)[1]-.010 for x in xs])
    lo=_lower(pg,xs,zj); b=lo.bounds
    o,i=fus.panel(F,lo,np.unique(np.r_[np.linspace(b[0],b[2],nq(18)),[k for k in [float(fus.Ux(fus.XS))] if b[0]<k<b[2]]]),np.linspace(b[1],b[3],nq(14)),.030,lambda U_,p_: fuse_uv_x(xU(U_),p_)); m1+=[(k,Dn(m)) for k,m in zip(('paint_fuselage','primer_bay','rubber_seal'),(o,*seal(i,o)))]
    for k,m in m1: sc.add(dn,k,m if sd>0 else mirror_uv(m),parent=leg)
    o,i=panel_w(stpoly(_wing_part(P['leg']),g)); add(dn,'paint_wing',Dn(o)); i,e=seal(i,o); add(dn,'primer_bay',Dn(i)); add(dn,'rubber_seal',Dn(e))
    up=lambda x,y,h=.04: np.array([x,y,_low(x,y)+h]); Q=ty.LEGDOOR; xa,xb=max(Q[0][0],Q[1][0])+.16,min(Q[-1][0],Q[-2][0])-.16; ya,yb=Q[0][1]+.10,Q[2][1]-.12; xm=.5*(xa+xb); L=W.L
    rib=[beam(up(x0,y),up(x1,y),.022,.055,up=Z) for y in np.linspace(ya+.7,yb,5) for x0,x1 in ((xa,xm),(xm,xb))]+[beam(up(x,y0),up(x,y1),.022,.055,up=Z) for x in (xa+.05,xb-.05) for y0,y1 in zip(np.linspace(ya+.7,yb,6)[:-1],np.linspace(ya+.7,yb,6)[1:])]; add(dn,'primer_bay',*[Dn(m) for m in rib])
    dl=lambda p_: T+UP.T@(np.asarray(p_,float)-T); r0=GM['r']; LL=np.linalg.norm(MA-MT)
    for x,y in ((xa+.05,yb-.35),(xb-.05,yb-.35),(xa+.05,ya+1.0),(xb-.05,ya+1.0)): Pd=dl(up(x,y,.06)); s_=float((Pd-T)@unit(MA-MT)); add(leg,'gear_paint',cyl(Pd,c(min(s_+.10,LL*.70),(.12 if x>xm else -.12),r0*.8),.018,n=12),bbox(Pd,(.10,.03,.10),bev=.006))
    # hinged on the wing: outboard of the leg, and over the front brace
    for k,nd,tab in (('hinged','MainGearHingedDoor',GM.get('hinged_tab',[[0,0],[.15,34],[.45,72],[1,80]])),('strut','MainGearStrutDoor',GM.get('strut_tab',[[0,0],[.12,-34],[.40,-76],[1,-84]]))):
        if k not in P: continue
        q=_wing_part(P[k]); o,i=panel_w(stpoly(q,g)); add(nd+S,'paint_wing',o,parent='Wing'+S); i,e=seal(i,o); add(nd+S,'primer_bay',i); add(nd+S,'rubber_seal',e); b=q.bounds; yh=(b[3]-.03) if k=='hinged' or GM.get('strut_out') else (b[1]+.03); hA=np.array([[x,yh,float(L.zq(yh,x,0.))+.03] for x in (b[0]+.10,b[2]-.10)]); R.rot(nd+S,unit(hA[1]-hA[0]),hA[0],G+'pos',table=tab); add(nd+S,'gear_paint',*[bbox((x,yh,float(L.zq(yh,x,0.))+.045),(.08,.09,.05),bev=.008) for x in (b[0]+.18,b[2]-.18)])
    # belly door over the wheels
    B0,B1,yh,yo=ty.MB; H=lambda x,y,dz=0.: np.array([x,y,skin(x,y,dz)]); a_,b_=H(B0+.4,yh+.02,.10),H(B1-.4,yh+.02,.10); nd='MainGearDoor'+S; R.rot(nd,unit(b_-a_),a_,G+'door',table=[[0,0],[1,-GM.get('door_deg',80.)]]); bm=GM.get('door_x',.5*(B0+B1)); da=GM.get('door_act',(.30,.62))                # da: distance of the actuator from the hinge line, on the body and on the door
    strx=lambda pts,w,h: sweep(np.array([[p+[0,-w/2,0],p+[0,w/2,0],p+[0,w/2,h],p+[0,-w/2,h]] for p in pts]),None,smooth=20); strip=lambda pts,w,h: sweep(np.array([[p+[-w/2,0,0],p+[w/2,0,0],p+[w/2,0,h],p+[-w/2,0,h]] for p in pts]),None,smooth=20); fx=lambda m: m if m.volume()>0 else m.flip()
    add(nd,'primer_bay',*[fx(strip([H(x,y,.045) for y in np.linspace(yh+.05,yo-.10,14)],.035,.065)) for x in np.linspace(B0+.14,B1-.14,int((B1-B0)/.55))],*[fx(strx([H(x,y,.045) for x in np.linspace(B0+.12,B1-.12,8)],.035,.045)) for y in np.linspace(yh+.18,yo-.14,6)]); add(nd,'gear_paint',*[bbox(H(x,yh+.05,.09),(.14,.11,.12),bev=.02) for x in np.linspace(B0+.45,B1-.45,4)],lug(H(bm,yh+da[1],.20),X,.055,.09))
    ram0=np.array([bm,ty.MB[2]+da[0],ty.WELL['bay'][2]-.20]); q0=H(bm,yh+da[1],.20); ds=np.linspace(0,1,13); w_=unit(b_-a_); qq=[a_+rot(w_,-GM.get('door_deg',80.)*v)@(q0-a_) for v in ds]; d=unit(q0-ram0); L0=np.linalg.norm(q0-ram0); na,nr='MainDoorActuator'+S,'MainDoorRod'+S; R.pose(na,ram0,ds,np.array([fr(q-ram0,X)@fr(q0-ram0,X).T for q in qq]),G+'door'); R.move(nr,d,G+'door',table=[[round(float(k),4),round(float(np.linalg.norm(q-ram0)-L0),4)] for k,q in zip(ds,qq)]); add(na,'gear_paint',cyl(ram0,ram0+d*L0*.86,.050,n=22),lug(ram0,X,.055,.08),parent='Fuselage'); add(nr,'chrome_oleo',cyl(ram0+d*L0*.30,q0,.026,n=16),parent=na); add(nr,'steel',lug(q0,X,.042,.06))
def _lower(pg,xs,zj):
    """part of the slot in the fairing that lies below the wing"""
    p=fus.phi_at_z(xs,zj); b=pg.bounds; below=Polygon(np.r_[np.c_[fus.Ux(xs),p],[(b[2]+.3,185.),(b[0]-.3,185.)]]).buffer(0); return pg.intersection(below)
def bay(sc,sd,add):
    """closed bay for the wheels in the belly and tunnel of the leg in the wing root: ceiling, walls, ribs, keel beam, reservoirs, lines"""
    x0,x1,zr,yk=ty.WELL['bay']; ye=ty.MB[3]+.03; o=[]; bm=.5*(x0+x1)
    def out(m,v): v=np.asarray(v,float); return m if (m.N@v).mean()>0 else m.flip()
    def q4(P,v,nu=2,nv=2): P=np.asarray(P,float); u=np.linspace(0,1,nu)[:,None,None]; w=np.linspace(0,1,nv)[None,:,None]; return out(grid((1-u)*(1-w)*P[0]+u*(1-w)*P[1]+u*w*P[2]+(1-u)*w*P[3]),v)
    o.append(q4([(x0,0,zr),(x1,0,zr),(x1,ye,zr),(x0,ye,zr)],(0,0,-1),12,8)); xs=np.linspace(x0,x1,14); o.append(out(grid(np.array([[(x,yk,skin(x,yk,.02)),(x,yk*.8,.5*(zr+skin(x,yk))),(x,yk*.7,zr)] for x in xs])),(0,1,0)))
    ys=np.linspace(yk*.7,ye,14); [o.append(out(grid(np.array([[(x,y,skin(x,y,.02)),(x,y,zr)] for y in ys])),(s,0,0))) for x,s in ((x0,1),(x1,-1))]
    ring_=np.array(W._slot_poly(-.004)); ring_=np.r_[ring_,ring_[:1]]; hz=MT[2]+GM.get('head',.42); zu=lambda x,y: min(min(float(W.L.zq(max(y,ty.ROOT+.05)+d_,x,1.)) for d_ in ((0.,.09,.18,.27) if y<ty.ROOT+.6 else (0.,)))-.04,hz,zr if y<ye+.35 else 9.)
    inn=ring_[:,1].min()+.02; sx=ring_[ring_[:,1]<inn+.02][:,0]; s0,s1=sx.min()+.01,sx.max()-.01                                                                              # the tunnel is open towards the bay between s0 and s1
    in_=lambda y: any(a-(.06 if a<ty.ROOT+1 else 0)<=y<=b for a,b in W.BAYS); xw=lambda y: float(np.min(W.rear_wall(y)[0]))-.02 if in_(y) else 99.                                                     # the wall of the flap bay closes the tunnel at the rear; behind it only a floor strip above the skin
    zu_=zu; zu=lambda x,y: _low(x,y)+.016 if x>xw(y) else zu_(x,y); seg=[]
    for p,q in zip(ring_[:-1],ring_[1:]):
        if max(p[1],q[1])<inn or (p[0]>xw(p[1]) and q[0]>xw(q[1])): seg.append(None); continue
        seg.append([(p[0],p[1],_low(*p)+.012),(p[0],p[1],zu(*p)),(q[0],q[1],_low(*q)+.012),(q[0],q[1],zu(*q))])
    cx=Polygon(ring_); 
    for s in seg:
        if s is None: continue
        (px,py,_),(qx_,qy,_)=s[0],s[2]; m_=np.array([.5*(px+qx_),.5*(py+qy)]); nn=np.array([-(qy-py),qx_-px]); nn=nn/np.linalg.norm(nn); nn=nn if cx.contains(shapely.Point(m_+nn*.02)) else -nn; o.append(out(grid(np.array([[s[0],s[1]],[s[2],s[3]]])),(nn[0],nn[1],0)))
    b=cx.bounds; gx,gy=np.linspace(b[0],b[2],nq(16)),np.linspace(b[1],b[3],nq(22)); fn=lambda U,V: np.stack([U,V,np.vectorize(zu_)(U,V)],-1); fl_=lambda U,V: np.stack([U,V,np.vectorize(_low)(U,V)+.016],-1)
    yw=np.linspace(max(b[1],ty.ROOT+.03),b[3],24); yw=np.array([v for v in yw if in_(v) and cx.contains(shapely.Point(xw(v),v))])
    if len(yw)>1:
        aft=Polygon(np.r_[np.array([(xw(v),v) for v in yw]),[(b[2]+1,yw[-1]),(b[2]+1,yw[0])]]); o.append(out(trim(fn,gx,gy,cx.difference(aft).buffer(0)),(0,0,-1))); o.append(out(trim(fl_,gx,gy,cx.intersection(aft).buffer(0)),(0,0,-1)))
        o.append(out(grid(np.array([[(xw(v),v,_low(xw(v),v)+.016),(xw(v),v,zu_(xw(v),v))] for v in yw])),(-1,0,0)))
    else: o.append(out(trim(fn,gx,gy,cx),(0,0,-1)))
    lo_=lambda x: skin(x,ye,.02); xs_=min(max(ty.STRUTDOOR[0][0],x0+.05),s0); [o.append(out(grid(np.array([[(x,ye,lo_(x)),(x,ye,min(h_(x),zr))] for x in np.linspace(a_,b_,8)])),(0,-1,0))) for a_,b_,h_ in ((x0,xs_,lambda x: zr),(xs_,s0,lambda x: max(_join(x)[1]+.02,lo_(x)+.02)),(s1,x1,lambda x: zr)) if b_-a_>.01]                                        # over the front brace the wall only reaches up to the wing
    add('Fuselage','primer_bay',*o,*[bbox((x,.5*(yk+ye),zr-.045),(.035,ye-yk-.06,.09)) for x in np.linspace(x0+.30,x1-.30,9)],*[bbox((bm,y,zr-.035),(x1-x0-.05,.030,.07)) for y in (.62,1.25,min(1.88,ty.WELL.get('res',(1.45,1.90))[1]))],*[bbox((x+s*.03,y,.5*(zr+skin(x,y))),(.06,.035,zr-skin(x,y)-.10)) for x,s in ((x0,1),(x1,-1)) for y in np.linspace(.35,ye-.25,5)],*[bbox((x,yk+.03,.5*(zr+skin(x,yk))),(.035,.07,zr-skin(x,yk)-.10)) for x in np.linspace(x0+.4,x1-.4,8)],*[bbox((x,ye-.03,.5*(zr+lo_(x))),(.035,.06,zr-lo_(x)-.10)) for x in np.r_[np.linspace(x0+.25,s0-.15,3),np.linspace(s1+.2,x1-.2,3)]])
    add('Fuselage','steel',*[tube(np.array([(x0+.02,y,zr-.115-.010*i),(x1-.02,y,zr-.115-.010*i)]),r,8) for i,(y,r) in enumerate(((.30,.017),(.37,.012),(.44,.019),(ye-.30,.013),(ye-.22,.011)))],*[tube(np.array([(x0+.075,y,skin(x0,y,.14)),(x0+.075,y,zr-.05)]),.012,8) for y in (.95,1.05,1.75)]); add('Fuselage','cable',tube(np.array([(x0+.03,.20,zr-.40),(bm,.20,zr-.46),(x1-.03,.20,zr-.40)]),.022,8))
    add('Fuselage','gear_dark',cyl((x0+.22,.50,zr-.26),(x0+.22,1.25,zr-.26),.16,n=28),*([cyl((x1-.24,.45,zr-.28),(x1-.24,1.35,zr-.28),.19,n=28)] if sd>0 else [bbox((x1-.22,.90,zr-.26),(.30,.80,.36)),cyl((x0+.22,ty.WELL.get('res',(1.45,1.90))[0],zr-.24),(x0+.22,ty.WELL.get('res',(1.45,1.90))[1],zr-.24),.12,n=24)]))
