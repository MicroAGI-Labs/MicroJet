"""Cockpit construction kit: textured control panels (art drawn with Skia from vector text), 3-D switches, knobs, displays.
Geometry is in the aircraft frame (X aft of the nose tip, Y right, Z up, metres); panel coordinates are millimetres, x right, y down."""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,'../../../..'))
sys.path.insert(0,os.path.join(HERE,'../../model/src'))
import numpy as np, skia
from geom import *
from geom import _polys
import geom as _g
def prism(outline,h0,h1,o=(0,0,0),ex=(1,0,0),ey=(0,1,0),ez=None,bev=0.,smooth=30.,holes=()):
    """geom.prism with the hole order matched to the order shapely returns after insetting (needed for bevelled plates with several holes)"""
    holes=[np.asarray(h)[:,:2] for h in holes]
    if bev>0 and len(holes)>1:
        for _ in range(3):
            pg=shapely.geometry.polygon.orient(Polygon(np.asarray(outline)[:,:2],holes)); inn=max(_polys(pg.buffer(-bev,join_style=2)),key=lambda q:q.area); ci=np.array([np.asarray(r.coords)[:-1].mean(0) for r in inn.interiors]); ch=np.array([h.mean(0) for h in holes]); od=[int(np.argmin(((ch-c)**2).sum(1))) for c in ci]
            if od==list(range(len(holes))): break
            holes=[holes[i] for i in od]
        else: raise RuntimeError('hole order')
    return _g.prism(outline,h0,h1,o,ex,ey,ez,bev,smooth,holes)
FONT=skia.Typeface.MakeFromFile(os.path.join(ROOT,'src/avionics/font/MicroJetPanel.ttf')); MONO=skia.Typeface.MakeFromFile(os.path.join(ROOT,'src/avionics/font/MicroJetMono.ttf'))
def rgb(h): return ((h>>16)&255,(h>>8)&255,h&255)
def lin(h): c=np.array(rgb(h))/255.; return tuple(np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4))
LEG=0xEFECE1; PAN=0x7F8C99; PAN_D=0x6B7783; KEY=0x17191C; KEY2=0x24272B; CREAM=0xD9D3C3; LBL=0xE9E6DA; GRN=0x5FD08A; AMB=0xE79A35; RED=0xB01C18; CYN=0x64C8E8
sc=Scene(); anims=[]; controls=[]; displays=[]; panels=[]
CUR=['Cockpit']
def add(mat,m,node=None,parent=None): sc.add(node or CUR[0],mat,m,parent=parent)
def anim(node,type,axis=None,pivot=None,prop=None,**k):
    d=dict(node=node,type=type)
    if axis is not None: d['axis']=[round(float(v),6) for v in axis]
    if pivot is not None: d['pivot']=[round(float(v),5) for v in pivot]
    d['prop']=prop; d.update(k); anims.append(d)
def ctl(node,prop,action,tooltip,**k):
    d=dict(node=node,prop=prop,action=action,tooltip=tooltip); d.update({a:b for a,b in k.items() if b is not None}); controls.append(d)

# ------------------------------------------------------------------------------------------------ 2-D helpers (local mm, y UP)
def rr(w,h,r,cx=0,cy=0,n=5): r=min(r,w/2-1e-3,h/2-1e-3); return rrect(cx,cy,w,h,max(r,.01),n=n,ne=1)
def slab(w,h,z0,z1,r=1.,bev=.4,cx=0,cy=0,holes=(),n=5): return prism(rr(w,h,r,cx,cy,n),z0,z1,bev=bev,holes=holes)
def rev(prof,n=40,c=(0,0),crease=25.): return revolve([(b,a) for a,b in prof][::1],n,(c[0],c[1],0),(0,0,1),crease=crease)   # prof: (radius, z) from bottom centre outwards/up
def turned(prof,n=40,c=(0,0)):
    """solid of revolution about z, profile [(r,z)...] bottom->top, orientation fixed outward"""
    m=rev(prof,n,c); v=m.volume(); return m.flip() if v<0 else m
def fluted(r,z0,z1,k=16,d=.6,bev=.6,n=6):
    a=np.linspace(0,2*np.pi,k*n,endpoint=False); q=r-d*(.5-.5*np.cos(a*k))**1.6; return prism(np.c_[q*np.cos(a),q*np.sin(a)],z0,z1,bev=bev,smooth=50)

