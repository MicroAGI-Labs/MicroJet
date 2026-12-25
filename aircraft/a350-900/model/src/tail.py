"""Horizontal and vertical tail (planform from the scaled plan / side views)."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from geom import *; from lift import *; import fuselage as fus
from fuselage import pspline
from wing import te_hole as _th
# ---------------- horizontal tail: s = y
H0,H1=.62,9.60
_hl=pspline([.62,1.1,1.5,2,3,4,5,6,7,8,8.28,8.46,8.61,8.75,8.87,8.97,9.05,9.125,9.20,9.27,9.345,9.42,9.49,9.55,9.60],[57.58,57.95,58.255,58.64,59.40,60.16,60.925,61.69,62.45,63.215,63.44,63.61,63.79,63.97,64.15,64.33,64.51,64.70,64.89,65.10,65.44,65.80,66.16,66.45,66.70],[.62,3,6,7.8,8.3,8.7,9.0,9.25,9.45,9.60],2e-6)
_ht=pspline([.62,1.1,2,3,4,5,6,7,8,8.6,8.8,9.0,9.2,9.40,9.60],[63.52,63.69,64.03,64.385,64.745,65.105,65.465,65.825,66.185,66.40,66.475,66.55,66.63,66.70,66.775],[.62,3,6,8,9,9.60],1e-5)
hc=lambda s:np.clip(s,H0,H1); hle=lambda s:_hl(hc(s)); hte=lambda s:_ht(hc(s)); _hz=lambda s:1.17+(np.asarray(s,float)-1.3)*.1172
_htc=PchipInterpolator([H0,1.3,4,8,8.9,H1-.10,H1-.03,H1],[.107,.104,.100,.096,.092,.082,.060,.006])
HL=Lift(hle,hte,_hz,lambda s:_hz(s),lambda s:_htc(hc(s)),lambda s:0*np.asarray(s,float),H0,H1,sym=True,te_t=.006,uv=(0,.62,1,1))
def x_el(y): return np.interp(y,[.62,1,2,3,4,5,6,7,8,8.4,9.4],[61.74,61.94,62.42,62.90,63.38,63.855,64.33,64.80,65.29,65.485,65.97])
EL=(.985,8.58); EK=-.125; STAB_PIV=(61.8,0,1.15)
# ---------------- fin: built as a lifting surface with span along Z  (x,span,h) -> (x,-h,span)
V0,V1=1.55,11.50
_vl=pspline([1.55,2.2,2.5,2.82,3.0,3.15,3.3,3.78,4.8,5.83,6.86,7.90,8.93,9.99,10.6,10.9,11.1,11.25,11.36,11.44,11.485,11.50],[51.6,52.95,53.52,54.1,54.50,54.92,55.33,55.99,56.99,57.99,58.99,59.99,60.99,61.99,62.60,62.92,63.19,63.47,63.78,64.12,64.52,64.95],[1.55,2.4,2.9,3.2,3.6,4.4,6,9,10.5,11.0,11.25,11.4,11.50],1e-6)
vc=lambda s:np.clip(s,V0,V1); vle=lambda s:_vl(vc(s)); vte=lambda s:62.24+(vc(s)-2.12)*(66.56-62.24)/(11.49-2.12)
_vt=PchipInterpolator([V0,2.8,3.3,5,8,10.8,V1-.12,V1-.03,V1],[.60,.78,.80,.70,.50,.35,.29,.20,.02])           # absolute thickness
def x_ru(z): return 59.78+(np.asarray(z,float)-2.31)*(65.50-59.78)/(11.49-2.31)
_zero=lambda s:0*np.asarray(s,float)
def _zf(x,y): x=np.asarray(x,float); p=fus.phi_at_y(x,np.clip(np.abs(y),1e-4,None),True); return fus.z_mid(x)+fus.radius(x,p)*np.cos(np.radians(p))
FR=.16
def _vfil(z,x,xc,zu,zl):
    if not np.any(z<4.0): return zu,zl
    sh=np.broadcast_shapes(np.shape(z),np.shape(x),np.shape(zu)); z,x,xc,zu,zl=(np.array(np.broadcast_to(v,sh),float) for v in (z,x,xc,zu,zl)); m=z<4.0; r=FR*np.minimum(1,np.sqrt(xc[m]/.06)); d=np.clip((z[m]-_zf(x[m],np.abs(zu[m])+r)+.03)/np.maximum(r,1e-6),0,1); k=r*(1-np.sqrt(np.clip(1-(1-d)**2,0,1))); zu[m]+=k; zl[m]-=k; return zu,zl
FL=Lift(vle,vte,_zero,_zero,lambda s:_vt(vc(s))/(vte(s)-vle(s)),_zero,V0,V1,sym=True,te_t=.008,fillet=_vfil,uv=(0,0,1,.62))
_p0=FL.pt
def _fp(x,y,q,dz=0.): P=_p0(x,y,q,dz); return np.stack([P[...,0],-P[...,2],P[...,1]],-1)
FL.pt=_fp
def _roots(L,zt,s1,surf,rf,lo,hi):
    t=np.linspace(-1,1,801); s=np.full(t.shape,lo*.5+hi*.5)
    for _ in range(90): x=L.le(s)+(L.te(s)-L.le(s))*t*t; h=np.abs(L.tc(s)*thick(t*t)*(L.te(s)-L.le(s))); s=.6*s+.4*np.clip(surf(x,h+rf*np.minimum(1,np.abs(t)/.245))-.03,lo,hi)
    from scipy.ndimage import gaussian_filter1d
    return t,gaussian_filter1d(s,3,mode='nearest')
_ft,_fs=_roots(FL,None,4.2,_zf,FR,V0+.02,3.4); FL.root=(4.2,lambda t:np.interp(t,_ft,_fs))
def _hs(x,h):      # body side at the stabiliser root
    return fus.y_side(x,np.clip(1.10+0*x,.5,1.9))
def build(sc):
    AN=[]
    # ---- fin
    zr=2.36; g=.006; k=-.074
    def hole(up):
        z=np.linspace(zr-g*2,V1+.01,70); t=FL.t_of(x_ru(z),z,up); e=1.02 if up else -1.02; f=np.linspace(0,1,14)[1:]; x0=x_ru(zr); d=np.linspace(0,vte(zr)-x0+.02,14)[1:]; zz=zr-2*g+k*d; xx=x_ru(zz)+d; tb=np.clip(np.sqrt(np.clip((xx-vle(zz))/(vte(zz)-vle(zz)),0,1.05)),0,1.02)*(1 if up else -1)
        top=np.c_[[V1+.01,V1+.01],[t[-1],e]]; r=np.vstack([np.c_[z,t],top[1:],[[zz[-1],e]],np.c_[zz,tb][::-1]]); return Polygon(np.c_[FL.s_of(r[:,0],r[:,1]),r[:,1]]).buffer(0)
    ss=np.unique(np.r_[V0+(4.2-V0)*np.linspace(0,1,nq(20))**1.5,np.linspace(4.2,10.5,nq(24)),np.linspace(10.5,V1-.12,nq(14)),V1-np.array([.12,.09,.065,.045,.03,.018,.008,0])]); t=np.linspace(0,1,nq(44)); t=np.r_[-t[::-1],t[1:]]
    m=FL.skin(ss,t,[hole(True),hole(False)]); m=m if m.N[m.P[:,1]>.15][:,1].mean()>0 else m.flip(); sc.add('Fin','paint_tail',m,parent='Fuselage')
    runs,cove,_=hinge_control(FL,x_ru,None,uvmat='paint_tail')
    zz=np.r_[np.linspace(zr-.02,V1-.12,nq(40)),V1-np.array([.09,.06,.03,.01,0])]; P=np.array([FL.pt(cove(z)[0],z,*cove(z)[1:]) for z in zz]); c=grid(P); c=c if c.N[:,0].mean()>0 else c.flip(); sc.add('Fin','tail_cove',c)
    def al(y): x,q,_=cove(y); u=np.linspace(x_ru(y),vte(y),12); return np.r_[u,u[::-1],x[::-1][1:-1]],np.r_[u*0+1,u*0,q[::-1][1:-1]],0.
    x,q,dz=np.broadcast_arrays(*al(zr-2*g)); xs,ys=FL.skewed(x,zr-2*g,k,x_ru); cp=cap_loop(FL.pt(xs,ys,q,dz)); sc.add('Fin','tail_cove',cp if cp.N[0][2]>0 else cp.flip())
    d=FL.loft(runs,np.r_[np.linspace(zr,V1-.12,nq(44)),V1-np.array([.09,.065,.045,.03,.018,.008,.0005])],skew=lambda f:k*(1-f),xref=x_ru,capmat='tail_cove')
    for kk,mm in d.items(): sc.add('Rudder',kk,mm,parent='Fin')
    A,u=hinge_axis(FL,x_ru,zr,11.4); AN.append(dict(node='Rudder',type='rotate',axis=[round(float(v),6) for v in u],pivot=[round(float(v),4) for v in A],prop='surf/rudder',factor=1.))
    # ---- stabilisers
    def eh(up): 
        y=np.linspace(EL[0]-g,EL[1]+g,60); t=HL.t_of(x_el(y),y,up); e=1.02 if up else -1.02; d=np.linspace(0,1.80,14)[1:]; yy=EL[0]-g+EK*d; xx=x_el(yy)+d; tb=np.clip(np.sqrt(np.clip((xx-hle(yy))/(hte(yy)-hle(yy)),0,1.05)),0,1.02)*(1 if up else -1)
        return Polygon(np.vstack([np.c_[y,t],[(y[-1],e),(yy[-1],e)],np.c_[yy,tb][::-1]])).buffer(0)
    ss=np.unique(np.r_[np.linspace(H0,8.2,nq(34)),np.linspace(8.2,H1-.1,nq(30)),H1-np.array([.1,.075,.055,.04,.028,.017,.008,0])]); S=HL.skin(ss,t,[eh(True),eh(False)]); S=S if S.N[S.P[:,2]>_hz(S.P[:,1])+.1][:,2].mean()>0 else S.flip()
    runs,cove,_=hinge_control(HL,x_el,None,uvmat='paint_tail'); P=np.array([HL.pt(cove(y)[0],y,*cove(y)[1:]) for y in np.linspace(EL[0]-g,EL[1]+g,nq(30))]); C=grid(P); C=C if C.N[:,0].mean()>0 else C.flip(); cs=[C]
    def ae(y): x,q,_=cove(y); u=np.linspace(x_el(y),hte(y),12); return np.r_[u,u[::-1],x[::-1][1:-1]],np.r_[u*0+1,u*0,q[::-1][1:-1]],0.
    cs+=[HL.rib(ae,EL[0]-g,EK,x_el,1),HL.rib(ae,EL[1]+g,0,x_el,-1)]; E=HL.loft(runs,np.linspace(EL[0],EL[1],nq(36)),skew=lambda f:EK*(1-f),xref=x_el,capmat='tail_cove'); A,u=hinge_axis(HL,x_el,*EL)
    for sd,l in ((1,'R'),(-1,'L')):
        f=(lambda m:m) if sd>0 else (lambda m:m.mirror()); n='Stab'+l; sc.add(n,'paint_tail',f(S),parent='Fuselage'); sc.add(n,'tail_cove',f(join(cs)))
        for kk,mm in E.items(): sc.add('Elevator'+l,kk,f(mm),parent=n)
        AN.append(dict(node=n,type='rotate',axis=[0,1,0],pivot=list(STAB_PIV),prop='surf/stab',factor=-1.)); ax=u if sd>0 else u*[-1,1,-1]; AN.append(dict(node='Elevator'+l,type='rotate',axis=[round(float(v),6) for v in ax],pivot=[round(float(v),4) for v in A*[1,sd,1]],prop='surf/elevator-'+l.lower(),factor=1.))
    return AN
