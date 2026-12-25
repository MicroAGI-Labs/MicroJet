"""Paint schemes.  A scheme is a small module in src/liveries/<name>.py:
     NAME, REGISTRATION, COLOURS{}              identification
     fuselage(p) wing(p) tail(p) nacelle(p)     -> sRGB float array [0..255], p = Texels (aircraft coordinates X,Y,Z of every texel)
     lettering(charts)                          optional vector artwork on top (titles, registration, emblem)
   python livery.py <name> bakes model/liveries/<name>/*_basecolor.jpg + decals.png: detail layers from textures.py are composited on top."""
import numpy as np, os, sys, json, importlib
from texkit import *; import textures as TX, fuselage as fus, wing as W, tail as T, engine as E, variant as VA
from textures import MODEL,CACHE
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'liveries'))
class Texels:
    """aircraft-frame position of the texels of one chart (exact on a coarse grid, interpolated)"""
    def __init__(s,X,Y,Z,part=None,**k): s.X,s.Y,s.Z,s.part=X,Y,Z,part; s.__dict__.update(k); s.shape=X.shape
    def fill(s,rgb): return np.broadcast_to(np.asarray(rgb,np.float32),s.shape+(3,)).copy()
def mix(img,rgb,m):
    """blend colour (constant or image) with mask m"""
    m=np.clip(m,0,1)[...,None]; return img*(1-m)+np.asarray(rgb,np.float32)*m
