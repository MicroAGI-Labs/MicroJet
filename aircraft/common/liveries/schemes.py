"""The paint schemes of the fleet, one per type, for both model generators (A350: a350-900/model/src, A330 / A340 / A380: common/airbus/model).
Colours: near black, white, warm greys and one red of the microagi brand.  Symbol (five bars) and wordmarks are outlines in art.json.
make(K) returns what livery.bake() asks of a scheme; K is the adapter of the generator:
  K.ID type or variant, K.L length, K.to(X,Z) -> metres of the A350 fin and rear body, K.nac(p) -> metres behind the engine inlet (A350 size), K.tip(p) -> metres outside the wing-tip line,
  K.title, K.tail_reg, K.typename, K.door places of the lettering, K.fin(ch,draw) runs draw(fx, reading) for both faces of the fin, K.text_nac(art,fn)."""
import json,os,numpy as np,skia
from texkit import warp,paint
HERE=os.path.dirname(os.path.abspath(__file__)); ART=json.load(open(HERE+'/art.json'))
INK=(26,26,26); WHITE=(240,240,238); RED=(200,75,58); PAPER=(238,235,229); STONE=(201,196,187); MUTED=(140,133,124); LINE=(217,214,210); METAL=(186,189,192)
ORANGE=(255,83,33)
def mix(img,rgb,m): m=np.clip(m,0,1)[...,None]; return img*(1-m)+np.asarray(rgb,np.float32)*m
def edge(d,w=.012): return np.clip(d/w+.5,0,1)
def band(d,a,b): return np.minimum(edge(d-a),1-edge(d-b))
def lean(X,Z,x0,a=.86,b=.035):
    """distance aft of a line that leans back from the belly at x0"""
    t=np.maximum(Z+3.12,0); return (X-(x0+a*t+b*t*t))/np.hypot(1,a+2*b*t)
# ---- outlines -> list of (verb, points) in metres, y up, origin at the middle of the base line
def segs(name,size,centre=True):
    """microagi, micro, agi, microjet, shift: size = height of the small letters;  hand, jet: size = height of the symbol"""
    A=ART[name]; k=size/A['unit']; x0=(A['box'][0]+A['box'][2])/2 if centre else A['box'][0]; V={'M':skia.Path.kMove_Verb,'L':skia.Path.kLine_Verb,'C':skia.Path.kCubic_Verb,'Q':skia.Path.kQuad_Verb,'Z':skia.Path.kClose_Verb}; out=[]; last=None
    for c,*v in A['path']:
        q=np.array(v,float).reshape(-1,2); q=np.c_[(q[:,0]-x0)*k,(A['base']-q[:,1])*k] if len(q) else q
        out.append((V[c],q if c in 'MZ' else np.vstack([last,q]))); last=q[-1:] if len(q) else last
    return out,(A['box'][2]-A['box'][0])*k
def bars(size):
    """five bars of the microagi symbol as outlines"""
    return segs('hand',size)[0]
def draw(art,name,fx,size,rgb):
    s,_=segs(name,size); lo=min(q[:,1].min() for _,q in s if len(q)); hi=max(q[:,1].max() for _,q in s if len(q)); xs=[q[:,0] for _,q in s if len(q)]; box=np.array([(min(x.min() for x in xs),lo),(max(x.max() for x in xs),hi),(0,0)]); probe=fx(box)
    for px,cl in art.ch.maps(probe):
        i=[None]
        def f(q,cl=cl):
            for a,c in art.ch.maps(np.vstack([fx(q),probe])):
                if c==cl: return a[:len(q)]
            return art.ch.maps(np.vstack([fx(q),probe]))[0][0][:len(q)]
        c=art.lay.c; c.save(); c.clipRect(skia.Rect.MakeLTRB(*cl)); c.drawPath(warp(s,f),paint(rgb)); c.restore()
def swiss(K,art,at,x,z,sd,size=.44):
    f=at(x,z); h=size/2; r=lambda a,b: [(-a,-b),(a,-b),(a,b),(-a,b)]
    for q,col in ((r(h,h),(206,20,32)),(r(h*.65,h*.2),(245,245,245)),(r(h*.2,h*.65),(245,245,245))): art.ch.fl(f(np.array(q)),col,1.,art.lay)