class Panel:
    """a flat control panel with its own art texture; everything drawn at (x,y) mm also becomes the texture of keys mounted there"""
    def __init__(s,name,o,u,v,w,h,ppmm=6.,bg=PAN,thick=6.,mat=None,rough=.52,ts=1.):
        s.name=name; s.u=unit(u); s.v=unit(v); s.n=np.cross(s.v,s.u); s.o=np.asarray(o,float); s.w=w; s.h=h; s.k=ppmm; s.W=int(np.ceil(w*ppmm/4)*4); s.H=int(np.ceil(h*ppmm/4)*4); s.R=np.stack([s.u,-s.v,s.n],1)*.001; s.mat=mat or 'panel_'+name; s.rough=rough; s.thick=thick; s.items=[]; s.ts=ts
        s.S=skia.Surface(s.W,s.H); s.c=s.S.getCanvas(); s.c.scale(ppmm,ppmm); s.E=skia.Surface(s.W//2,s.H//2); s.e=s.E.getCanvas(); s.e.scale(ppmm/2,ppmm/2); s.c.clear(skia.Color(*rgb(bg))); s.e.clear(skia.ColorBLACK); panels.append(s)
    # ---- placement
    def P(s,x,y,z=0.): return s.o+(s.u*x+s.v*y+s.n*z)*.001
    def put(s,m,x,y,mat=None,node=None,rot=0.,parent=None,node_mat_uv=True):
        """local mesh (mm, y up, z out) -> aircraft frame. mat None = panel art texture"""
        if rot: a=np.radians(rot); m=m.xf(np.array([[np.cos(a),np.sin(a),0],[-np.sin(a),np.cos(a),0],[0,0,1.]]))
        q=m.copy()
        if mat is None: q.UV=np.c_[(m.P[:,0]+x)/s.w*(s.w*s.k/s.W),(y-m.P[:,1])/s.h*(s.h*s.k/s.H)]
        q=q.xf(s.R,s.P(x,y)); add(mat or s.mat,q,node,parent); return q
    def plate(s,x,y,w,h,z=0.,r=1.5,t=None,bev=.7,holes=()):
        """visible panel module slab with art on top"""
        t=s.thick if t is None else t; s.put(slab(w,h,z-t,z,r,bev,holes=[rr(q[2],q[3],q[4] if len(q)>4 else .8,q[0]-x-w/2,y+h/2-q[1]) for q in holes]),x+w/2,y+h/2)   # holes: (cx,cy,w,h[,r]) in panel mm
    # ---- art
    def paint(s,col,a=255,st=0,aa=True): return skia.Paint(Color=skia.Color(*rgb(col),a),AntiAlias=aa,Style=skia.Paint.kStroke_Style if st else skia.Paint.kFill_Style,StrokeWidth=st)
    def rect(s,x,y,w,h,col,r=0.,st=0.,glow=False,a=255):
        q=skia.Rect.MakeXYWH(x,y,w,h); s.c.drawRoundRect(q,r,r,s.paint(col,a,st)); 
        s.e.drawRoundRect(q,r,r,s.paint(col if glow else 0,a,st))                    # opaque paint also hides back-lit art underneath
    def text(s,x,y,t,h=2.6,col=LEG,al='c',glow=True,font=FONT,rot=0,a=255,sx=1.):
        """h = cap height (mm); y = vertical centre; multi-line with '\\n'"""
        h*=s.ts; L=t.split('\n'); f=skia.Font(font,h/.7); f.setSubpixel(True); f.setScaleX(sx); f.setEdging(skia.Font.Edging.kAntiAlias)
        for i,l in enumerate(L):
            w=f.measureText(l); yy=(i-(len(L)-1)/2)*h*1.5+h/2; xx={'c':-w/2,'l':0,'r':-w}[al]
            for c,ok in ((s.c,True),(s.e,glow)):
                if ok: c.save(); c.translate(x,y); c.rotate(rot); c.drawString(l,xx,yy,f,s.paint(col,a)); c.restore()
    def line(s,pts,col=LEG,w=.45,glow=True,a=255):
        p=skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]
        for c in ((s.c,s.e) if glow else (s.c,)): c.drawPath(p,s.paint(col,a,w))
    def circ(s,x,y,r,col=LEG,st=.45,glow=True,a=255):
        for c in ((s.c,s.e) if glow else (s.c,)): c.drawCircle(x,y,r,s.paint(col,a,st))
    def arc(s,x,y,r,a0,a1,col=LEG,w=.45,glow=True):
        for c in ((s.c,s.e) if glow else (s.c,)): c.drawArc(skia.Rect.MakeXYWH(x-r,y-r,2*r,2*r),a0-90,a1-a0,False,s.paint(col,255,w))
    def poly(s,pts,col=LEG,glow=True):
        p=skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; p.close()
        for c in ((s.c,s.e) if glow else (s.c,)): c.drawPath(p,s.paint(col))
    def frame(s,x,y,w,h,title=None,col=LEG,r=2.,th=2.7,al='c'):
        """white outline group box with a title breaking the upper line"""
        s.rect(x,y,w,h,col,r,.4,True)
        if title: f=skia.Font(FONT,th/.7); tw=f.measureText(title)*s.ts; tx=x+w/2 if al=='c' else x+5+tw/2; s.rect(tx-tw/2-1.5,y-1.5,tw+3,3.,PAN); s.e.drawRect(skia.Rect.MakeXYWH(tx-tw/2-1.5,y-1.5,tw+3,3),s.paint(0)); s.text(tx,y,title,th)
    def module(s,x,y,w,h,screws=True,z=0.,col=None,r=1.5,holes=()):
        """separate panel module: shaded edge + quarter-turn fasteners"""
        if col is not None: s.rect(x,y,w,h,col,r)
        s.rect(x+.25,y+.25,w-.5,h-.5,0x2E353C,r,.5); s.plate(x+.4,y+.4,w-.8,h-.8,z,r,holes=holes)
        if screws:
            for a in ((x+4.2,y+4.2),(x+w-4.2,y+4.2),(x+4.2,y+h-4.2),(x+w-4.2,y+h-4.2)): s.screw(*a)
    def screw(s,x,y,r=2.4,z=0.):
        s.rect(x-r-.5,y-r-.5,2*r+1,2*r+1,0x2A3036,r+.5); m=turned([(0,-.2),(r,-.2),(r,.35),(r-.35,.6),(0,.6)],18); s.put(m,x,y,'metal_dark'); a=hash((round(x),round(y)))%180; s.put(slab(2*r-.6,.55,.55,.64,.1,0.),x,y,'black_plastic',rot=a)
    # ---- keys
    def key(s,x,y,w,h,z=3.,art=True,face=KEY,r=1.2,well=.9,node=None,bev=.55,mat=None,edge=0x0B0C0E):
        """push-button in a dark well"""
        s.rect(x-w/2-well,y-h/2-well,w+2*well,h+2*well,0x101214,r+.6)
        if art: s.rect(x-w/2-.2,y-h/2-.2,w+.4,h+.4,edge,r); s.rect(x-w/2+bev*.6,y-h/2+bev*.6,w-bev*1.2,h-bev*1.2,face,max(r-.4,.2))
        s.put(slab(w,h,-1.,z,r,bev),x,y,mat,node)
    def bezel(s,x,y,w,h,t=1.3,z=1.4,r=1.4,mat='black_plastic'):
        o=rr(w+2*t,h+2*t,r+t*.5); i=rr(w,h,r); s.put(prism(o,-.5,z,bev=.35,holes=[i]),x,y,mat)
    def korry(s,x,y,label=None,top='',bot='',w=15.,h=15.,prop=None,lit=(),name=None,tip=None,lab_dy=None,act='toggle',vals=None,guard=None,ls=2.5,bar=False):
        """Airbus dual-legend push-button.  lit: [(half 't'|'b'|'f', text, colour, prop, min, max)] -> emissive legend nodes"""
        nm=name or ('Pb_'+(label or top or bot).replace('\n','_').replace(' ','_').replace('/','_')+f'_{int(x)}_{int(y)}_{s.name}')
        live=prop is not None; s.bezel(x,y,w+.6,h+.6,1.1,1.1); s.key(x,y,w,h,1.8,node=nm if live else None,well=.5)
        s.line([(x-w/2+1,y),(x+w/2-1,y)],0x060708,.4,False)
        for t,dy in ((top,-h/4),(bot,h/4)):
            if t: s.text(x,y+dy,t,min(2.7,(w-1.6)/max(1,len(t))/.66)/s.ts,0x2C3036,glow=False)
        if bar: 
            for dx in (-1.8,0,1.8): s.line([(x+dx-.6,y+h/4+1.4),(x+dx,y+h/4-1.4),(x+dx+.6,y+h/4+1.4)],0x33373C,.35,False)
        if label: s.text(x,y+(lab_dy if lab_dy is not None else -h/2-2.3-ls*s.ts*(.75+.75*label.count('\n'))),label,ls)
        for half,t,col,pr,mn,mx in lit: s.lit(x,y+{'t':-h/4,'b':h/4,'f':0}[half],w-1.4,h/2-1.2 if half!='f' else h-1.6,t,col,pr,mn,mx,nm,1.92,parent=nm if live else None)
        if live:
            anim(nm,'translate',-s.n,None,'controls/press/'+nm,factor=.0018); ctl(nm,prop,act,tip or (label or '').replace('\n',' '),values=vals)
        if guard: s.guard(x,y,w+5,h+5,guard,nm)
        return nm
    def guard(s,x,y,w,h,col,nm=None):
        m='guard_red' if col=='red' else 'guard_black' if col=='black' else 'guard_yellow'; z=11.
        rim=prism(rr(w,h,2.),z-1.2,z,bev=.4,holes=[rr(w-4,h-4,1.2)]); wl=prism(rr(w,h,2.),0,z-1.2,holes=[rr(w-1.6,h-1.6,1.4)]); s.put(join([rim]),x,y,m); s.put(join([slab(1.4,h,1,z-1,.3,.2,cx=k*(w/2-.7)) for k in (-1,1)]+[slab(w,1.4,1,z-1,.3,.2,cy=h/2-.7)]),x,y,m); s.put(slab(w+2,3.,0,4.5,1.,.5,cy=h/2+1.),x,y,'metal_dark'); s.put(slab(w-3.6,h-3.6,z-1.,z-.5,1.,0.),x,y,'guard_clear')
    def lit(s,x,y,w,h,t,col,prop,mn,mx,base,z,parent=None):
        u=LIT.cell(t,col,w,h); nd=f"Lit_{base}_{t.replace('|','bar')}".replace(' ','_').replace('/','_').replace('\n','_'); m=slab(w,h,z,z+.06,.5,0.); m=Mesh(*(lambda q:(q.P,q.N,q.F))(flat_rect(w,h,z+.07)),UV=u); s.put(m,x,y,'legend_lit',nd,parent=parent); anim(nd,'visible',prop=prop,min=mn,max=mx)
    # ---- rotary controls
    def knob(s,x,y,d=14.,style='cream',node=None,z=0.,h=12.,ptr=0.,parent=None):
        r=d/2
        s.circ(x,y,r+1.6,0x1C2024,0.,False) if False else s.c.drawCircle(x,y,r+1.8,s.paint(0x20262B))
        if style in('cream','grey','black'):       # Airbus pointer knob: skirt + raised grip bar with index line
            m={'cream':'knob_cream','grey':'knob_grey','black':'black_plastic'}[style]; b=turned([(0,.2),(r,.2),(r,1.6),(r-.8,2.6),(r*.80,3.2),(0,3.2)],36); bar=prism(rr(d*.40,d*.98,d*.16,n=6),3.,h,bev=1.1); s.put(join([b,bar]),x,y,m,node,rot=ptr,parent=parent); s.put(slab(1.1,d*.40,h-.03,h+.05,.3,0.,cy=d*.27),x,y,'white_paint' if style!='cream' else 'black_plastic',node,rot=ptr,parent=parent)
        elif style=='flute': s.put(join([turned([(0,.2),(r+1.2,.2),(r+1.2,1.2),(r+.3,2.),(0,2.)],36),fluted(r,2.,h,18,.55,1.)]),x,y,'knob_grey',node,rot=ptr,parent=parent); s.put(slab(.9,r*.55,h-.03,h+.05,.3,0.,cy=r*.6),x,y,'white_paint',node,rot=ptr,parent=parent)
        elif style=='ring': s.put(fluted(r,.6,h,28,.5,.7),x,y,'knob_dark',node,rot=ptr,parent=parent)
        elif style=='dim': s.put(join([turned([(0,.2),(r,.2),(r,1.),(r*.86,1.8),(0,1.8)],30),fluted(r*.8,1.8,h,12,.5,.8)]),x,y,'knob_cream',node,rot=ptr,parent=parent); s.put(slab(.8,r*.5,h-.03,h+.05,.2,0.,cy=r*.45),x,y,'black_plastic',node,rot=ptr,parent=parent)
    def rotary(s,x,y,d,pos,prop=None,name=None,style='cream',title=None,lr=None,ts=2.3,tip=None,start=None,h=12.,rng=None,titledy=None):
        """selector with detents: pos = [(angle deg cw from up, label, value)]"""
        lr=lr or d/2+5.; 
        for a,l,v in pos:
            q=np.radians(a); p0=(x+(d/2+2.2)*np.sin(q),y-(d/2+2.2)*np.cos(q)); p1=(x+(d/2+4.)*np.sin(q),y-(d/2+4.)*np.cos(q)); s.line([p0,p1],LEG,.5); al='c' if abs(np.sin(q))<.35 else ('l' if np.sin(q)>0 else 'r'); s.text(x+lr*np.sin(q),y-(lr+(.6 if al=='c' else 0))*np.cos(q),l,ts,al=al)
        if title: s.text(x,y-(titledy if titledy else lr+ts*2.6),title,2.6)
        nm=name if prop else None; a0=pos[0][0] if prop else (start if start is not None else pos[len(pos)//2][0]); s.knob(x,y,d,style,nm,h=h,ptr=0. if prop else a0)
        if prop: anim(nm,'rotate',-s.n,s.P(x,y),prop,table=[[float(v),float(a)] for a,l,v in sorted(pos,key=lambda q:q[2])]); ctl(nm,prop,'set',tip or title or name,values=[v for a,l,v in pos],labels=[l.replace('\n',' ') for a,l,v in pos])
    def pot(s,x,y,d,prop,name,label=None,style='dim',lo='OFF',hi='BRT',tip=None,h=11.,rng=(0,1)):
        s.arc(x,y,d/2+3.4,-135,135,LEG,.5); s.poly([(x+(d/2+3.4)*.62,y+(d/2+3.4)*.62),(x+(d/2+5.2)*.78,y+(d/2+3)*.66),(x+(d/2+3.)*.72,y+(d/2+5.)*.78)]) if False else None
        if lo: s.text(x-d/2-1.,y+d/2+3.4,lo,1.9)
        if hi: s.text(x+d/2+1.,y+d/2+3.4,hi,1.9)
        if label: s.text(x,y-d/2-4.6-2.3*s.ts*(.4+.75*label.count('\n')),label,2.3)
        s.knob(x,y,d,style,name,h=h); anim(name,'rotate',-s.n,s.P(x,y),prop,table=[[rng[0],-135.],[rng[1],135.]]); ctl(name,prop,'drag',tip or label or name,range=list(rng),step=.05)
    def toggle(s,x,y,prop=None,name=None,label=None,pos=('ON','OFF'),vals=(1,0),tip=None,ls=2.4,ts=2.2,guard=False,three=False,start=1,side='r',sz=1.,spring=False):
        """metal bat toggle; pos listed from top to bottom"""
        k=sz; s.put(prism([(5.2*k*np.cos(a),5.2*k*np.sin(a)) for a in np.arange(6)*np.pi/3],0,1.8,bev=.3),x,y,'metal'); s.put(turned([(0,1.8),(3.5*k,1.8),(3.5*k,3.4),(2.9*k,4.),(0,4.)],24),x,y,'metal'); bat=turned([(0,1.),(1.3*k,1.),(1.25*k,8*k),(1.7*k,13*k),(2.2*k,17.4*k),(1.9*k,18.6*k),(1.*k,19.3*k),(0,19.4*k)],20)
        nm=name if prop else None; a0=24.
        if nm: s.put(bat,x,y,'metal',nm); t=[[float(v),(-a0 if i==0 else a0 if i==len(vals)-1 else 0.)] for i,v in enumerate(vals)]; anim(nm,'rotate',s.u,s.P(x,y,2.),prop,table=sorted(t)); ctl(nm,prop,'momentary' if spring else 'set' if len(vals)>2 else 'toggle',tip or label or name,values=[vals[-1],vals[0]] if spring else sorted(vals))   # + about u tips towards +v (down)
        else: s.put(bat.xf(rot((1,0,0),-a0 if start==0 else a0 if start==len(pos)-1 else 0.),(0,0,2.)),x,y,'metal')
        n=len(pos)
        for i,t in enumerate(pos):
            if t: s.text(x+(6.6*k if side=='r' else -6.6*k),y+(-7. if i==0 else 7. if i==n-1 else 0.)*k*.95,t,ts,al='l' if side=='r' else 'r')
        if label: s.text(x,y-17.*k-ls*s.ts*(.35+.75*label.count('\n')),label,ls)
    def display(s,x,y,w,h,screen,px,z=-1.5,node=None,bez=2.,mat=None):
        """LCD quad (0..1 UV, origin top-left) recessed in a dark frame; x,y = centre"""
        nd=node or 'DU_'+screen; m=flat_rect(w,h,z); s.put(m,x,y,'display:'+screen,nd); s.rect(x-w/2-bez,y-h/2-bez,w+2*bez,h+2*bez,0x08090A,1.)
        o=rr(w+2*bez,h+2*bez,1.6); i=rr(w,h,.4); s.put(prism(o,-2.,.9,bev=.3,holes=[i]),x,y,mat or 'black_gloss')
        if screen not in [d['id'] for d in displays]: displays.append(dict(id=screen,size=list(px)))
    def du(s,x,y,screen,px,w=331.,h=207.,b=10.,z=5.,labels=True):
        """15.4 in landscape display unit: proud dark frame, glossy flush glass, brightness rockers on the upper edge"""
        nd='DU_'+screen; s.put(flat_rect(w,h,z-1.1),x,y,'display:'+screen,nd); W,H=w+2*b,h+2*b+4
        s.put(prism(rr(W,H,5.,n=8),-6.,z,bev=1.1,holes=[rr(w,h,1.5)]),x,y,'du_frame'); s.put(prism(rr(w+3.2,h+3.2,2.),z-.02,z+.12,bev=0.,holes=[rr(w-.2,h-.2,1.2)]),x,y,'black_gloss')
        if labels:
            for k in(-1,1): s.put(slab(15.,4.6,z-.5,z+1.,1.2,.35),x+k*w*.43,y-h/2-6.3,'black_plastic'); s.put(slab(1.8,.35,z+1.,z+1.05,.1,0.),x+k*w*.43-4.6,y-h/2-6.3,'white_paint'); s.put(join([slab(2.2,.4,z+1.,z+1.05,.1,0.),slab(.4,2.2,z+1.,z+1.05,.1,0.)]),x+k*w*.43+4.6,y-h/2-6.3,'white_paint')
            for a in(-1,1):
                for c in(-1,1): s.put(turned([(0,z),(1.7,z),(1.7,z+.25),(0,z+.25)],14),x+a*(W/2-4.6),y+c*(H/2-4.6),'metal_dark')
        if screen not in [d['id'] for d in displays]: displays.append(dict(id=screen,size=list(px)))
    def lcd(s,x,y,w,h,screen,px):
        """small LCD window (needs a hole w x h in the plate)"""
        s.put(flat_rect(w,h,-1.4),x,y,'display:'+screen,'DU_'+screen); s.put(prism(rr(w+2.6,h+2.6,1.4),-3.,.7,bev=.3,holes=[rr(w,h,.7)]),x,y,'black_gloss')
        if screen not in [d['id'] for d in displays]: displays.append(dict(id=screen,size=list(px)))
    def btn(s,x,y,w=13.,h=10.,label=None,cap=None,prop=None,lit=None,name=None,tip=None,z=3.4,ls=2.1,side='b',act='toggle',val=None,face=KEY,litcol='GREEN'):
        """glareshield style push-button: optional caption on the cap, legend beside it, green bar light on the cap"""
        nm=name or f"Btn_{(label or cap or 'x').replace(' ','_').replace('/','_').replace(chr(10),'_')}_{int(x)}_{s.name}"; s.key(x,y,w,h,z,node=nm if prop else None,face=face,well=.6)
        if cap: s.text(x,y+(1.2 if lit else 0),cap,min(2.6,(w-2)/max(len(q) for q in cap.split(chr(10)))/.62)/s.ts)
        if label:
            n=label.count(chr(10)); d=h/2+1.6+ls*(.6+.75*n); xx,yy,al={'b':(x,y+d,'c'),'t':(x,y-d,'c'),'l':(x-w/2-1.6,y,'r'),'r':(x+w/2+1.6,y,'l')}[side]; s.text(xx,yy,label,ls,al=al)
        if lit: s.lit(x,y-h/2+2.1,w*.62,1.9,'|',litcol,lit[0],lit[1],lit[2],nm,z+.06,parent=nm if prop else None)
        if prop: anim(nm,'translate',-s.n,None,'controls/press/'+nm,factor=.0016); ctl(nm,prop,act,tip or label or cap,value=val)
        return nm
    def save(s,d):
        os.makedirs(d,exist_ok=True); s.S.makeImageSnapshot().save(f'{d}/{s.name}.png',skia.kPNG); s.E.makeImageSnapshot().save(f'{d}/{s.name}_emissive.png',skia.kPNG)
def flat_rect(w,h,z): return Mesh([(-w/2,-h/2,z),(w/2,-h/2,z),(w/2,h/2,z),(-w/2,h/2,z)],[(0,0,1)]*4,[(0,1,2),(0,2,3)],[(0,1),(1,1),(1,0),(0,0)])

class LitAtlas:
    """annunciator legends (emissive), one cell per distinct text/colour/size"""
    def __init__(s,W=2048,H=2048,k=14.): s.W,s.H,s.k=W,H,k; s.S=skia.Surface(W,H); s.c=s.S.getCanvas(); s.c.clear(skia.ColorBLACK); s.x=s.y=4; s.row=0; s.d={}
    def cell(s,t,col,w,h):
        key=(t,col,round(w,1),round(h,1))
        if key not in s.d:
            W,H=int(w*s.k),int(h*s.k)
            if s.x+W+4>s.W: s.x=4; s.y+=s.row+6; s.row=0
            assert s.y+H<s.H,'lit atlas full'
            x,y=s.x,s.y; s.x+=W+6; s.row=max(s.row,H); C=rgb({'AMBER':0xFFA020,'WHITE':0xF2F2EC,'GREEN':0x35F060,'BLUE':0x58B8FF,'RED':0xFF2412,'CYAN':0x40E8FF}[col]); L=t.split('\n')
            hh=min(h*(.62 if len(L)==1 else .36),(w-1.)/max(1,max(len(q) for q in L))/.62,3.3 if h<9 else 4.6); f=skia.Font(FONT,hh/.7*s.k); p=skia.Paint(Color=skia.Color(*C),AntiAlias=True)
            if t=='|': [s.c.drawRect(skia.Rect.MakeXYWH(x+W*.12,y+H*.3,W*.76,H*.4),p)]
            else:
                for i,l in enumerate(L): s.c.drawString(l,x+W/2-f.measureText(l)/2,y+H/2+((i-(len(L)-1)/2)*hh*1.45+hh/2)*s.k,f,p)
            s.d[key]=(x/s.W,y/s.H,(x+W)/s.W,(y+H)/s.H)
        a,b,c,d=s.d[key]; return np.array([(a,d),(c,d),(c,b),(a,b)])
LIT=LitAtlas()
def boxuv(m,scale=1.):
    """dominant-axis planar mapping in metres*scale (tileable detail textures)"""
    q=m.copy(); a=np.argmax(np.abs(m.N[m.F].sum(1)),1); P=m.P[m.F].reshape(-1,3); N=m.N[m.F].reshape(-1,3); ax=np.repeat(a,3); uv=np.where((ax==0)[:,None],P[:,[1,2]],np.where((ax==1)[:,None],P[:,[0,2]],P[:,[0,1]]))*scale; return Mesh(P,N,np.arange(len(P)).reshape(-1,3),uv)
def tadd(mat,m,scale=1.,node=None,parent=None): add(mat,boxuv(m,scale),node,parent)
