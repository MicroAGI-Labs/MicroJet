"""Flight controls, head-up displays and seats of the 787: control columns with yokes, adjustable pedals, pilots' seats, two observers' seats.  Yoke, folded seat and arm rests from furn737.py, seat and cushion shapes from the A350 kit."""
from lay787 import *
import furnish as fz,furn737 as U7
def yoke(sd,sx):
    """the wheel of furn737 (hub, grips, trim, disconnect and microphone switches) placed for this flight deck; the checklist switch is added"""
    a0,c0,n0=len(anims),len(controls),{(n,m):len(l) for n,d in sc.nodes.items() for m,l in d.items()}; hub7,piv7=np.array([2.085,sd*U7.SEAT_Y,.215]),np.array([1.905,sd*U7.SEAT_Y,U7.FLOOR+.03]); hub,piv=np.array([2.395,sd*SEAT_Y,.430]),np.array([2.245,sd*SEAT_Y,FLOOR+.03])
    U7.yoke(sd,sx); D_=hub-hub7; k=(hub[2]-piv[2])/(hub7[2]-piv7[2]); sh=(hub-piv)[0]-(hub7-piv7)[0]*k                # the column is sheared and stretched between its new ends, the wheel only shifted
    for n,d in sc.nodes.items():
        for m,l in d.items():
            for i in range(n0.get((n,m),0),len(l)):
                g,fx=l[i]; q=g.copy()
                if n in('Column_'+sx,'Cockpit') : t=np.clip((q.P[:,2]-piv7[2])/(hub7[2]-piv7[2]),0,1)[:,None]; q.P=q.P+(piv-piv7)*(1-t)+D_*t
                else: q.P=q.P+D_
                l[i]=(q,fx)
    for a in anims[a0:]:
        if 'pivot' in a: a['pivot']=[round(float(v),5) for v in (piv if a['node']=='Column_'+sx else np.array(a['pivot'])+D_)]
    for c in controls[c0:]: c['tooltip']=c['tooltip'].replace('Main electric stabiliser trim','Pitch trim switches')
    tilt=18.; f=np.array([C(tilt),0,S(tilt)]); u=np.array([0,1.,0]); v=np.array([-S(tilt),0,C(tilt)]); R=np.stack([u,v,f],1)*.001; o=-sd; nm='Pb_Ecl_'+sx; W=lambda m,mat,n: add(mat,m.xf(R,hub),n,'Yoke_'+sx); W(slab(18,24,8,16,5,2.,cx=o*164,cy=112),'lever_black','EclBase_'+sx); W(slab(10,10,16,19,3,1.,cx=o*164,cy=114),'knob_grey',nm); anim(nm,'translate',-f,None,'controls/press/'+nm,factor=.0014); ctl(nm,'b/ecl/yoke','push','Checklist switch: ticks the current line of the checklist')