# ---- the schemes: body(img,X,Z,ax,az,K) paints fuselage (X, Z real metres; ax, az: rear body and fin in A350 metres), fin(img,...) the fin
def fade(img,ax,az,col,x0,x1,pitch=1.18):
    """bars that grow until they close"""
    i=np.floor((ax-x0)/pitch); u=(ax-x0)/pitch-i; w=np.clip((i+.6)*pitch/(x1-x0),0,1)**1.25; m=edge((w/2-np.abs(u-.5))*pitch)*(ax>x0); return mix(img,col,np.maximum(m,edge(ax-x1)))
def steps(img,ax,az,X0,cols,w=1.75,z0=-3.4,h=1.15,bend=0.):
    for i,c in enumerate(cols): top=z0+h*(i+1)*1.06**i; m=np.minimum(band(ax,X0+i*w,X0+(i+1)*w+(99 if i==len(cols)-1 else 0)),1-edge(az-top) if i<len(cols)-1 else 1); img=mix(img,c,m)
    return img
S={}
def scheme(*ids,**k):
    def d(f): 
        for i in ids: S[i]=dict(k,paint=f)
    return d
@scheme('a350-900',reg='HB-AGI',name='Ink',body=WHITE,title=INK,xh=1.55,finc=INK,sym=WHITE,nac=INK,nact=WHITE,tip=INK,regc=WHITE,low=True)
def _(img,X,Z,ax,az,K,fin):
    if fin: return mix(img,INK,np.ones(X.shape))
    d=lean(ax,az,46.4); img=mix(img,RED,band(d,-.62,-.36)); return mix(img,INK,edge(d))
@scheme('a350-1000',reg='HB-AGK',name='Night',body=INK,title=WHITE,xh=1.72,finc=WHITE,sym=INK,nac=INK,nact=WHITE,nacl=RED,tip=RED,regc=WHITE,typec=WHITE,low=True)
def _(img,X,Z,ax,az,K,fin): return mix(img,WHITE if fin else INK,np.ones(X.shape))
@scheme('a330-200',reg='HB-AGA',name='Paper',body=PAPER,title=INK,xh=1.55,finc=MUTED,sym=WHITE,nac=PAPER,nact=INK,nacb=MUTED,tip=MUTED,regc=INK,low=True)
def _(img,X,Z,ax,az,K,fin):
    if fin: return mix(img,MUTED,np.ones(X.shape))
    img=mix(img,STONE,1-edge(Z+1.05)); img=mix(img,WHITE,band(Z,-1.05,-.93)); d=lean(ax,az,49.2,.70,.03); img=mix(img,STONE,band(d,-1.5,-1.1)); img=mix(img,STONE,band(d,-.75,-.2)); return mix(img,MUTED,edge(d))
@scheme('a330-300',reg='HB-AGB',name='Barcode',body=WHITE,title=INK,xh=1.55,finc=INK,sym=WHITE,nac=WHITE,nact=INK,nacb=INK,tip=INK,regc=WHITE,low=True)
def _(img,X,Z,ax,az,K,fin): return mix(img,INK,np.ones(X.shape)) if fin else fade(img,ax,az,INK,36.5,53.5)
@scheme('a330-800',reg='HB-AGD',name='Accent',body=WHITE,title=INK,xh=1.55,finc=RED,sym=WHITE,nac=RED,nact=WHITE,tip=RED,regc=WHITE,low=True)
def _(img,X,Z,ax,az,K,fin):
    if fin: return mix(img,RED,np.ones(X.shape))
    d=lean(ax,az,47.8,1.05,.03); img=mix(img,INK,band(d,-.40,-.16)); return mix(img,RED,edge(d))
@scheme('a330-900',reg='HB-AGE',name='Two halves',body=WHITE,title=INK,xh=1.55,finc=INK,sym=WHITE,nac=INK,nact=WHITE,tip=INK,regc=WHITE,low=True)
def _(img,X,Z,ax,az,K,fin):
    if fin: return mix(img,INK,np.ones(X.shape))
    t=X/K.L; z=-1.02+5.2*np.clip((t-.50)/.40,0,1.2)**2.1-.55*np.clip((.10-t)/.10,0,1)**1.5; d=Z-z; img=mix(img,RED,band(d,.13,.27)); return mix(img,INK,1-edge(d))
