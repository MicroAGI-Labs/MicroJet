"""Windshield wipers: nodes Wiper_l/r (spindle + spring arm) with child WiperBlade_l/r.  The arm turns about the skin normal at its spindle and flaps on its
spring hinge, the blade rocks on the arm tip; flap/pitch/roll are solved so that the rubber stays on the curved glass over the whole sweep (prop 0 = parked, 1 = upright)."""
import numpy as np; from geom import *; from fuselage import F,Fx,phi_at_y
from scipy.spatial import cKDTree; from scipy.optimize import least_squares
SWEEP=-49.; NK=8; HB=.0125; HS=.0125                    # sweep (deg, right side), table steps, height of the rubber axis over the glass, spine over rubber
YB=[.475,.545,.618,.692,.768,.838,.905,.965,1.02]; XB=np.linspace(1.93,2.41,9)
_c={}; MAP=lambda x,y: (x,y); XR=(1.5,3.0)                 # other types: plan position on the A350 windshield -> position on theirs
def _skin():
    x=np.linspace(*XR,500); p=np.linspace(-100,100,900); X,P=np.meshgrid(x,p,indexing='ij'); S=Fx(X.ravel(),P.ravel()).reshape(500,900,3); N=grid_normals(S); N=N*np.sign((N*(S-[3,0,-.2])).sum(-1,keepdims=True)); return S.reshape(-1,3),N.reshape(-1,3)
def solve():
    """right-hand wiper: geometry in the parked pose and the joint tables"""
    if _c: return _c
    S,N=_skin(); T=cKDTree(S); nor=lambda p: N[T.query(p)[1]]
    def s3(x,y,h): x,y=MAP(x,y); p=Fx(x,float(phi_at_y(x,y,True))); return p+nor(p)*h
    def height(P): i=T.query(P)[1]; return ((P-S[i])*N[i]).sum(1)
    piv=s3(1.765,.20,0.); a=nor(piv); foot=np.array([s3(x,y,0.) for x,y in zip(XB,YB)]); nb=nor(foot); rub=foot+nb*HB; spi=rub+nb*HS; J=foot[4]+nb[4]*.030
    H=s3(1.80,.27,.03); fl=unit(np.cross(a,J-H)); bd=unit(rub[-1]-rub[0]); pt=unit(np.cross(nb[4],bd))
    arm=np.array([s3(1.765,.20,.032),s3(1.80,.27,.052),s3(1.86,.36,.055),s3(2.02,.57,.045),J]); link=np.array([s3(1.785,.225,.03),s3(1.87,.375,.040),s3(2.06,.615,.033)]); A=np.concatenate([arm[i]+(arm[i+1]-arm[i])*np.linspace(0,1,5)[:,None] for i in range(1,4)]+[link[1:]])
    def pose(P,th,f,p,r,bl):
        if bl: P=(P-J)@rot(bd,r).T+J; P=(P-J)@rot(pt,p).T+J
        P=(P-H)@rot(fl,f).T+H; return (P-piv)@rot(a,th).T+piv
    ths=np.linspace(0,SWEEP,NK+1)
    def res(x):
        o=[]
        for th,(f,p,r) in zip(ths[1:],x.reshape(-1,3)):
            h=height(pose(rub,th,f,p,r,True)); hs=height(pose(spi,th,f,p,r,True)); ha=height(pose(A,th,f,p,r,False)); o+=[(h-HB)*1e3,np.clip(.0085-h,0,None)*8e3,(hs-h-HS)*1e3*.7,np.clip(.02-ha,0,None)*4e3,[.02*r]]
        return np.concatenate(o)
    q=np.vstack([np.zeros((1,3)),least_squares(res,np.zeros(3*NK),diff_step=1e-4,max_nfev=60).x.reshape(-1,3)])
    g=[(height(pose(rub,t,*k,True))) for t,k in zip(ths,q)]; gs=[height(pose(spi,t,*k,True)) for t,k in zip(ths,q)]; ga=[height(pose(A,t,*k,False)) for t,k in zip(ths,q)]
    print('wipers: rubber axis over glass %.1f..%.1f mm, spine %.1f..%.1f mm, arm %.0f..%.0f mm, flap/pitch/roll max %s deg'%(np.min(g)*1e3,np.max(g)*1e3,np.min(gs)*1e3,np.max(gs)*1e3,np.min(ga)*1e3,np.max(ga)*1e3,np.abs(q).max(0).round(1)))
    _c.update(piv=piv,a=a,rub=rub,spi=spi,J=J,H=H,fl=fl,bd=bd,pt=pt,arm=arm,link=link,q=q,hub=(s3(1.765,.20,-.01),s3(1.765,.20,.045)),pose=pose,ths=ths); return _c
def build(sc):
    w=solve(); an=[]; J=w['J']; u=np.linspace(0,1,NK+1)
    for sd,l in ((1,'r'),(-1,'l')):
        M=np.array([1.,sd,1.]); mr=lambda P: np.asarray(P)*M; ax=lambda v: v if sd>0 else np.asarray(v)*[-1,1,-1]     # mirrored rotation axis, same angle
        nd=sc.node('Wiper_'+l); bn=sc.node('WiperBlade_'+l,nd); k=w['spi'][4]; e=unit(w['spi'][5]-w['spi'][3])
        sc.add(nd,'gear_dark',join([cyl(mr(w['hub'][0]),mr(w['hub'][1]),.026,.022,n=nq(20)),tube(mr(w['arm']),.0085,8),tube(mr(w['link']),.004,6)]))
        sc.add(bn,'rubber_seal',tube(mr(w['rub']),.0075,6)); sc.add(bn,'gear_dark',join([tube(mr(w['spi']),.005,6),tube(mr([k-e*.035,k,k+e*.035]),.0095,8)]))
        P=lambda v: [round(float(c),5) for c in mr(v)]; A=lambda v: [round(float(c),6) for c in ax(v)]; tb=lambda c: [[round(float(x),4),round(float(y),3)] for x,y in zip(u,c)]; pr='controls/wiper-pos-'+l
        for n,v,p,c in ((bn,w['bd'],J,w['q'][:,2]),(bn,w['pt'],J,w['q'][:,1]),(nd,w['fl'],w['H'],w['q'][:,0])): an.append(dict(node=n,type='rotate',axis=A(v),pivot=P(p),prop=pr,table=tb(c)))
        an.append(dict(node=nd,type='rotate',axis=A(w['a']),pivot=P(w['piv']),prop=pr,factor=SWEEP))
    return an
