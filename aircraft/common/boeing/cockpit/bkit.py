"""Boeing flight deck kit: control panels in Boeing grey with toggle switches, guards, selectors, annunciators, round gauges, windows and keys; materials, textures and export.
Built on the A350 kit (aircraft/a350-900/cockpit/src/ck.py, imported, not changed).  Import this module first: it puts that kit and the nose of the Boeing type AC_TYPE on the path.
Panel coordinates are millimetres, x right, y down as read by the pilot; the aircraft frame is metres, X aft of the nose, Y right, Z up."""
import os,sys
os.environ.setdefault('AC_TYPE','b737-800'); TYPE=os.environ['AC_TYPE']
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,'../../../..')); A350=os.path.join(ROOT,'aircraft/a350-900/cockpit/src'); sys.dont_write_bytecode=True
sys.path.insert(0,A350)
import ck,geom as _gm,numpy as _np
_gn0=_gm.grid_normals
def _grid_normals(P,cu=False,cv=False):
    """normals of a grid; where the rows are unevenly spaced around a bend the difference formula can point to the wrong side: those take the mean of the faces around them"""
    n=_gn0(P,cu,cv); Q=_np.concatenate([P,P[:1]],0) if cu else P; Q=_np.concatenate([Q,Q[:,:1]],1) if cv else Q; f=_np.cross(Q[1:,1:]-Q[:-1,:-1],Q[:-1,1:]-Q[1:,:-1]); w=_np.zeros(Q.shape)
    for a in(slice(None,-1),slice(1,None)):
        for b in(slice(None,-1),slice(1,None)): w[a,b]+=f
    if cu: w[0]+=w[-1]; w=w[:-1]
    if cv: w[:,0]+=w[:,-1]; w=w[:,:-1]
    if not cu and _np.abs(P[0]-P[-1]).max()<1e-7: w[0]+=w[-1]; w[-1]=w[0]
    if not cv and _np.abs(P[:,0]-P[:,-1]).max()<1e-7: w[:,0]+=w[:,-1]; w[:,-1]=w[:,0]
    L=_np.linalg.norm(w,axis=2,keepdims=True); w=w/(L+1e-30); k=((w*n).sum(2)<.92)&(L[...,0]>1e-12); n=n.copy(); n[k]=w[k]; return n
_gm.grid_normals=_grid_normals
ck.PAN=0x62686C; ck.PAN_D=0x4C5359; PLATE=0x7C848A                           # panel grey, darker recess, lighter plates of the overhead panel
sys.path.insert(0,os.path.join(ROOT,'aircraft/common/boeing/model'))
import fuselage as fu; assert 'boeing' in fu.__file__,fu.__file__
from ck import *
from contextlib import contextmanager
S,C=lambda d: float(np.sin(np.radians(d))),lambda d: float(np.cos(np.radians(d)))
WHT=0xF4F2EA; FACE=0x0C0D0F; DARK=0x23282D; BLU=0x6FA8D8
O=lambda n: f'controls/ovhd/{n}'
LT=lambda n: f'b/lt/{n}'
XR=np.array([[0,0,1.],[1,0,0],[0,1.,0]])                                     # drawing plane (x,y) of a prism -> panel (y up, z out): a side view cut out of a plate that stands on the panel
COL={'AMBER':0xFFA020,'WHITE':0xF2F2EC,'GREEN':0x35F060,'BLUE':0x58B8FF,'BLUED':0x16354E,'PRINT':0x101214,'PRINTW':0xF0EEE6,'PRINTP':0x18191B,'PRINTR':0xF6F2EC,'RED':0xFF2412,'CYAN':0x40E8FF}
CW=lambda t: max(skia.Font(FONT,1/.7).measureText(q) for q in t.split('\n'))     # width of a text of cap height 1
def capfit(t,w,h):
    """cap height (mm) of a legend that fills a cap of w x h"""
    n=t.count('\n')+1; return min((h-.8)/(n+.45*(n-1))*(.56 if n==1 else .92),(w-1.8)/max(.1,CW(t)),(3.4 if n>1 else 3.8) if h<11 else 4.6)