@scheme('a340-200',reg='HB-AGF',name='Heritage',body=WHITE,title=INK,xh=.80,finc=WHITE,sym=INK,symz=.8,nac=METAL,nact=INK,tip=WHITE,regc=INK,regz=1.62)
def _(img,X,Z,ax,az,K,fin):
    if fin:
        for i,(c,h) in enumerate(((INK,.62),(MUTED,.30),(RED,.30),(MUTED,.18),(INK,.12))): img=mix(img,c,band(az,(4.05,4.90,5.40,5.90,6.25)[i],(4.05,4.90,5.40,5.90,6.25)[i]+h))
        return img
    w=K.zwin; img=mix(img,METAL,1-edge(Z-(w-.95))); nose=np.clip((3.2-X)/3.2,0,1)**2*.55
    for a,b,c in ((-.30,.34,INK),(-.52,-.40,RED),(-.72,-.62,MUTED),(-.88,-.82,INK)): img=mix(img,c,band(Z+nose,w+a,w+b))
    return img
@scheme('a340-300',reg='HB-AGG',name='Stone',body=(172,166,156),title=INK,xh=1.55,finc=(172,166,156),sym=INK,nac=INK,nact=STONE,tip=INK,regc=INK,low=True)
def _(img,X,Z,ax,az,K,fin):
    return img
@scheme('a340-500',reg='HB-AGH',name='Trajectory',body=WHITE,title=INK,xh=1.55,finc=WHITE,sym=None,nac=WHITE,nact=INK,nacb=RED,tip=RED,regc=INK,regz=1.62,low=True)
def _(img,X,Z,ax,az,K,fin):
    t=X/K.L; z=-1.75+.25*t+13.2*np.clip((t-.47)/.555,0,2)**2.9; sl=np.hypot(1,13.2*2.9/(.555*K.L)*np.clip((t-.47)/.555,0,2)**1.9); d=np.abs(Z-z)/sl; w=.055+.36*np.clip(t,0,1)**2.2; s=X*np.minimum(sl,1.9); u=(s%1.36)/1.36; dash=band(u,.0,.50+.42*0); m=edge(w-d)*dash
    red=(np.floor(s/1.36)%9==4); img=mix(img,INK,m*~red); return mix(img,RED,m*red)
@scheme('a340-600',reg='HB-AGJ',name='Signal',body=WHITE,title=INK,xh=1.55,finc=INK,sym=WHITE,nac=INK,nact=WHITE,tip=INK,regc=WHITE,regb=INK,low=True)
def _(img,X,Z,ax,az,K,fin):
    if fin: return mix(img,INK,np.ones(X.shape))
    p=.56; i=np.floor(X/p); u=X/p-i; t=i*p/K.L; r=np.random.default_rng(7).uniform(.35,1,400)[np.clip(i,0,399).astype(int)]; env=.10+.9*np.exp(-((t-.36)/.075)**2)+1.35*np.exp(-((t-.57)/.05)**2)+2.6*np.clip((t-.66)/.24,0,1)**1.6; h=np.minimum(.10+env*r*1.05,4.5); c=-1.02+1.0*np.clip((t-.6)/.3,0,1); m=edge(h/1.-np.abs(Z-c))*edge(.29*p*2/2-np.abs(u-.5)*p)
    img=mix(img,INK,m*(i%19!=11)); img=mix(img,RED,m*(i%19==11)); return mix(img,INK,edge(ax-53.6))
@scheme('a380-800',reg='HB-AGZ',name='Five bars',body=WHITE,title=INK,xh=1.62,finc=WHITE,sym=None,nac=WHITE,nact=INK,nacb=INK,tip=INK,regc=INK,low=True,regX=42.2)
def _(img,X,Z,ax,az,K,fin):
    w=2.05; x0=K.L-25.3
    for i,(a,b) in enumerate(((-99,2.1),(-1.6,7.6),(.9,14.2),(-.8,99),(-99,9.2))): img=mix(img,RED if i==0 else INK,np.minimum(band(X,x0+i*4.18,x0+i*4.18+w),band(Z,a,b)))
    return img
