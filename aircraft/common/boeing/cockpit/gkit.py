"""Additions to the kit for the later flight decks (777, 787, 747-400): square switches with lit legends and hinged lids, small keys with printed words, stabiliser indicator.  Import after bkit; the functions become methods of BP."""
from bkit import *
OFFCAP=0x15171A; UNLIT=0x2E3338
def sq(s,x,y,prop,name,label=None,tip=None,top=None,low=None,w=17.,h=14.6,act='toggle',values=(0,1),labels=('OFF','ON'),lid=None,side='t',ls=1.8,z=2.2,val=None,up=0.,**k):
    """square switch: the cap has an upper and a lower legend, each (text, colour, property, min, max) and dark while it is not lit; top alone fills the cap when low is False.  lid = red | black | clear: hinged cover that opens with the switch"""
    nm='Pb_'+name; tp=tip or (label or name).replace('\n',' '); s.rect(x-w/2-1.7,y-h/2-1.7,w+3.4,h+3.4,0x0B0C0E,1.4); s.bezel(x,y,w+.5,h+.5,1.0,1.3); s.key(x,y,w,h,z,node=nm,face=OFFCAP,well=.4)
    full=low is False
    for q,dy,hh in((top,0. if full else -h/4,h-1.4 if full else h/2-1.),(None if full else low,h/4,h/2-1.)):
        if not q: continue
        t,c,pr=q[:3]; mn=q[3] if len(q)>3 else .5; mx=q[4] if len(q)>4 else 99; s.text(x,y+dy,t,capfit(t,w-1.6,hh)/s.ts,UNLIT,glow=False); s.lamp(x,y+dy,w-1.6,hh,t,c,pr,mn,mx,name,z+.07,nm)
    if label: d=h/2+up+(4.6 if lid else 2.4)+ls*s.ts*(.5+.75*label.count('\n')); s.text(*{'t':(x,y-d),'b':(x,y+d),'l':(x-w/2-2.6-up,y),'r':(x+w/2+2.6+up,y)}[side],label,ls,al={'l':'r','r':'l'}.get(side,'c'))
    anim(nm,'translate',-s.n,None,'controls/press/'+nm,factor=.0015); kw=dict(value=val) if val is not None else dict(values=list(values),labels=list(labels)) if act in('toggle','set') else {}; ctl(nm,prop,act,tp,**kw,**k)
    if lid: s.lid(x,y,w+5.,h+6.,lid,name,prop,act,tp,kw,values)
    return nm
def lid(s,x,y,w,h,col,name,prop,act,tip,kw,values,z=9.):
    """hinged lid; closed at the first value"""
    gd='Gd_'+name; m={'red':'guard_red','black':'guard_black','clear':'guard_clear'}[col]; fr='guard_black' if col=='clear' else m
    p=[prism(rr(w,h,1.6),z-1.6 if col=='clear' else z-1.2,z,bev=.4,holes=[rr(w-5,h-5,1.)] if col=='clear' else ())]+[slab(1.2,h-1,.8,z-1.,.3,.2,cx=k*(w/2-.6)) for k in(-1,1)]+[slab(w-1,1.2,.8,z-1.,.3,.2,cy=-h/2+.6)]
    s.put(join(p),x,y,fr,gd)
    if col=='clear': s.put(slab(w-4.6,h-4.6,z-1.2,z-.7,1.,0.),x,y,m,gd)
    hy=y-h/2-.8; s.put(slab(w+2,3.,0,2.4,1.,.4),x,hy,'metal_dark'); s.put(cyl((-w/2-.6,0,2.6),(w/2+.6,0,2.6),1.1,n=10),x,hy,'metal'); v=list(values); anim(gd,'rotate',s.u,s.P(x,hy,2.6),prop,table=sorted([[float(q),0. if q==v[0] else -100.] for q in v])); ctl(gd,prop,act,tip+' (guard)',**kw)
def pk(s,x,y,w,h,cap,prop,name,tip,act='push',lit=None,ts=None,face=0x1C1E21,z=2.6,cc=WHT,**k):
    """small dark key with its word printed in white; lit = (colour, property, min, max): a green bar on the cap"""
    nm='Pb_'+name; L=cap.split('\n'); s.key(x,y,w,h,z,node=nm,face=face,well=.6); s.text(x,y+(.9 if lit else 0),cap,min(ts or 2.5,(w-1.8)/max(.1,CW(cap)),(h-(3. if lit else 1.6))/(1+1.5*(len(L)-1)))/s.ts,cc)
    if lit: s.rect(x-w*.30,y-h/2+.9,w*.60,1.4,0x0A0F0B,.3); s.lamp(x,y-h/2+1.6,w*.56,1.2,'|',lit[0],lit[1],lit[2] if len(lit)>2 else .5,lit[3] if len(lit)>3 else 99,name,z+.07,nm)
    anim(nm,'translate',-s.n,None,'controls/press/'+nm,factor=.0013); ctl(nm,prop,act,tip,**k); return nm
def stabscale(s,x,y,h,name,units,prop,rng,green,ts=1.6):
    """vertical stabiliser indicator with a green take-off band; units = printed scale, rng = property at both ends"""
    w=22.; s.rect(x-w/2-2,y-h/2-4,w+4,h+8,0x0A0B0D,1.5); s.put(prism(rr(w+5,h+9,2.),0,1.8,bev=.5,holes=[rr(w,h+4,.8)]),x,y,'black_plastic'); Y=lambda u: y-h/2+h*(u-units[0])/(units[1]-units[0])
    s.rect(x-9.4,Y(green[0]),2.6,Y(green[1])-Y(green[0]),0x2FC46A,0,0,True)
    for u in range(units[0],units[1]+1): s.line([(x-9.4,Y(u)),(x-(4.6 if u%5==0 else 6.8),Y(u))],WHT,.45)
    for u in range(units[0],units[1]+1,5): s.text(x-.6,Y(u),str(u),ts,WHT)
    nd='Needle_'+name; s.put(prism([(4.,0),(9.6,-2.4),(9.6,2.4)],.5,.9),x,y-h/2,'needle_white',nd); anim(nd,'translate',s.v,None,prop,table=[[float(rng[0]),0.],[float(rng[1]),h*.001]])
for _f in(sq,lid,pk,stabscale): setattr(BP,_f.__name__,_f)