def hud(sd,sx):
    """head-up display: ceiling projector and fold-down combiner glass; the image is conformal from the design eye point (35 deg wide, straight ahead at 42 % of the height, as furnish.hud of the A350 kit)"""
    e=EYE*[1,1 if sd<0 else -1,1]; w=np.tan(np.radians(17.5))*2; h=w*.75; by=.42; d0=.305; tilt=9.; f=np.array([-1.,0,0]); r=np.array([0,1.,0]); up_=np.array([0,0,1.]); n_=np.array([C(tilt),0,-S(tilt)]); nd='HudCombiner_'+sx; nm='HUD_'+sx.upper()
    def hit(u,v): dr=f+r*((u-.5)*w)+up_*((by-v)*h); c=e+f*d0+up_*(-.012); P=e+dr*(((c-e)@n_)/(dr@n_)); q=P-c; return P+f*(-.10*q[1]**2)
    us,vs=np.linspace(0,1,17),np.linspace(0,1,13); G=np.array([[hit(u,v) for v in vs] for u in us]); N=grid_normals(G); N=N if N[...,0].mean()>0 else -N; UV=np.stack(np.meshgrid(us,vs,indexing='ij'),-1); add('screen_'+nm,Mesh(G+N*.0004,N,grid_faces(17,13),UV).fix(),'DU_'+nm,nd); scr(nm,(1600,1200))
    ou=rounded_poly([(-.07,-.06),(1.07,-.06),(1.07,1.07),(-.07,1.07)],.10,n=8,ne=8); P=np.array([hit(u,v) for u,v in ou]); fn=lambda U,V: np.array([hit(a,b) for a,b in zip(np.ravel(U),np.ravel(V))]).reshape(np.shape(U)+(3,)); m=trim(fn,np.linspace(-.07,1.07,20),np.linspace(-.06,1.07,16),Polygon(ou),eps=1e-3); m=m if m.N[:,0].mean()>0 else m.flip(); bk=m.copy(); bk.P=bk.P-m.N*.006; ed=Mesh(np.stack([P,P-n_*.006],1),np.repeat(unit(P-P.mean(0))[:,None],2,1),grid_faces(len(P),2,cu=True)).fix(); add('hud_glass',join([m,bk.flip()]),nd,'Cockpit'); add('hud_edge',ed,nd)
    import shell787 as SH; top=P[np.argmax(P[:,2])]*[1,0,1]+[0,sd*SEAT_Y,0]; xm=2.735; zm=min(SH.lin_z(xm,sd*(SEAT_Y-.09)),SH.lin_z(xm,sd*(SEAT_Y+.09))); mt=np.array([xm,sd*SEAT_Y,zm-.030]); tl,tr=[top+[.004,s*.085,.010] for s in(-1,1)]; add('black_plastic',beam(tl+[0,-.005,0],tr+[0,.005,0],.0075,.0075,bev=.0022),nd); [add('metal_dark',bbox(top+[-.001,s*.07,.003],(.008,.010,.017),bev=.0018),nd) for s in(-1,1)]
    for s in(-1,1): add('black_plastic',hose([top+[.004,s*.086,.012],top+[.022,s*.091,.050],mt+[-.075,s*.092,-.075],mt+[-.025,s*.091,-.035],mt+[0,s*.088,-.012]],.0052,28,12),nd)
    hub=mt+[0,0,-.010]; add('black_plastic',cyl(hub+[0,-.105,0],hub+[0,.105,0],.015),nd); ctl(nd,f'controls/hud-stow-{sx}','toggle','HUD combiner: stow / deploy'); anim(nd,'rotate',(0,1,0),hub,f'controls/hud-stow-{sx}',table=[[0,0.],[1,-86.]])
    # projector housing under the ceiling, its lens looks at the combiner
    xa,xb=2.80,3.18; za,zb=(SH.lin_z(x,sd*SEAT_Y)-.045 for x in(xa,xb)); c=np.array([(xa+xb)/2,sd*SEAT_Y,(za+zb)/2]); an=np.degrees(np.arctan2(zb-za,xb-xa)); R=rot((0,1,0),-an); secs=[]; L=np.hypot(xb-xa,zb-za)
    for t in np.linspace(0,1,20): x=-L/2+L*t; hh=.044+.016*np.sin(t*np.pi*.9); ww=.104+.010*np.sin(t*np.pi); e1=np.sqrt(max(.05,1-max(0,(abs(t-.5)*2-.86)/.14)**2)); q=rrect(0,0,2*ww*e1,2*hh*e1,.024*e1,n=8,ne=2); secs.append(np.c_[np.full(len(q),x),q[:,0],q[:,1]]@R.T+c)
    loft(secs,'trim_grey',tile=11.); Lp=c+R@[-L/2+.003,0,-.010]; add('black_gloss',bbox(Lp,(.012,.15,.046),R,bev=.003)); add('lens_dark',ellipsoid(Lp+R@[-.004,0,0],(.006,.050,.017),24,12))
def build():
    X=2.885; Z=FLOOR-.025
    for sd,sx in SDS:
        yoke(sd,sx); hud(sd,sx); a0=len(anims)
        with moved(np.array([1.935-2.225,sd*(SEAT_Y-fz.SEAT_Y),FLOOR-fz.FLOOR])): n0=len(sc.nodes['Cockpit'].get('floor_metal',[])); fz.pedals(sd,sx); q=sc.nodes['Cockpit']['floor_metal']; sc.nodes['Cockpit'].setdefault('floor_studs',[]).extend(q[n0:]); del q[n0:]
        for a in anims[a0:]:
            if a['type']=='translate' and a['prop']=='controls/yaw': k=a.pop('factor'); a['prop']={'sum':[['controls/yaw',k],[f'b/x/pedal-adj-{sx}',.05]]}; a['factor']=1.
        fz.seat(sd,sx,x0=X,y0=sd*SEAT_Y,full=False,z0=Z); U7.turned_by(np.eye(3),(0,sd*(SEAT_Y-U7.SEAT_Y),0),lambda: U7.seat_arms(sd,X,Z))
        for s in(-1,1): tadd('seat_shell',bbox((X+.03,sd*SEAT_Y+s*.262,Z+.335),(.44,.030,.10),bev=.012),11.)                  # high side rails of these seats
    fz.seat(1,'obs',x0=3.50,y0=.12,full=False,z0=FLOOR-.045); U7.folded_seat(np.array([3.74,-1.00,FLOOR+.02]),180.)