class Atlas(LitAtlas):
    """lit legends; a colour with F in front = the whole cap glows and the lettering stays dark; BLUED = the dim blue of a valve that is where it should be"""
    def cell(s,t,col,w,h):
        key=(t,col,round(w,1),round(h,1))
        if key not in s.d:
            W,H=int(w*s.k),int(h*s.k)
            if s.x+W+4>s.W: s.x=4; s.y+=s.row+6; s.row=0
            assert s.y+H<s.H,'lit atlas full'
            x,y=s.x,s.y; s.x+=W+6; s.row=max(s.row,H); full=col[0]=='F' and col[1:] in COL; pr=col[:5]=='PRINT'; c=rgb(COL[col[1:] if full else col]); L=t.split('\n'); n=len(L); hh=capfit(t,w,h); f=skia.Font(FONT,hh/.7*s.k); f.setSubpixel(True); p=skia.Paint(Color=skia.Color(*c),AntiAlias=True)
            if pr: s.c.drawRect(skia.Rect.MakeXYWH(x-1,y-1,W+2,H+2),skia.Paint(Color=skia.Color(*rgb({'PRINT':0x9BA0A4,'PRINTW':0x202326,'PRINTP':0xE6E4DC,'PRINTR':0xB8221A}[col]))))
            if t=='|': s.c.drawRect(skia.Rect.MakeXYWH(x+W*.06,y+H*.12,W*.88,H*.76),p)
            elif t=='o': s.c.drawRect(skia.Rect.MakeXYWH(x,y,W,H),p)
            else:
                if full: s.c.drawRect(skia.Rect.MakeXYWH(x,y,W,H),p); p=skia.Paint(Color=skia.Color(8,5,4),AntiAlias=True)
                for i,l in enumerate(L): s.c.drawString(l,x+W/2-f.measureText(l)/2,y+H/2+((i-(n-1)/2)*hh*1.45+hh/2)*s.k,f,p)
            s.d[key]=(x/s.W,y/s.H,(x+W)/s.W,(y+H)/s.H)
        a,b,c,d=s.d[key]; return np.array([(a,d),(c,d),(c,b),(a,b)])