def edge(d,w=.006): return np.clip(d/w+.5,0,1)                                    # signed distance [m] -> anti-aliased mask
def _up(a,w,h): return resize(a,w,h,'bilinear')
def _cent(n,m): return (np.arange(m)+.5)/m
def fuse_texels(w=8192):
    o=[]; m=1024
    for k in (0,1):
        x=np.clip(_cent(0,m)*fus.SPAN-.1+k*fus.XS,.002,float(VA.R(fus.XE))); g=np.clip(((_cent(0,m)-.5)/2)/.246,-1,1)
        with VA.real(): ph=fus.phi_of_g(x,g).T; X=np.broadcast_to(x,(m,m)); r=fus.radius(X,ph); a=np.radians(ph); z=fus.z_mid(X)+r*np.cos(a)
        o.append((np.where(X>35.,X-VA.TAIL,X),r*np.sin(a),z,np.broadcast_to(g[:,None],(m,m))))   # paint is laid out from the tail: design stations of the rear body
    A=[np.concatenate([_up(np.ascontiguousarray(q[i]).astype(np.float32),w,w//2) for q in o]) for i in range(4)]; return Texels(*A[:3],g=A[3])
def lift_texels(w,h,parts):
    XYZ=[np.zeros((h,w),np.float32) for _ in range(5)]
    for nm,(L,cl) in parts.items():
        y0,y1=int(cl[1]*h),int(cl[3]*h); hh=(y1-y0)//2; m=1024; S=L.S0+(L.S1-L.S0)*_cent(0,m)
        for up in (True,False):
            f=_cent(0,m); g=((1-f) if up else f)/.985; g=np.clip(g,0,1); t=(-.1+np.sqrt(.01+3.6*g))/1.8; SS,TT=np.meshgrid(S,t); a=L.le(SS); P=L.pt(a+(L.te(SS)-a)*TT*TT,SS,1. if up else 0.); r=slice(y0,y0+hh) if up else slice(y0+hh,y1); n=r.stop-r.start
            for i in range(3): XYZ[i][r]=_up(P[...,i].astype(np.float32),w,n)
            XYZ[3][r]=_up(SS.astype(np.float32),w,n); XYZ[4][r]=(1 if nm in 'wf' else 2)*(1 if up else -1)
    return Texels(*XYZ[:3],S=XYZ[3],face=XYZ[4])
def nac_texels(w=4096,h=8192):
    if hasattr(E,'nac_texels'): return E.nac_texels(w,h,Texels,_up,_cent)
    m=1024; x=21.8+6.4*_cent(0,m); th=2*np.pi*_cent(0,m); X,TH=np.meshgrid(x,th); q=np.sqrt(np.clip((X-E._xs(E.XH,TH))/(E._xs(E.XT,TH)-E._xs(E.XH,TH)),0,1)); r=E._bl(E._O,q,TH); return Texels(*[_up(v.astype(np.float32),w,h) for v in (X,r*np.sin(TH),E.EZ+r*np.cos(TH))],th=_up(TH.astype(np.float32),w,h))
class Art:
    """vector artwork layer in chart coordinates (shares the mapping of the detail charts)"""
    def __init__(s,chart): s.ch=chart; s.lay=Layer(chart.w,chart.h); s.ppm=chart.ppm
    def text(s,txt,fn,size,rgb,**k): return s.ch.text(txt,fn,size,rgb,lay=s.lay,**k)
def bake(name,charts=('fuselage','wing','tail','nacelle','decals')):
    lv=importlib.import_module(name); out=f'{MODEL}/liveries/{name}'; os.makedirs(out,exist_ok=True)
    for c in charts:
        if c=='decals': decals(lv,out); continue
        if c=='fuselage': tx=fuse_texels(); ch=TX.FuseChart()
        elif c=='wing': p=dict(w=(W.L,(0,0,1,1))); tx=lift_texels(8192,8192,p); ch=TX.LiftChart('wing',8192,8192,p); ch.ppm=8192/(W.SE-W.Y0)
        elif c=='tail': p=dict(f=(T.FL,(0,0,1,.62)),h=(T.HL,(0,.62,1,1))); tx=lift_texels(4096,8192,p); ch=TX.LiftChart('tail',4096,8192,p); ch.ppm=getattr(T,'PPM',330.)
        else: tx=nac_texels(); ch=TX.NacChart()
        img=getattr(lv,c)(tx).astype(np.float32); art=Art(ch); h,w=tx.shape
        if hasattr(lv,'lettering'):
            if c=='fuselage':
                with ch.plug(): lv.lettering(c,art)
            else: lv.lettering(c,art)
            a=art.lay.rgba(); al=a[...,3:].astype(np.float32)/255; img=img*(1-al)+a[...,:3]
        z=np.load(f'{CACHE}/{c}.npz'); m=z['mark']; al=m[...,3:].astype(np.float32)/255; img=img*(1-al)+m[...,:3]; g=z['gro'].astype(np.float32)/255; f=z['fas'].astype(np.float32)/255
        k=1-.52*g-.22*f+.010*noise(w,h,26,26,31,5)-.014*np.clip(noise(w,h,9,120,32,4),0,1); img*=k[...,None]; save(np.clip(img+.5,0,255).astype(np.uint8),f'{out}/{c}_basecolor.jpg',93); del img,k
    json.dump(dict(name=lv.NAME,registration=lv.REGISTRATION,textures=[f'{c}_basecolor.jpg' for c in ('fuselage','wing','tail','nacelle')]+['decals.png']),open(out+'/livery.json','w'),indent=1)
def decals(lv,out,n=4096):
    bg=lv.COLOURS['wing_upper']; l=Layer(n,n); a=l.arr
    def put(txt,rect,wm,hm,size,rgb,fam,wt,track=0.):
        x0,y0,x1,y1=[v*n for v in rect]; g,w=text_path(txt,fam,wt,size,track); fx=lambda q: np.c_[(x0+x1)/2+(q[:,0]-w/2)*(x1-x0)/wm,(y0+y1)/2-(q[:,1]-size/2)*(y1-y0)/hm]; l.c.drawPath(warp(g,fx,1),paint(rgb))
    reg=lv.REGISTRATION; c=lv.COLOURS['registration_wing']
    for r in ((0,0,.75,.18),(0,.18,.75,.36)): put(reg,r,8.8,1.75,1.42,c,'Helvetica Neue',700,.10)
    put('NO STEP',(0,.40,.18,.44),.52,.085,.052,(28,30,34),'Helvetica Neue',700,.008)
    p=l.rgba().astype(np.float32); al=p[...,3:]/255; rgb=np.where(al>0,p[...,:3]/np.maximum(al,1e-3),np.asarray(bg,np.float32)); rgb=np.where(al>.02,rgb,np.asarray(bg,np.float32)); save(np.dstack([np.clip(rgb,0,255),p[...,3]]).astype(np.uint8),out+'/decals.png')
if __name__=='__main__':
    import time
    a=sys.argv[1:]; n=a[0] if a else 'microjet'; t=time.time(); bake(n,a[1:] or ('fuselage','wing','tail','nacelle','decals')); print(n,round(time.time()-t,1),'s')
