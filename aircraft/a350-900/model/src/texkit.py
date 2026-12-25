"""2-D painting toolkit on top of skia: anti-aliased layers in chart space (a chart maps aircraft coordinates to texture pixels)."""
import numpy as np, skia
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
def paint(rgb=(255,255,255),a=1.,width=None,blur=0,dash=None,cap='butt',join='round'):
    p=skia.Paint(AntiAlias=True,Color4f=skia.Color4f(rgb[0]/255,rgb[1]/255,rgb[2]/255,a))
    if width is not None: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(width); p.setStrokeCap(dict(butt=skia.Paint.kButt_Cap,round=skia.Paint.kRound_Cap)[cap]); p.setStrokeJoin(skia.Paint.kRound_Join if join=='round' else skia.Paint.kMiter_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    if dash: p.setPathEffect(skia.DashPathEffect.Make(list(dash),0))
    return p
class Layer:
    """RGBA drawing layer; .rgba() float premultiplied, .a() alpha only"""
    def __init__(s,w,h): s.w,s.h=w,h; s.arr=np.zeros((h,w,4),np.uint8); s.sf=skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w,h,skia.kRGBA_8888_ColorType,skia.kPremul_AlphaType),s.arr); s.c=s.sf.getCanvas()
    def a(s): s.sf.flushAndSubmit(); return s.arr[...,3]
    def rgba(s): s.sf.flushAndSubmit(); return s.arr
def polypath(pts,close=False):
    p=skia.Path(); pts=np.asarray(pts,float); p.moveTo(*map(float,pts[0])); [p.lineTo(float(a),float(b)) for a,b in pts[1:]]
    if close: p.close()
    return p
def dens(p,step,close=False):
    p=np.asarray(p,float); q=np.vstack([p,p[:1]]) if close else p; o=[]
    for a,b in zip(q[:-1],q[1:]): n=max(1,int(np.ceil(np.linalg.norm(b-a)/step))); o.append(a+(b-a)*np.linspace(0,1,n,endpoint=False)[:,None])
    o.append(q[-1:]); o=np.vstack(o); return o[:-1] if close else o
def face(fam,weight=600,italic=False,width=5): return skia.Typeface(fam,skia.FontStyle(weight,width,skia.FontStyle.kItalic_Slant if italic else skia.FontStyle.kUpright_Slant))
def text_path(txt,fam='Avenir Next',weight=600,size=1.,track=0.,italic=False,slant=0.,width=5,scalex=1.):
    """glyph outlines with cap height = size, baseline at y=0, y up; returns (list of (verb,pts)), advance width)"""
    f=skia.Font(face(fam,weight,italic,width),1000); f.setSubpixel(True); cap=-min(f.getPath(g).getBounds().top() for g in f.textToGlyphs('H')); k=size/cap; out=[]; x=0.
    gl=f.textToGlyphs(txt); wd=f.getWidths(gl)
    for g,w in zip(gl,wd):
        p=f.getPath(g)
        if p is not None:
            for verb,pts in p:
                q=np.array([(pt.x(),pt.y()) for pt in pts]) if len(pts) else np.zeros((0,2)); q=np.c_[(x+q[:,0]*scalex)*k,-q[:,1]*k] if len(q) else q
                if len(q): q[:,0]+=q[:,1]*slant
                out.append((verb,q))
        x+=w*scalex+track/k
    return out,(x-track/k)*k
def warp(segs,fn,sub=6):
    """map outline control points through fn((n,2))->(n,2) pixels; long lines are subdivided"""
    P=skia.Path; o=skia.Path()
    for verb,q in segs:
        if verb==P.kMove_Verb: a=fn(q[:1])[0]; o.moveTo(*map(float,a))
        elif verb==P.kLine_Verb:
            for t in np.linspace(0,1,sub+1)[1:]: a=fn((q[0]*(1-t)+q[1]*t)[None])[0]; o.lineTo(*map(float,a))
        elif verb==P.kQuad_Verb: a=fn(q[1:3]); o.quadTo(*map(float,a.ravel()))
        elif verb==P.kConic_Verb: a=fn(q[1:3]); o.quadTo(*map(float,a.ravel()))
        elif verb==P.kCubic_Verb: a=fn(q[1:4]); o.cubicTo(*map(float,a.ravel()))
        elif verb==P.kClose_Verb: o.close()
    return o
def resize(a,w,h,kind='bicubic'):
    r=dict(bicubic=Image.BICUBIC,bilinear=Image.BILINEAR)[kind]
    if a.ndim==3: return np.stack([resize(a[...,i],w,h,kind) for i in range(a.shape[2])],-1)
    return np.asarray(Image.fromarray(a.astype(np.float32),mode='F').resize((w,h),r))
def noise(w,h,cx,cy,seed,octaves=4,gain=.5):
    """fractal value noise, zero mean, about unit range; cx,cy = cells of the first octave"""
    r=np.random.default_rng(seed); o=np.zeros((h,w),np.float32); a=1.; s=0.
    for i in range(octaves): n=resize(r.uniform(-1,1,(max(2,int(cy*2**i)),max(2,int(cx*2**i)))),w,h); o+=a*n; s+=a; a*=gain
    return o/s*1.6
def to_lin(c): c=np.asarray(c,np.float32)/255; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def to_srgb(l): l=np.clip(l,0,1); return (np.where(l<=.0031308,l*12.92,1.055*l**(1/2.4)-.055)*255+.5).astype(np.uint8)
def normal_from_height(H,mu,mv,lim=.9):
    """H [m], texel sizes mu,mv [m] (scalars or broadcastable) -> uint8 RGB; green points along +v (image down)"""
    gx=np.zeros_like(H); gy=np.zeros_like(H); gx[:,1:-1]=(H[:,2:]-H[:,:-2])*.5; gy[1:-1]=(H[2:]-H[:-2])*.5; nx=np.clip(-gx/mu,-lim,lim); ny=np.clip(-gy/mv,-lim,lim); k=1/np.sqrt(nx*nx+ny*ny+1); o=np.empty(H.shape+(3,),np.uint8)
    for i,v in enumerate((nx*k,ny*k,k)): o[...,i]=np.clip(np.round(v*127.5+127.5+(.001 if i<2 else 0)),0,255)
    return o
def save(a,path,q=93):
    im=Image.fromarray(a)
    if path.endswith('.jpg'): im.save(path,quality=q,subsampling=0,optimize=False)
    else: im.save(path,compress_level=6)