LIT=ck.LIT=Atlas(2560,2560,10.)
circle=lambda r,n=48: [(r*np.cos(a),r*np.sin(a)) for a in np.linspace(0,2*np.pi,n,endpoint=False)]
def up(m,ax=2): return m if m.N[:,ax].mean()>0 else m.flip()
class BP(Panel):
    """control panel in the Boeing colour"""
    def __init__(s,name,o,u,v,w,h,ppmm=6.,**k): k.setdefault('bg',DARK); k.setdefault('ts',1.5); super().__init__(name,o,u,v,w,h,ppmm,**k)
    def mod(s,x,y,w,h,col=None,screws=2,holes=(),z=0.):
        """separate panel: engraved plate with quarter-turn fasteners along its two sides"""
        s.rect(x,y,w,h,ck.PAN if col is None else col,1.2); s.rect(x+.25,y+.25,w-.5,h-.5,0x1D2125,1.2,.5); s.plate(x+.4,y+.4,w-.8,h-.8,z,1.2,holes=holes); n=screws
        for i in range(n):
            q=y+4.6+(h-9.2)*(i/(n-1) if n>1 else .5)
            for a in(x+4.2,x+w-4.2): s.screw(a,q,2.1,z)
    def poly_mod(s,pts,screws=(),col=None,holes=(),r=2.5):
        """panel with an outline that is no rectangle"""
        q=rounded_poly(np.array(pts,float),r,n=4,ne=1); q=q if Polygon(q).exterior.is_ccw is False else q[::-1]; s.poly([tuple(a) for a in q],ck.PAN if col is None else col,False); cx,cy=s.w/2,s.h/2
        s.put(prism(np.c_[q[:,0]-cx,cy-q[:,1]],-s.thick,0,bev=.7,holes=[rr(h[2],h[3],h[4] if len(h)>4 else .8,h[0]-cx,cy-h[1]) for h in holes]),cx,cy); [s.screw(a,b,2.1) for a,b in screws]
    def box(s,x,y,w,h,col=LEG,lw=.45): s.rect(x,y,w,h,col,1.5,lw,True)
    def path(s,*p,col=LEG,w=.5): s.line(list(p),col,w)
    # ---- switches
    def tog(s,x,y,prop,name,label=None,pos=('OFF','ON'),vals=(0,1),tip=None,guard=None,closed=None,spring=False,sz=1.,ts=1.75,ls=1.95,labels=None,rest=None,lx=0.,drv=None,alt=None):
        """toggle switch with a white tip; pos and vals from top to bottom; the first and last position are printed above and below, one in the middle at the right.
        guard = colour of the cover, closed = value under the closed cover; spring = both outer positions spring back; rest = springs back to the middle although the property stays (generator switches);
        drv = (property or sum, [(value, place in pos)]) when the lever is drawn from something else than prop; alt = property of the right button"""
        n=len(vals); a0=20.; ang=[(-a0 if i==0 else a0 if i==n-1 else 0.) for i in range(n)]; nm='Sw_'+name; d=10.4*sz
        s.c.drawCircle(x,y,6.3*sz,s.paint(0x1B1F23)); s.put(turned([(0,0),(5.*sz,0),(5.*sz,1.3),(3.7*sz,1.7),(3.7*sz,3.),(2.9*sz,3.6),(0,3.6)],14),x,y,'metal_dark')
        s.put(turned([(0,1.),(1.5*sz,1.),(1.7*sz,9*sz)],10),x,y,'metal',nm); s.put(turned([(0,8.2*sz),(2.5*sz,8.2*sz),(2.8*sz,10.*sz),(3.15*sz,16.*sz),(2.7*sz,18.4*sz),(1.5*sz,19.6*sz),(0,19.9*sz)],14),x,y,'switch_white',nm)
        if rest: P='controls/press/'+nm; anim(nm,'rotate',s.u,s.P(x,y,2.),{'sum':[[P,1.],[prop,.1]]},table=[[0,0.],[.1,0.],[.95,0.],[1.,ang[vals.index(0)]],[1.05,ang[vals.index(0)]],[1.1,ang[vals.index(1)]]])
        elif drv: anim(nm,'rotate',s.u,s.P(x,y,2.),drv[0],table=[[float(v),[-a0,0.,a0][i] if len(pos)>2 else [-a0,a0][i]] for v,i in drv[1]])
        else: anim(nm,'rotate',s.u,s.P(x,y,2.),prop,table=sorted([[float(v),a] for v,a in zip(vals,ang)]))
        act='momentary' if spring else 'set' if n>2 else 'toggle'; v=[vals[-1],vals[0]] if spring else sorted(vals) if n==2 else list(vals); t=dict(zip(vals,[q.replace('\n',' ') for q in pos])); lb=labels or [t.get(q,'') for q in v]; tp=(tip or (label or name).replace('\n',' ')); ctl(nm,prop,act,tp,values=v,labels=lb,alt=alt)
        d1,d2,dx=(14.5*sz+5.6,14.5*sz+2.8,7.3*sz+3.4) if guard else (d,d,7.6*sz)       # above, below, beside
        for i,q in enumerate(pos):
            if q: m=q.count('\n'); s.text(x+lx,y-d1-ts*s.ts*(.5+.75*m),q,ts) if i==0 else s.text(x+lx,y+d2+ts*s.ts*(.5+.75*m),q,ts) if i==len(pos)-1 else s.text(x+dx,y,q,ts,al='l')
        if label: m=label.count('\n'); s.text(x+lx,y-d1-(ts*s.ts*(1.+1.5*pos[0].count('\n'))+1.5 if pos[0] else 0)-ls*s.ts*(.5+.75*m),label,ls)
        if guard: s.cover(x,y,guard,name,prop,act,tp,v,lb,vals[-1] if closed is None else closed,vals,sz,drv,alt)
        return nm
    def cover(s,x,y,col,name,prop,act,tip,v,lb,closed,vals,sz=1.,drv=None,alt=None):
        """hinged cover over a switch: closed at one value, open at the others; a click on it does the same as a click on the switch"""
        w,l,h=14.6*sz,29.*sz,21.6*sz; t=1.2; nd='Gd_'+name; hy=l/2+1.; mat={'red':'guard_red','black':'guard_black'}[col]; sd=[(-l/2,1.),(l/2,2.2),(l/2,h*.52),(l/2-h*.32,h),(-l/2+h*.30,h),(-l/2,h*.62)]
        m=[prism(rounded_poly(sd,[.5,.5,2,3,3,1.5],n=3,ne=1),-t/2,t/2,bev=.3).xf(XR,(k*(w/2-t/2),0,0)) for k in(-1,1)]; top=np.array(rounded_poly(sd,[.5,.5,2,3,3,1.5],n=3,ne=1)); top=top[(top[:,1]>h*.45)]; top=top[np.argsort(-top[:,0])]; g=np.array([[[a,b,c] for b,c in top] for a in(-w/2,w/2)]); f=up(grid(g)); m+=[f,Mesh(f.P-f.N*t,f.N,f.F,f.UV).flip()]
        s.put(join(m),x,y,mat,nd); s.put(prism(rr(w+3,4.6,1.4),0,3.,bev=.5),x,y-hy,'metal_dark'); s.put(cyl((-w/2-1.,0,2.8),(w/2+1.,0,2.8),1.3,n=10),x,y-hy,'metal'); s.rect(x-w/2-1.5,y-l/2-3.5,w+3,l+5,0x1B1F23,2)
        anim(nd,'rotate',s.u,s.P(x,y-hy,2.8),drv[0] if drv else prop,table=sorted([[float(q),0. if q==closed else -98.] for q in([a for a,_ in drv[1]] if drv else vals)])); ctl(nd,prop,act,tip+' (guard)',values=v,labels=lb,alt=alt)
    def sel(s,x,y,pos,prop,name,tip=None,d=15.,ts=1.7,lr=None,title=None,dy=None,h=12.,al=None):
        """selector with a pointer knob: pos = [(angle clockwise from up, label, value)]"""
        lr=lr or d/2+4.6; nm='Knob_'+name; s.c.drawCircle(x,y,d/2+1.4,s.paint(0x1B1F23))
        for a,l,v in pos:
            q=np.radians(a); s.line([(x+(d/2+1.9)*np.sin(q),y-(d/2+1.9)*np.cos(q)),(x+(d/2+3.6)*np.sin(q),y-(d/2+3.6)*np.cos(q))],LEG,.5); c='c' if abs(np.sin(q))<.35 else 'l' if np.sin(q)>0 else 'r'; m=l.count('\n'); s.text(x+lr*np.sin(q),y-(lr+(ts*s.ts*(.5+.75*m) if c=='c' else 0))*np.cos(q),l,ts,al=c)
        if title: s.text(x,y-(dy or lr+ts*4.),title,2.)
        s.knob(x,y,d,'bsel',nm,h=h); anim(nm,'rotate',-s.n,s.P(x,y),prop,table=sorted([[float(v),float(a)] for a,l,v in pos])); ctl(nm,prop,'set' if len(pos)>2 else 'toggle',tip or (title or name).replace('\n',' '),values=[v for a,l,v in pos],labels=[l.replace('\n',' ') for a,l,v in pos])
    def knob(s,x,y,d=14.,style='bsel',node=None,z=0.,h=12.,ptr=0.,parent=None):
        """bsel: ivory pointer knob with a grip bar; bround: ivory fluted knob; bring: dark ring; others from the A350 kit"""
        r=d/2
        if style=='bsel':
            q=rounded_poly([(-r*.42,-r*1.02),(r*.42,-r*1.02),(r*.36,r*.8),(r*.10,r*1.18),(-r*.10,r*1.18),(-r*.36,r*.8)],[r*.3,r*.3,r*.2,r*.06,r*.06,r*.2],n=3,ne=1); s.put(join([turned([(0,.2),(r,.2),(r,2.2),(r*.9,3.2),(0,3.2)],26),prism(q,3.,h,bev=.9)]),x,y,'knob_ivory',node,rot=ptr,parent=parent); s.put(slab(1.,r*.95,h-.02,h+.05,.3,0.,cy=r*.55),x,y,'black_plastic',node,rot=ptr,parent=parent)
        elif style=='bround': s.put(join([turned([(0,.2),(r,.2),(r,1.6),(r*.92,2.2),(0,2.2)],26),fluted(r*.92,2.2,h,14,.6,.9,n=4)]),x,y,'knob_ivory',node,rot=ptr,parent=parent); s.put(slab(.9,r*.6,h-.02,h+.05,.3,0.,cy=r*.5),x,y,'black_plastic',node,rot=ptr,parent=parent)
        elif style=='bgrey': s.put(join([turned([(0,.2),(r,.2),(r,1.6),(r*.92,2.2),(0,2.2)],26),fluted(r*.92,2.2,h,14,.6,.9,n=4)]),x,y,'knob_grey',node,rot=ptr,parent=parent); s.put(slab(.9,r*.6,h-.02,h+.05,.3,0.,cy=r*.5),x,y,'white_paint',node,rot=ptr,parent=parent)
        elif style=='bring': s.put(fluted(r,.4,h,22,.5,.6,n=4),x,y,'knob_dark',node,rot=ptr,parent=parent); s.put(slab(.9,r*.22,h-.02,h+.05,.3,0.,cy=r*.84),x,y,'white_paint',node,rot=ptr,parent=parent)
        else: super().knob(x,y,d,style,node,z,h,ptr,parent)
    def dim(s,x,y,prop,name,label=None,d=12.,tip=None,rng=(0,1),lo='OFF',hi='BRT',h=11.,ls=1.8,arc=True):
        """lighting or volume knob"""
        nm='Knob_'+name
        if arc: s.arc(x,y,d/2+2.6,-135,135,LEG,.4)
        if lo: s.text(x-d/2-.8,y+d/2+2.4,lo,1.4,al='r')
        if hi: s.text(x+d/2+.8,y+d/2+2.4,hi,1.4,al='l')
        if label: s.text(x,y-d/2-4.-ls*s.ts*(.5+.75*label.count('\n')),label,ls)
        s.c.drawCircle(x,y,d/2+1.4,s.paint(0x1B1F23)); s.knob(x,y,d,'bround',nm,h=h); anim(nm,'rotate',-s.n,s.P(x,y),prop,table=[[rng[0],-135.],[rng[1],135.]]); ctl(nm,prop,'drag',tip or (label or name).replace('\n',' '),range=list(rng),step=.05)
    def turn(s,x,y,prop,name,tip,step,rng=None,d=14.,h=14.,fac=12.,style='bround',**k):
        """endless setting knob"""
        nm='Knob_'+name; s.c.drawCircle(x,y,d/2+1.6,s.paint(0x1B1F23)); s.knob(x,y,d,style,nm,h=h); anim(nm,'rotate',-s.n,s.P(x,y),prop,factor=fac); ctl(nm,prop,'drag',tip,step=step,range=rng,**k); return nm
    # ---- lights
    def ann(s,x,y,w,h,text,col,prop,name=None,dim=False,mn=.5,cap=True,z=1.1):
        """annunciator: dark cap whose engraved words glow; dim = also shows the dim blue state (0.2 to 0.7)"""
        nm=name or prop.split('/')[-1]
        if cap: s.rect(x-w/2-.7,y-h/2-.7,w+1.4,h+1.4,0x07080A,.8); s.rect(x-w/2,y-h/2,w,h,0x15171A,.6); s.put(slab(w,h,-1.,z,.6,.25),x,y); hh=capfit(text,w-.4,h-.4); s.text(x,y,text,hh/s.ts,0x34393E,glow=False)
        s.lamp(x,y,w-.4,h-.4,text,col,prop,mn if not dim else .7,99,nm,z+.06)
        if dim: s.lamp(x,y,w-.4,h-.4,text,'BLUED',prop,.2,.7,nm+'_dim',z+.03)
    def lamp(s,x,y,w,h,t,col,prop,mn,mx,nm,z=.4,parent=None):
        u=LIT.cell(t,col,w,h); nd='Lit_'+nm; m=flat_rect(w,h,z); m.UV=u; k=2
        while nd in sc.nodes: nd=f'Lit_{nm}_{k}'; k+=1
        s.put(m,x,y,'legend_lit',nd,parent=parent); anim(nd,'visible',prop=prop,min=mn,max=mx)
    def push(s,x,y,w,h,cap,prop,name,tip,act='momentary',col=None,lit=None,side=None,label=None,ls=1.8,face=KEY,val=None,z=3.,ts=None,capcol=LEG,**k):
        """push-button; lit = (text, colour, property, min) glows on its cap"""
        nm='Pb_'+name; s.key(x,y,w,h,z,node=nm,face=face,well=.6)
        if cap: L=cap.split('\n'); s.text(x,y,cap,min(ts or 2.4,(w-2.)/CW(cap)/s.ts,(h-1.2)/len(L)/1.35/s.ts),capcol)
        if label: d=h/2+1.8+ls*s.ts*(.5+.75*label.count('\n')); s.text(*{'t':(x,y-d),'b':(x,y+d),'l':(x-w/2-1.8,y),'r':(x+w/2+1.8,y)}[side or 't'],label,ls,al={'l':'r','r':'l'}.get(side,'c'))
        if lit: s.lamp(x,y,w-1.,h-1.,lit[0],lit[1],lit[2],lit[3] if len(lit)>3 else .5,99,name,z+.06,parent=nm)
        anim(nm,'translate',-s.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,prop,act,tip,value=val,**k); return nm
    # ---- round gauges
    def dial(s,x,y,R,bez=3.2,z=2.6,square=False,glass=True):
        """black face with a raised ring"""
        s.c.drawCircle(x,y,R+bez,s.paint(0x0A0B0D)); s.e.drawCircle(x,y,R+bez,s.paint(0)); s.c.drawCircle(x,y,R,s.paint(FACE)); o=rr(2*(R+bez),2*(R+bez),bez+2.,n=6) if square else circle(R+bez,40); s.put(prism(o,0,z,bev=.8,holes=[circle(R,40)]),x,y,'black_plastic')
        if square: [s.screw(x+i*(R+bez-3.),y+j*(R+bez-3.),1.5,z) for i in(-1,1) for j in(-1,1)]
        if glass: s.put(prism(circle(R,32),z-.7,z-.5),x,y,'glass_instrument')
    def ticks(s,x,y,r0,r1,vals,ang,w=.5,col=WHT):
        for v in vals: q=np.radians(ang(v)); s.line([(x+r0*np.sin(q),y-r0*np.cos(q)),(x+r1*np.sin(q),y-r1*np.cos(q))],col,w)
    def nums(s,x,y,r,vals,ang,h=2.,fmt=str,col=WHT):
        for v in vals: q=np.radians(ang(v)); s.text(x+r*np.sin(q),y-r*np.cos(q),fmt(v),h,col)
    def needle(s,x,y,r,name,prop,table,w=1.3,tail=.22,mat='needle_white',z=1.,hub=2.4):
        nd='Needle_'+name; s.put(prism([(-w/2,-r*tail),(w/2,-r*tail),(w/2,r*.72),(.12,r),(-.12,r),(-w/2,r*.72)],z,z+.35),x,y,mat,nd); s.put(turned([(0,z),(hub,z),(hub,z+.8),(0,z+.9)],16),x,y,'black_plastic',nd); anim(nd,'rotate',-s.n,s.P(x,y),prop,table=table)
    # ---- windows
    def win(s,x,y,w,h,screen,px,part=(0,0,1,1),fr=1.3):
        """window that shows a part (u0,v0,u1,v1) of a display; needs a hole of its size in the plate"""
        a,b,c,d=part; m=flat_rect(w,h,-.9); m.UV=np.array([(a,d),(c,d),(c,b),(a,b)],float); s.rect(x-w/2-fr,y-h/2-fr,w+2*fr,h+2*fr,0x060708,.8); s.put(m,x,y,'screen_'+screen,'DU_'+screen); s.put(prism(rr(w+2*fr,h+2*fr,1.),-2.4,.8,bev=.25,holes=[rr(w,h,.4)]),x,y,'black_gloss'); scr(screen,px)
    def square_du(s,x,y,screen,px=(1024,1024),w=203.,g=171.,z=4.6):
        """8 x 8 inch display unit: frame with a sloping inner edge, brightness sensor, glass"""
        s.put(flat_rect(g,g,.5),x,y,'screen_'+screen,'DU_'+screen); s.rect(x-w/2-1,y-w/2-1,w+2,w+2,0x0C0E10,4); s.put(prism(rr(w,w,5.,n=5),-5.,z,bev=1.2,holes=[rr(g+7,g+7,4.)]),x,y,'du_frame'); a,b=rr(g+7.2,g+7.2,4.,n=5),rr(g-.4,g-.4,1.2,n=5); s.put(up(grid(np.stack([np.c_[a,np.full(len(a),z-.7)],np.c_[b,np.full(len(b),.65)]],1),cu=True)),x,y,'black_plastic')
        for i in(-1,1):
            for j in(-1,1): s.put(turned([(0,z),(2.2,z),(2.2,z+.4),(1.7,z+.6),(0,z+.6)],12),x+i*(w/2-5.4),y+j*(w/2-5.4),'metal_dark')
        scr(screen,px)
