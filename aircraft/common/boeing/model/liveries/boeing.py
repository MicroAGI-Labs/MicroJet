"""Paint schemes of the Boeing types in the fleet's own colours: near black, white, warm greys and one red.  Interface: scheme() in aircraft/common/liveries/schemes.py."""
import numpy as np
from schemes import scheme,mix,edge,band,lean,INK,WHITE,RED,PAPER,STONE,MUTED,LINE,METAL
@scheme('b737-800',reg='HB-BGA',name='Ribbon',body=WHITE,title=INK,xh=1.18,finc=INK,sym=WHITE,nac=WHITE,nact=INK,nacb=INK,tip=INK,regc=WHITE,low=True)
def _(img,X,Z,ax,az,K,fin):
    """one black ribbon that rises from the belly to the fin, a thin red line ahead of it"""
    if fin: return mix(img,INK,np.ones(X.shape))
    t=X/K.L; zc=-1.62+.10*np.sin(np.pi*np.clip(t/.55,0,1))+4.6*np.clip((t-.46)/.42,0,1.4)**2.05; w=.16*np.clip((X-5.0)/2.5,0,1)+2.6*np.clip((t-.40)/.42,0,1.2)**1.7+5*np.clip((t-.52)/.12,0,1)**2; sl=np.hypot(1,4.6*2.05/(.42*K.L)*np.clip((t-.46)/.42,0,1.4)**1.05)
    d=(Z-zc)/sl; img=mix(img,RED,band(d,.10,.10+.05+.10*np.clip((t-.3)/.5,0,1))*edge(X-5.0)); m=np.minimum(1-edge(d),edge(d+w)); m=np.maximum(m,edge(ax-55.2)*(1-edge(d))); return mix(img,INK,m*edge(X-5.0))
@scheme('b777-300er',reg='HB-BGC',name='Bow',body=WHITE,title=WHITE,xh=1.05,finc=INK,sym=WHITE,nac=INK,nact=WHITE,tip=INK,regc=INK,typec=INK,low=True)
def _(img,X,Z,ax,az,K,fin):
    """the front third black up to a cut that leans back, two bars follow it (red, black) and grow thinner; white behind, black fin"""
    if fin: return mix(img,INK,np.ones(X.shape))
    d=lean(X,Z,.315*K.L,.92,.02); img=mix(img,INK,1-edge(d)); img=mix(img,RED,band(d,.62,1.52)); return mix(img,INK,band(d,2.14,2.50))
@scheme('b787-9',reg='HB-BGD',name='Five lines',body=WHITE,title=INK,xh=1.18,finc=WHITE,sym=None,nac=WHITE,nact=INK,nacb=RED,tip=RED,regc=INK,low=True)
def _(img,X,Z,ax,az,K,fin):
    """five lines leave the nose together below the windows, sink over the wing, part behind it and sweep up over the fin"""
    t=X/K.L; u=np.clip((t-.50)/.46,0,1.35); a=np.clip((X-2.2)/9.,0,1)
    for i,c in enumerate((INK,MUTED,RED,INK,STONE)):
        z0=-1.05-.20*np.sin(np.pi*np.clip(t/.62,0,1)); k=9.6-1.75*i; p=2.35-.06*i; z=z0+k*u**p-.155*i*(1+2.4*u); sl=np.hypot(1,k*p*u**(p-1)/(.46*K.L)); w=(.045+.30*u**1.15)*(1.25 if i==0 else 1.)*np.clip(a*1.4,.0,1); img=mix(img,c,edge(w-np.abs(Z-z)/sl)*edge(X-2.4))
    return img
@scheme('b747-400',reg='HB-BGE',name='Cap',body=WHITE,title=INK,xh=1.18,finc=INK,sym=WHITE,nac=WHITE,nact=INK,nacb=RED,tip=INK,regc=INK,typec=INK,low=True)
def _(img,X,Z,ax,az,K,fin):
    """a black cap over flight deck and upper deck: level lower edge between the two rows of windows, behind the hump it sweeps up to the crown; a red line follows it"""
    if fin: return mix(img,INK,np.ones(X.shape))
    u=np.clip((X-19.5)/9.5,0,1.6); z=1.72+2.75*u**2.3; sl=np.hypot(1,2.75*2.3/9.5*u**1.3); d=(Z-z)/sl; w=.05+.24*np.clip((X-6.)/24.,0,1); img=mix(img,RED,edge(d+.11+w)*(1-edge(d+.11))*edge(X-3.3)); return mix(img,INK,edge(d))
@scheme('b757-200',reg='HB-BGF',name='Waterline',body=WHITE,title=INK,xh=1.12,finc=RED,sym=WHITE,nac=INK,nact=WHITE,tip=RED,regc=WHITE,typec=INK,low=True)
def _(img,X,Z,ax,az,K,fin):
    """painted like a hull: black below a dead straight line under the windows, a red waterline on top of it, red fin"""
    if fin: return mix(img,RED,np.ones(X.shape))
    r=np.clip((X-33.)/9.,0,1); z=-.36+1.05*r*r*(3-2*r); img=mix(img,RED,band(Z-z,.05,.13)); return mix(img,INK,1-edge(Z-z))
@scheme('b767-300er',reg='HB-BGG',name='Sash',body=WHITE,title=INK,xh=1.18,finc=WHITE,sym=INK,nac=RED,nact=WHITE,tip=INK,regc=INK,typec=INK,low=True)
def _(img,X,Z,ax,az,K,fin):
    """one broad black sash round the body ahead of the wing, a red one beside it; white fin, red engines"""
    if fin: return img
    d=lean(X,Z,.140*K.L,.80,.02); img=mix(img,INK,band(d,0.,2.75)); return mix(img,RED,band(d,3.15,3.75))
@scheme('b727-200',reg='HB-BGH',name='Cheat line',body=WHITE,title=INK,xh=.62,finc=INK,sym=WHITE,nac=METAL,nact=INK,tip=WHITE,regc=INK,typec=INK)
def _(img,X,Z,ax,az,K,fin):
    """the look of its years: broad black band along the windows that starts in a point at the nose, a red line below it, bare metal belly"""
    if fin: return mix(img,INK,np.ones(X.shape))
    a=np.clip((X-.9)/4.2,0,1); a=a*(2-a); t,b=.34+.36*a,.34-.40*a; img=mix(img,METAL,1-edge(Z+.62)); img=mix(img,RED,band(Z,b-.24,b-.12)*edge(X-3.2)); return mix(img,INK,band(Z,b,t)*edge(X-1.0))