@scheme('shift',reg='HB-SFT',name='Shift',word='shift',body=(246,246,246),title=(13,13,13),xh=1.75,finc=(13,13,13),sym='shift',nac=(246,246,246),nact=(13,13,13),nacw='shift',nack=1.7,nacb=(13,13,13),tip=ORANGE,regc=WHITE,low=True)
def _(img,X,Z,ax,az,K,fin):
    if fin: return mix(img,(13,13,13),np.ones(X.shape))
    return steps(img,ax,az,41.6,((222,222,222),(178,178,178),ORANGE,(96,96,96),(44,44,44),(13,13,13)),w=2.05)
def make(K,ID):
    s=S[ID]; P=s['paint']; F=lambda c: np.asarray(c,np.float32); dark=lambda c: sum(c)<300
    C=dict(wing_upper=(188,191,193),wing_lower=(181,184,187),tailplane=INK if ID=='a350-1000' else (228,229,229),registration_wing=INK,registration=s['regc'])
    def fuselage(p): ax,az=K.to(p.X,p.Z); return P(p.fill(s['body']),K.real(p),p.Z,ax,az,K,False)
    def tail(p):
        f=np.abs(p.face)<1.5; ax,az=K.to(p.X,p.Z); return np.where(f[...,None],P(p.fill(s['finc']),K.real(p),p.Z,ax,az,K,True),p.fill(C['tailplane']))
    def wing(p):
        up=p.face>0; img=np.where(up[...,None],F(C['wing_upper']),F(C['wing_lower'])); d=K.tip(p); img=mix(img,RED if s['tip']!=RED else INK,band(d,.10,.30) if ID!='shift' else d*0); return mix(img,s['tip'],edge(d-.46))
    def nacelle(p):
        n,z=K.nac(p); img=p.fill(s['nac'])
        if 'nacb' in s: img=mix(img,s['nacb'],edge(n-.09*(z+1.9)-4.05))
        if 'nacl' in s: img=mix(img,s['nacl'],band(n,.62,.80))
        return img
    def lettering(chart,art):
        ch=art.ch; fam='Helvetica Neue'
        if chart=='fuselage':
            for sd in (1,-1):
                at=K.at(ch,sd); tx,tz=K.title; sc=s['xh']*K.scale; w=segs(s.get('word','microagi'),sc)[1]; x0=K.start; dz=-.62*sc if s.get('low') else -.44*sc
                draw(art,s.get('word','microagi'),at(x0+w/2,tz+dz+(.18 if s.get('low') else 0)),sc,s['title'])
                xr,zr=K.reg; xr=s.get('regX',xr); zr=s.get('regz',zr) if not K.A380 else zr; art.text(s['reg'],at(xr,zr),.44,s['regc'],fam=fam,weight=700,track=.05); swiss(K,art,at,xr+(-1.7 if sd<0 else 1.7),zr,sd)
                art.text(K.typename,at(*K.type),.32,s.get('typec',s['title']),fam=fam,weight=500,track=.02); K.nose(art,sd,s['reg'][-3:],s['title'])
        if chart=='tail' and s['sym']:
            def one(fx,sgn):
                if s['sym']=='shift': draw(art,'shiftbars',lambda q: fx(np.c_[q[:,0]*sgn,q[:,1]-1.55*K.kf]),2.9*K.kf,WHITE)
                else: draw(art,'hand',lambda q: fx(np.c_[q[:,0]*sgn,q[:,1]+s.get('symz',0)*K.kf-1.55*K.kf]),3.25*K.kf,s['sym'])
            K.fin(art,one)
        if chart=='nacelle': K.engine(art,lambda fx,k: draw(art,s.get('nacw','microjet'),fx,.26*k*s.get('nack',1),s['nact']))
    return dict(NAME='microagi '+s['name'] if ID!='shift' else 'Shift',REGISTRATION=s['reg'],COLOURS=C,fuselage=fuselage,tail=tail,wing=wing,nacelle=nacelle,lettering=lettering)
