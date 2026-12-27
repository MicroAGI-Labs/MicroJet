"""Horizontal and vertical tail of the Boeing types (plan forms: ../shape.py).  Generator of ../../airbus/model/tail.py; new: tabs at the rear edge of the elevators, own foot angle of rudder and elevator."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from geom import *; from lift import *; import fuselage as fus
from fuselage import pspline
from wing import te_hole as _th, cut_runs as _cut
# ---------------- horizontal tail: s = y
import ty
_S=ty.S; _h,_v=_S.h,_S.v; _tx=_S.t['tx']; _vx=0. if _v['of'] in ('a330-200','a380-800') else _tx; H1=_h['b']/2; H0=getattr(ty,'STAB_ROOT',.62) if not ty.A380 else .9; _ht0=_h['tip'][0][0]                    # H1: half span, _ht0: start of the rounded tip
from wing import _smooth
_hy=np.unique(np.r_[np.linspace(H0,_ht0-.3,70),np.linspace(_ht0-.3,_ht0-.03,6)]); _hx=_smooth([(y,x+_tx) for y,x in _h['le']],.05,_hy); _ht_=np.array(_h['tip'],float); _hq=_ht_[1:-1][_ht_[1:-1,0]<H1-.02]; _he=(_ht_[-2,1]+.05,_ht_[-2,1]+.14) if len(_hq)==len(_ht_)-2 else (_hq[-1,1]+.36*(_ht_[-2,1]-_hq[-1,1]),_ht_[-2,1]); _hl=PchipInterpolator(np.r_[_hy,_hq[:,0],H1-.015,H1],np.r_[_hx,_hq[:,1]+_tx,_he[0]+_tx,_he[1]+_tx])
_hq=np.array(sorted([H0,_ht0,H1-.2])); _ht=PchipInterpolator(np.r_[_hq,H1],np.r_[[float(_S.hte(v)) for v in _hq],float(_S.hte(H1))-.02])
hc=lambda s:np.clip(s,H0,H1); hle=lambda s:_hl(hc(s)); hte=lambda s:_ht(hc(s)); _hz=lambda s:np.interp(s,[-1,40],[float(_S.hz(-1)),float(_S.hz(40))])
_htc=PchipInterpolator([H0,max(1.3,H0+.3),.42*H1,.83*H1,.93*H1,H1-.10,H1-.03,H1],[.107,.104,.100,.096,.092,.082,.060,.006])
HL=Lift(hle,hte,_hz,lambda s:_hz(s),lambda s:_htc(hc(s)),lambda s:0*np.asarray(s,float),H0,H1,sym=True,te_t=.006,uv=(0,.62,1,1))
def x_el(y): return _S.hel(y)
_ey=np.array(_h['elev'],float); EL=(float(_ey[0,0])+.05,min(float(_ey[-1,0]),_ht0-.1) if not getattr(ty,'HORN_E',None) else ty.HORN_E[3]); EK=-.125; STAB_PIV=(float(hle(H0+.6)+.62*(hte(H0+.6)-hle(H0+.6))),0,float(_hz(.6)))
# ---------------- fin: built as a lifting surface with span along Z  (x,span,h) -> (x,-h,span)
ZF=ty.CROWN; V0,V1=ZF-1.35,_v['top']; _vy=np.unique(np.r_[np.linspace(V0,V1-.75,80),np.linspace(V1-.75,V1-.20,10)]); _vp=[(z,x+_vx) for z,x in _v['le']]
_vf=[(z,x+_vx) for z,x in (_v['fillet'] or [(z-.05,float(_S.vle(z))-_vx-d) for z,d in ((2.80,1.75),(3.22,1.12),(3.73,.55),(4.62,.02))])]; _k=[p for p in _vp if p[0]>_vf[-1][0]+.3]; _vb=(_vf[1][1]-_vf[0][1])/(_vf[1][0]-_vf[0][0]); _pts=[(V0-.1,_vf[0][1]-_vb*(_vf[0][0]-V0+.1)*.55)]+_vf+[(z,float(_S.vle(z))) for z in np.r_[np.linspace(_vf[-1][0]+.5,V1-.3,6),V1-.18]]
_vx0=PchipInterpolator(*np.array(sorted(_pts)).T)(_vy); _cr=float(_S.vle(V1-.16)); _vl=PchipInterpolator(np.r_[_vy,V1-np.array([.16,.10,.06,.03,.01,0.])],np.r_[_vx0,_cr+np.array([0.,.055,.10,.165,.27,.46])])          # rounding of the tip as drawn
vc=lambda s:np.clip(s,V0,V1); vle=lambda s:_vl(vc(s)); vte=lambda s:_S.vte(vc(s))
_ft=sorted(ty.FIN_T); _fz=np.array([z for z,_ in _ft]); _fw=np.array([t for _,t in _ft]); _k=(_fz>ZF+.2)&(_fz<V1-.25); _vt=PchipInterpolator(np.r_[V0,ZF-.1,_fz[_k],V1-.12,V1-.03,V1],np.r_[_fw[0]*.86,_fw[0],_fw[_k],_fw[-1]*.84,_fw[-1]*.56,.02])                 # absolute thickness out of the front view
def x_ru(z): return _S.vhi(z)
HR,HE=getattr(ty,'HORN_R',None),getattr(ty,'HORN_E',None)                    # balance horns ahead of the hinge line: from, to, length;  elevator also: end of the elevator outboard of the horn
x_rh=lambda z: x_ru(z)-HR[2]
x_eh=lambda y: x_el(y)-HE[2]
def _face(L,xa,ca,cb,s0,k0=1.):
    """wall at span s0 between two cove lines: ca the forward one, cb the one of the hinge line"""
    a,qa,_=ca(s0); b,qb,_=cb(s0); n=12; x=np.r_[np.linspace(a[0],b[0],n),b[1:-1],np.linspace(b[-1],a[-1],n),a[::-1][1:-1]]; q=np.r_[np.ones(n),qb[1:-1],np.zeros(n),qa[::-1][1:-1]]; return cap_loop(L.pt(x,np.full(len(x),s0),q))
def _hornhole(L,xh,le,te,a,b,up):
    y=np.linspace(a,b,14); return Polygon(np.r_[np.c_[y,L.t_of(xh(y),y,up)],[(b,1.02 if up else -1.02),(a,1.02 if up else -1.02)]]).buffer(0)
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
def _tabf(y): return float(_h['tab'][2]) if np.ndim(y)==0 else np.full(np.shape(y),float(_h['tab'][2]))              # share of the elevator chord ahead of the tab
def build(sc):
    AN=[]
    # ---- fin
    zr=float(np.interp(float(_S.vhi(ZF)),np.linspace(fus.XE-14,fus.XE,60),fus.z_top(np.linspace(fus.XE-14,fus.XE,60))))+.10; zr=getattr(ty,'RUD_Z0',zr); g=.006; k=getattr(ty,'RUD_K',-.074) if not ty.A380 else -.10          # RUD_Z0, RUD_K: lower edge of the rudder, its slope
    def hole(up):
        zt=HR[0]-g if HR else V1+.01; z=np.linspace(zr-g*2,zt,70); t=FL.t_of(x_ru(z),z,up); e=1.02 if up else -1.02; f=np.linspace(0,1,14)[1:]; x0=x_ru(zr); d=np.linspace(0,vte(zr)-x0+.02,14)[1:]; zz=zr-2*g+k*d; xx=x_ru(zz)+d; tb=np.clip(np.sqrt(np.clip((xx-vle(zz))/(vte(zz)-vle(zz)),0,1.05)),0,1.02)*(1 if up else -1)
        top=np.c_[[zt,zt],[t[-1],e]]; r=np.vstack([np.c_[z,t],top[1:],[[zz[-1],e]],np.c_[zz,tb][::-1]]); P_=Polygon(np.c_[FL.s_of(r[:,0],r[:,1]),r[:,1]]).buffer(0); return P_ if not HR else P_.union(_hornhole(FL,x_rh,vle,vte,HR[0]-g-1e-4,HR[1]+g,up)).buffer(0)
    ss=np.unique(np.r_[V0+(ZR-V0)*np.linspace(0,1,nq(24))**1.5,np.linspace(ZR,V1-1.,nq(24)),np.linspace(V1-1.,V1-.12,nq(16)),V1-np.array([.12,.09,.065,.045,.03,.018,.008,0])]); t=np.linspace(0,1,nq(44)); t=np.r_[-t[::-1],t[1:]]
    m=FL.skin(ss,t,[hole(True),hole(False)]); m=m if m.N[m.P[:,1]>.12][:,1].mean()>0 else m.flip(); sc.add('Fin','paint_tail',m,parent='Fuselage')
    runs,cove,_=hinge_control(FL,x_ru,None,uvmat='paint_tail')
    zz=np.linspace(zr-.02,HR[0]-g,nq(40)) if HR else np.r_[np.linspace(zr-.02,V1-.12,nq(40)),V1-np.array([.09,.06,.03,.01,0])]; P=np.array([FL.pt(cove(z)[0],z,*cove(z)[1:]) for z in zz]); c=grid(P); c=c if c.N[:,0].mean()>0 else c.flip(); sc.add('Fin','tail_cove',c)
    def al(y): x,q,_=cove(y); u=np.linspace(x_ru(y),vte(y),12); return np.r_[u,u[::-1],x[::-1][1:-1]],np.r_[u*0+1,u*0,q[::-1][1:-1]],0.
    x,q,dz=np.broadcast_arrays(*al(zr-2*g)); xs,ys=FL.skewed(x,zr-2*g,k,x_ru); cp=cap_loop(FL.pt(xs,ys,q,dz)); sc.add('Fin','tail_cove',cp if cp.N[0][2]>0 else cp.flip())
    if HR:                                                                   # recess of the balance horn, underside of the fixed tip cap
        hr_,hc_,_=hinge_control(FL,x_rh,None,uvmat='paint_tail'); w=grid(np.array([FL.pt(hc_(z)[0],z,*hc_(z)[1:]) for z in np.linspace(HR[0]-g,HR[1]+g,nq(8))])); w=w if w.N[:,0].mean()>0 else w.flip(); f1=_face(FL,None,hc_,cove,HR[0]-g); f1=f1 if f1.N[0][2]>0 else f1.flip()
        x_,q_,_=hc_(HR[1]+g); u_=np.linspace(x_[0],vte(HR[1]+g),14); xx=np.r_[u_,u_[::-1],x_[::-1][1:-1]]; f2=cap_loop(FL.pt(xx,np.full(len(xx),HR[1]+g),np.r_[u_*0+1,u_*0,q_[::-1][1:-1]])); f2=f2 if f2.N[0][2]<0 else f2.flip(); sc.add('Fin','tail_cove',join([w,f1,f2]))
        for kk,mm in FL.loft(hr_,np.linspace(HR[0],HR[1],nq(10)),xref=x_rh,capmat='paint_tail').items(): sc.add('Rudder',kk,mm,parent='Fin')
    ZS=_v.get('split'); ZE=HR[0] if HR else V1                      # ZS: joint between lower and upper rudder
    for nm,za,zb in ((('RudderLwr',zr,ZS-.010),('Rudder',ZS+.010,ZE)) if ZS else (('Rudder',zr,ZE),)):
      zq_=np.r_[np.linspace(za,V1-.12,nq(44)),V1-np.array([.09,.065,.045,.03,.018,.008,.0005])] if zb==V1 else np.linspace(za,zb,nq(24)); sk_=(lambda f:k*(1-f)) if za==zr else None
      if _v.get('tab') and not ty.A380 and (nm=='Rudder' or ZS):               # tab in the lower part of the rear edge, turns with the rudder;  a divided rudder has one in each half
        t1=min(_v['tab'][1],zb-.004); nt='RudderTab'+nm[6:]; x_t=lambda z: vte(z)-(1-_v['tab'][2])*(vte(z)-x_ru(z)); d={}; mrg=lambda q:[d.setdefault(kk,[]).append(m_) for kk,m_ in q.items()]; mrg(FL.loft(_cut(runs,x_ru,x_t,FL,'paint_tail','tail_cove'),np.linspace(za,t1,nq(24)),skew=sk_,xref=x_ru,capmat='tail_cove')); np.sum(zq_>t1+.05) and mrg(FL.loft(runs,np.r_[t1+.004,zq_[zq_>t1+.05]],skew=None,xref=x_ru,capmat='tail_cove')); d={kk:join(v_) for kk,v_ in d.items()}
        tr,_,_=hinge_control(FL,x_t,None,n_c=8,gap=.004,uvmat='paint_tail'); [sc.add(nt,kk,mm,parent=nm) for kk,mm in FL.loft(tr,np.linspace(za+.002,t1-.006,nq(24)),skew=sk_,xref=x_ru,capmat='tail_cove').items()]; P_,v_=hinge_axis(FL,x_t,za+.1,t1); TABS=dict(node=nt,type='rotate',axis=[round(float(v),6) for v in v_],pivot=[round(float(v),4) for v in P_],prop='surf/rudder',factor=ty.RUD_TAB_GEAR); AN.append(TABS)
      else: d=FL.loft(runs,zq_,skew=sk_,xref=x_ru,capmat='tail_cove')
      for kk,mm in d.items(): sc.add(nm,kk,mm,parent='Fin')
      A,u=hinge_axis(FL,x_ru,zr,HR[1] if HR else V1-.1); AN.append(dict(node=nm,type='rotate',axis=[round(float(v),6) for v in u],pivot=[round(float(v),4) for v in A],prop='surf/rudder',factor=1.))
    # ---- stabilisers
    def eh(up): 
        y=np.linspace(EL[0]-g,EL[1]+g,60); t=HL.t_of(x_el(y),y,up); e=1.02 if up else -1.02; dm=float(hte(EL[0])-x_el(EL[0]))+.25; d=np.linspace(0,dm,14)[1:]; yy=EL[0]-g+EK*d; xx=x_el(yy)+d; tb=np.clip(np.sqrt(np.clip((xx-hle(yy))/(hte(yy)-hle(yy)),0,1.05)),0,1.02)*(1 if up else -1)
        return Polygon(np.vstack([np.c_[y,t],[(y[-1],e),(yy[-1],e)],np.c_[yy,tb][::-1]])).buffer(0) if not HE else Polygon(np.vstack([np.c_[y,t],[(y[-1],e),(yy[-1],e)],np.c_[yy,tb][::-1]])).buffer(0).union(_hornhole(HL,x_eh,hle,hte,HE[0]-g,HE[1]+g,up)).buffer(0)
    ss=np.unique(np.r_[np.linspace(H0,_ht0-.35,nq(34)),np.linspace(_ht0-.35,H1-.1,nq(30)),H1-np.array([.1,.075,.055,.04,.028,.017,.008,0])]); S=HL.skin(ss,t,[eh(True),eh(False)]); S=S if S.N[S.P[:,2]>_hz(S.P[:,1])+.1][:,2].mean()>0 else S.flip()
    runs,cove,_=hinge_control(HL,x_el,None,uvmat='paint_tail'); P=np.array([HL.pt(cove(y)[0],y,*cove(y)[1:]) for y in np.linspace(EL[0]-g,EL[1]+g,nq(30))]); C=grid(P); C=C if C.N[:,0].mean()>0 else C.flip(); cs=[C]
    if HE:
        hr_,hc_,_=hinge_control(HL,x_eh,None,uvmat='paint_tail'); w=grid(np.array([HL.pt(hc_(y)[0],y,*hc_(y)[1:]) for y in np.linspace(HE[0]-g,HE[1]+g,nq(8))])); w=w if w.N[:,0].mean()>0 else w.flip(); f1,f2=(_face(HL,None,hc_,cove,y) for y in (HE[0]-g,HE[1]+g)); cs+=[w,f1 if f1.N[0][1]>0 else f1.flip(),f2 if f2.N[0][1]<0 else f2.flip()]
    def ae(y): x,q,_=cove(y); u=np.linspace(x_el(y),hte(y),12); return np.r_[u,u[::-1],x[::-1][1:-1]],np.r_[u*0+1,u*0,q[::-1][1:-1]],0.
    cs+=[HL.rib(ae,EL[0]-g,EK,x_el,1),HL.rib(ae,EL[1]+g,0,x_el,-1)]; EM=_h.get('split'); ES=[('Elevator',EL[0],EM-.008),('ElevatorOutbd',EM+.008,EL[1])] if EM else [('Elevator',*EL)]
    TB=_h.get('tab'); ED=[]; x_t=(lambda y: hte(y)-(1-_tabf(y))*(hte(y)-x_el(y))) if TB else None
    for n_,a,b in ES:
        sk=(lambda f:EK*(1-f)) if a==EL[0] else None; y=np.linspace(a,b,nq(30))
        if not TB: ED.append((n_,HL.loft(runs,y,skew=sk,xref=x_el,capmat='tail_cove'),hinge_axis(HL,x_el,a,b),None,1.)); continue
        # elevator in two strips: with the tab cut out of its rear edge and, outboard, the whole section
        t0,t1=max(a,TB[0]),min(b,TB[1]); E={}; mrg=lambda d:[E.setdefault(k,[]).append(m) for k,m in d.items()]; in_=t0>a+.10; in_ and mrg(HL.loft(runs,np.linspace(a,t0-.004,nq(12)),skew=sk,xref=x_el,capmat='tail_cove')); mrg(HL.loft(_cut(runs,x_el,x_t,HL,'paint_tail','tail_cove'),np.linspace(t0 if in_ else a,t1,nq(24)),skew=None if in_ else sk,xref=x_el,capmat='tail_cove')); [mrg(HL.loft(rr,np.linspace(ya,yb,nq(nn)),skew=None,xref=xr,capmat='tail_cove')) for rr,xr,ya,yb,nn in (((runs,x_el,t1+.004,HE[0],14),(hr_,x_eh,HE[0],HE[1],6),(runs,x_el,HE[1],b,5)) if HE else ((runs,x_el,t1+.004,b,14),)) if yb-ya>.05]
        tr,_,_=hinge_control(HL,x_t,None,n_c=8,gap=.004,uvmat='paint_tail'); ED.append((n_,{k:join(v) for k,v in E.items()},hinge_axis(HL,x_el,a,b),None,1.)); ED.append((n_.replace('Elevator','ElevatorTab'),HL.loft(tr,np.linspace((t0 if in_ else a)+.002,t1-.006,nq(24)),skew=None if in_ else sk,xref=x_el,capmat='tail_cove'),hinge_axis(HL,x_t,t0,t1),n_,ty.ELEV_TAB_GEAR))
    for sd,l in ((1,'R'),(-1,'L')):
        f=(lambda m:m) if sd>0 else (lambda m:m.mirror()); n='Stab'+l; sc.add(n,'paint_tail',f(S),parent='Fuselage'); sc.add(n,'tail_cove',f(join(cs)))
        AN.append(dict(node=n,type='rotate',axis=[0,1,0],pivot=list(STAB_PIV),prop='surf/stab',factor=-1.))
        for n_,E,(A,u),up_,gr in ED:
            for kk,mm in E.items(): sc.add(n_+l,kk,f(mm),parent=up_+l if up_ else n)
            ax=u if sd>0 else u*[-1,1,-1]; AN.append(dict(node=n_+l,type='rotate',axis=[round(float(v),6) for v in ax],pivot=[round(float(v),4) for v in A*[1,sd,1]],prop='surf/elevator-'+l.lower(),factor=gr))
    return AN