def scr(screen,px):
    if screen not in [d['id'] for d in displays]: displays.append(dict(id=screen,size=list(px)))
def deck(name,o,tilt,w,h,ppmm=6.,yaw=0.,**k):
    """panel whose upper edge has its middle at o, tilted from the vertical (90 = lies flat, facing up), turned by yaw about the vertical (+ = the right end comes aft)"""
    u=np.array([S(yaw),C(yaw),0.]); f=np.array([C(yaw),-S(yaw),0.]); v=f*S(tilt)+np.array([0,0,-C(tilt)]); return BP(name,np.asarray(o,float)-u*w/2000,u,v,w,h,ppmm,**k)
@contextmanager
def moved(D):
    """everything added to the scene inside this block is shifted by D (parts of the A350 kit that use its own coordinates)"""
    D=np.asarray(D,float); n0={(n,m):len(l) for n,d in sc.nodes.items() for m,l in d.items()}; a0=len(anims); yield
    for n,d in sc.nodes.items():
        for m,l in d.items():
            for i in range(n0.get((n,m),0),len(l)): g,fx=l[i]; q=g.copy(); q.P=q.P+D; l[i]=(q,fx)
    for a in anims[a0:]:
        if 'pivot' in a: a['pivot']=[round(float(v+w),5) for v,w in zip(a['pivot'],D)]
def loft(secs,mat,node=None,parent=None,tile=None,caps=True,smooth=35.):
    m=sweep(np.array(secs),None,smooth=smooth,caps=caps); m=m if m.volume()>0 else m.flip(); (tadd(mat,m,tile,node,parent) if tile else add(mat,m,node,parent)); return m
