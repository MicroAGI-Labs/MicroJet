"""Horizontal and vertical tail of the A330, A340 and A380 family (plan forms: ../shape.py)."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from geom import *; from lift import *; import fuselage as fus
from fuselage import pspline
from wing import te_hole as _th
# ---------------- horizontal tail: s = y
import ty
_S=ty.S; _h,_v=_S.h,_S.v; _tx=_S.t['tx']; _vx=0. if _v['of'] in ('a330-200','a380-800') else _tx; H1=_h['b']/2; H0=.62 if not ty.A380 else .9; _ht0=_h['tip'][0][0]                    # H1: half span, _ht0: start of the rounded tip
from wing import _smooth
_hy=np.unique(np.r_[np.linspace(H0,_ht0-.3,70),np.linspace(_ht0-.3,_ht0-.03,6)]); _hx=_smooth([(y,x+_tx) for y,x in _h['le']],.05,_hy); _ht_=np.array(_h['tip'],float); _hl=PchipInterpolator(np.r_[_hy,_ht_[1:-1,0],H1-.015,H1],np.r_[_hx,_ht_[1:-1,1]+_tx,.35*_ht_[-2,1]+.65*_ht_[-1,1]+_tx-.12,_ht_[-1,1]+_tx-.30])
_ht=PchipInterpolator([H0,_ht0,H1-.2,H1],[float(_S.hte(H0)),float(_S.hte(_ht0)),float(_S.hte(H1-.2)),float(_S.hte(H1))-.02])
hc=lambda s:np.clip(s,H0,H1); hle=lambda s:_hl(hc(s)); hte=lambda s:_ht(hc(s)); _hz=lambda s:np.interp(s,[-1,40],[float(_S.hz(-1)),float(_S.hz(40))])
_htc=PchipInterpolator([H0,1.3,.42*H1,.83*H1,.93*H1,H1-.10,H1-.03,H1],[.107,.104,.100,.096,.092,.082,.060,.006])
HL=Lift(hle,hte,_hz,lambda s:_hz(s),lambda s:_htc(hc(s)),lambda s:0*np.asarray(s,float),H0,H1,sym=True,te_t=.006,uv=(0,.62,1,1))
def x_el(y): return _S.hel(y)
_ey=np.array(_h['elev'],float); EL=(float(_ey[0,0])+.05,min(float(_ey[-1,0]),_ht0-.1)); EK=-.125; STAB_PIV=(float(hle(H0+.6)+.62*(hte(H0+.6)-hle(H0+.6))),0,float(_hz(.6)))
# ---------------- fin: built as a lifting surface with span along Z  (x,span,h) -> (x,-h,span)
ZF=ty.CROWN; V0,V1=ZF-1.35,_v['top']; _vy=np.unique(np.r_[np.linspace(V0,V1-.75,80),np.linspace(V1-.75,V1-.45,6)]); _vp=[(z,x+_vx) for z,x in _v['le']]
_vf=[(z,x+_vx) for z,x in (_v['fillet'] or [(z-.05,float(_S.vle(z))-_vx-d) for z,d in ((2.80,1.75),(3.22,1.12),(3.73,.55),(4.62,.02))])]; _k=[p for p in _vp if p[0]>_vf[-1][0]+.3]; _vb=(_vf[1][1]-_vf[0][1])/(_vf[1][0]-_vf[0][0]); _pts=[(V0-.1,_vf[0][1]-_vb*(_vf[0][0]-V0+.1)*.55)]+_vf+[(z,float(_S.vle(z))) for z in np.linspace(_vf[-1][0]+.5,V1-.3,6)]
_vx0=PchipInterpolator(*np.array(sorted(_pts)).T)(_vy); _cr=float(_S.vle(V1)); _vl=PchipInterpolator(np.r_[_vy,V1-.30,V1-.16,V1-.07,V1-.02,V1],np.r_[_vx0,_cr-.22,_cr+.02,_cr+.30,_cr+.62,_cr+1.0])
vc=lambda s:np.clip(s,V0,V1); vle=lambda s:_vl(vc(s)); vte=lambda s:_S.vte(vc(s))
_vt=PchipInterpolator([V0,ZF-.1,ZF+.5,ZF+2.2,.70*V1,.94*V1,V1-.12,V1-.03,V1],np.array([.60,.78,.80,.70,.50,.35,.29,.20,.02])*(1.45 if ty.A380 else 1.))           # absolute thickness (front view: .82 m at the foot, .30 m at the top)
def x_ru(z): return _S.vhi(z)
ZW=ZF+1.4
_zero=lambda s:0*np.asarray(s,float)
def _zf(x,y): x=np.asarray(x,float); p=fus.phi_at_y(x,np.clip(np.abs(y),1e-4,None),True); return fus.z_mid(x)+fus.radius(x,p)*np.cos(np.radians(p))
FR=.16
def _vfil(z,x,xc,zu,zl):
    if not np.any(z<ZW): return zu,zl
    sh=np.broadcast_shapes(np.shape(z),np.shape(x),np.shape(zu)); z,x,xc,zu,zl=(np.array(np.broadcast_to(v,sh),float) for v in (z,x,xc,zu,zl)); m=z<ZW; r=FR*np.minimum(1,np.sqrt(xc[m]/.06)); d=np.clip((z[m]-_zf(x[m],np.abs(zu[m])+r)+.03)/np.maximum(r,1e-6),0,1); k=r*(1-np.sqrt(np.clip(1-(1-d)**2,0,1))); zu[m]+=k; zl[m]-=k; return zu,zl
FL=Lift(vle,vte,_zero,_zero,lambda s:_vt(vc(s))/(vte(s)-vle(s)),_zero,V0,V1,sym=True,te_t=.008,fillet=_vfil,uv=(0,0,1,.62))
_p0=FL.pt
def _fp(x,y,q,dz=0.): P=_p0(x,y,q,dz); return np.stack([P[...,0],-P[...,2],P[...,1]],-1)
FL.pt=_fp
def _roots(L,zt,s1,surf,rf,lo,hi):
    t=np.linspace(-1,1,801); s=np.full(t.shape,lo*.5+hi*.5)
    for _ in range(90): x=L.le(s)+(L.te(s)-L.le(s))*t*t; h=np.abs(L.tc(s)*thick(t*t)*(L.te(s)-L.le(s))); s=.6*s+.4*np.clip(surf(x,h+rf*np.minimum(1,np.abs(t)/.245))-.03,lo,hi)
    from scipy.ndimage import gaussian_filter1d
    return t,gaussian_filter1d(s,3,mode='nearest')
ZR=ZF+1.6; _ft,_fs=_roots(FL,None,ZR,_zf,FR,V0+.02,ZF+.8); FL.root=(ZR,lambda t:np.interp(t,_ft,_fs))
def _hs(x,h):      # body side at the stabiliser root
    return fus.y_side(x,np.clip(float(_hz(H0+.4))+0*x,.5,1.9))
def build(sc):
    AN=[]
    # ---- fin
    zr=float(np.interp(float(_S.vhi(ZF)),np.linspace(fus.XE-14,fus.XE,60),fus.z_top(np.linspace(fus.XE-14,fus.XE,60))))+.10; g=.006; k=-.074 if not ty.A380 else -.10
    def hole(up):
        z=np.linspace(zr-g*2,V1+.01,70); t=FL.t_of(x_ru(z),z,up); e=1.02 if up else -1.02; f=np.linspace(0,1,14)[1:]; x0=x_ru(zr); d=np.linspace(0,vte(zr)-x0+.02,14)[1:]; zz=zr-2*g+k*d; xx=x_ru(zz)+d; tb=np.clip(np.sqrt(np.clip((xx-vle(zz))/(vte(zz)-vle(zz)),0,1.05)),0,1.02)*(1 if up else -1)
        top=np.c_[[V1+.01,V1+.01],[t[-1],e]]; r=np.vstack([np.c_[z,t],top[1:],[[zz[-1],e]],np.c_[zz,tb][::-1]]); return Polygon(np.c_[FL.s_of(r[:,0],r[:,1]),r[:,1]]).buffer(0)
    ss=np.unique(np.r_[V0+(ZR-V0)*np.linspace(0,1,nq(24))**1.5,np.linspace(ZR,V1-1.,nq(24)),np.linspace(V1-1.,V1-.12,nq(16)),V1-np.array([.12,.09,.065,.045,.03,.018,.008,0])]); t=np.linspace(0,1,nq(44)); t=np.r_[-t[::-1],t[1:]]
    m=FL.skin(ss,t,[hole(True),hole(False)]); m=m if m.N[m.P[:,1]>.12][:,1].mean()>0 else m.flip(); sc.add('Fin','paint_tail',m,parent='Fuselage')
    runs,cove,_=hinge_control(FL,x_ru,None,uvmat='paint_tail')
    zz=np.r_[np.linspace(zr-.02,V1-.12,nq(40)),V1-np.array([.09,.06,.03,.01,0])]; P=np.array([FL.pt(cove(z)[0],z,*cove(z)[1:]) for z in zz]); c=grid(P); c=c if c.N[:,0].mean()>0 else c.flip(); sc.add('Fin','tail_cove',c)
    def al(y): x,q,_=cove(y); u=np.linspace(x_ru(y),vte(y),12); return np.r_[u,u[::-1],x[::-1][1:-1]],np.r_[u*0+1,u*0,q[::-1][1:-1]],0.
    x,q,dz=np.broadcast_arrays(*al(zr-2*g)); xs,ys=FL.skewed(x,zr-2*g,k,x_ru); cp=cap_loop(FL.pt(xs,ys,q,dz)); sc.add('Fin','tail_cove',cp if cp.N[0][2]>0 else cp.flip())
    ZS=zr+.44*(V1-zr) if ty.A380 else None
    for nm,za,zb in ((('RudderLwr',zr,ZS-.012),('Rudder',ZS+.012,V1)) if ty.A380 else (('Rudder',zr,V1),)):
      zq_=np.r_[np.linspace(za,V1-.12,nq(44)),V1-np.array([.09,.065,.045,.03,.018,.008,.0005])] if zb==V1 else np.linspace(za,zb,nq(24)); d=FL.loft(runs,zq_ if 1 else np.r_[np.linspace(zr,V1-.12,nq(44)),V1-np.array([.09,.065,.045,.03,.018,.008,.0005])],skew=(lambda f:k*(1-f)) if za==zr else None,xref=x_ru,capmat='tail_cove')
      for kk,mm in d.items(): sc.add(nm,kk,mm,parent='Fin')
      A,u=hinge_axis(FL,x_ru,zr,V1-.1); AN.append(dict(node=nm,type='rotate',axis=[round(float(v),6) for v in u],pivot=[round(float(v),4) for v in A],prop='surf/rudder',factor=1.))
    # ---- stabilisers
    def eh(up): 
        y=np.linspace(EL[0]-g,EL[1]+g,60); t=HL.t_of(x_el(y),y,up); e=1.02 if up else -1.02; dm=float(hte(EL[0])-x_el(EL[0]))+.25; d=np.linspace(0,dm,14)[1:]; yy=EL[0]-g+EK*d; xx=x_el(yy)+d; tb=np.clip(np.sqrt(np.clip((xx-hle(yy))/(hte(yy)-hle(yy)),0,1.05)),0,1.02)*(1 if up else -1)
        return Polygon(np.vstack([np.c_[y,t],[(y[-1],e),(yy[-1],e)],np.c_[yy,tb][::-1]])).buffer(0)
    ss=np.unique(np.r_[np.linspace(H0,_ht0-.35,nq(34)),np.linspace(_ht0-.35,H1-.1,nq(30)),H1-np.array([.1,.075,.055,.04,.028,.017,.008,0])]); S=HL.skin(ss,t,[eh(True),eh(False)]); S=S if S.N[S.P[:,2]>_hz(S.P[:,1])+.1][:,2].mean()>0 else S.flip()
    runs,cove,_=hinge_control(HL,x_el,None,uvmat='paint_tail'); P=np.array([HL.pt(cove(y)[0],y,*cove(y)[1:]) for y in np.linspace(EL[0]-g,EL[1]+g,nq(30))]); C=grid(P); C=C if C.N[:,0].mean()>0 else C.flip(); cs=[C]
    def ae(y): x,q,_=cove(y); u=np.linspace(x_el(y),hte(y),12); return np.r_[u,u[::-1],x[::-1][1:-1]],np.r_[u*0+1,u*0,q[::-1][1:-1]],0.
    cs+=[HL.rib(ae,EL[0]-g,EK,x_el,1),HL.rib(ae,EL[1]+g,0,x_el,-1)]; EM=EL[0]+.47*(EL[1]-EL[0]); ES=[('Elevator',EL[0],EM-.01),('ElevatorOutbd',EM+.01,EL[1])] if ty.A380 else [('Elevator',*EL)]; ED=[(n_,HL.loft(runs,np.linspace(a,b,nq(30)),skew=(lambda f:EK*(1-f)) if a==EL[0] else None,xref=x_el,capmat='tail_cove'),hinge_axis(HL,x_el,a,b)) for n_,a,b in ES]
    for sd,l in ((1,'R'),(-1,'L')):
        f=(lambda m:m) if sd>0 else (lambda m:m.mirror()); n='Stab'+l; sc.add(n,'paint_tail',f(S),parent='Fuselage'); sc.add(n,'tail_cove',f(join(cs)))
        AN.append(dict(node=n,type='rotate',axis=[0,1,0],pivot=list(STAB_PIV),prop='surf/stab',factor=-1.))
        for n_,E,(A,u) in ED:
            for kk,mm in E.items(): sc.add(n_+l,kk,f(mm),parent=n)
            ax=u if sd>0 else u*[-1,1,-1]; AN.append(dict(node=n_+l,type='rotate',axis=[round(float(v),6) for v in ax],pivot=[round(float(v),4) for v in A*[1,sd,1]],prop='surf/elevator-'+l.lower(),factor=1.))
    return AN
