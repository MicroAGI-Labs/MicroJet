"""Flight controls and seats of the 737NG: control columns with yokes, pedals, pilots' seats, folded observer seat.  Seat and cushion shapes from the A350 kit."""
from lay737 import *
import furnish as fz
SDS=((-1,'l'),(1,'r'))
def yoke(sd,sx):
    """control column with its wheel; drawn around the hub, wheel plane tilted towards the pilot"""
    y=sd*SEAT_Y; hub=np.array([2.085,y,.215]); piv=np.array([1.905,y,FLOOR+.03]); t=unit(hub-piv); nd='Column_'+sx; wh='Yoke_'+sx; tilt=18.; f=np.array([C(tilt),0,S(tilt)]); u=np.array([0,1.,0]); v=np.array([-S(tilt),0,C(tilt)]); R=np.stack([u,v,f],1)*.001; W=lambda m,mat,n=wh,par=nd: add(mat,m.xf(R,hub),n,par); WL=lambda x,y_,z=0.: hub+R@np.array([x,y_,z])
    tadd('lever_black',loft_(piv-t*.04,hub-f*.045,[(0,.034,.040),(.10,.032,.038),(.45,.028,.033),(.85,.027,.032),(1.,.031,.036)],y),11.,nd); add('lever_black',ellipsoid(hub-f*.045,(.040,.038,.044),22,14),nd); add('metal_dark',cyl(hub-f*.060,hub+f*.004,.021),nd)
    tadd('soft_black',prism(rrect(0,0,.17,.13,.03),0,.012,o=(piv[0]+.004,y,FLOOR),bev=.004),9.)
    for i,(r,z) in enumerate(((.062,.012),(.054,.030),(.060,.040),(.050,.056),(.055,.066),(.044,.084))): pass
    b=[(.074,.010),(.062,.022),(.068,.032),(.055,.046),(.060,.056),(.047,.072),(.042,.080)]; add('rubber_black',(lambda m:m if ((m.P-(piv+[0,0,.05]))*[1,1,0]*m.N).sum()>0 else m.flip())(grid(np.array([[piv+[r*np.cos(a)+t[0]*z,r*np.sin(a),z-.03] for r,z in b] for a in np.linspace(0,2*np.pi,28,endpoint=False)]),cu=True)))
    # wheel: hub box, two arms that sweep up into the grips
    cl=[(0,-8,0),(48,-14,1),(96,-10,5),(134,10,10),(158,46,14),(168,92,14),(166,128,12)]; q=spline(np.array(cl,float),40); s=np.linspace(0,1,len(q))
    for k in(-1,1):
        secs=[]; T=unit(np.gradient(q,axis=0))
        for p,tt,a in zip(q,T,s): g=np.clip((a-.52)/.12,0,1); g=g*g*(3-2*g); hw,hd=(17-4*np.clip(a/.35,0,1))*(1-g)+16.5*g,(11-1.*np.clip(a/.35,0,1))*(1-g)+14.*g; e=1 if a<.97 else .72; n=np.array([0,0,1.]); w=unit(np.cross(n,tt)); th=np.linspace(0,2*np.pi,20,endpoint=False); secs.append(np.array([p+w*hw*e*np.sign(np.cos(h))*abs(np.cos(h))**.8+n*hd*e*np.sign(np.sin(h))*abs(np.sin(h))**.8 for h in th]))
        secs=np.array(secs)*[k,1,1]; m=sweep(secs,None,smooth=50.); m=m if m.volume()>0 else m.flip(); W(m,'lever_black'); W((lambda m:m if m.volume()>0 else m.flip())(sweep(secs[24:35]*[1,1,1]+(secs[24:35]-secs[24:35].mean(1,keepdims=True))*.045,None,smooth=50.)),'grip_black')
    W(slab(104,62,-13,15,9,3.5),'lever_black'); W(slab(84,42,15,17,5,.8),'black_plastic')
    # checklist clip above the hub, map light
    W(slab(118,86,3,6,5,1.2,cy=72),'lever_black'); W(slab(106,74,6.,6.7,2,.1,cy=71),'paper'); W(join([slab(46,14,5.5,12,3,1.6,cy=112),cyl((-26,113,10),(26,113,10),3.,n=12)]),'metal_dark'); L_=[('NORMAL CHECKLIST',4.2),('BEFORE START',3.),('BEFORE TAXI',3.),('BEFORE TAKEOFF',3.),('AFTER TAKEOFF',3.),('DESCENT',3.),('APPROACH',3.),('LANDING',3.)]; yy=100.
    for t,h in L_: w=len(t)*h*.62+2; m=flat_rect(w,h*1.6,6.76); m.P[:,1]+=yy; m.UV=LIT.cell(t,'PRINTP',w,h*1.6); W(m,'legend_print'); yy-=h*1.6+2.2
    # switches on the outboard grip: electric trim (two halves), autopilot disconnect, microphone
    o=sd; gx,gy=o*166.,118.; Q=np.array([[1.,0,0],[0,1,0],[0,0,1]])
    W(slab(26,30,8,17,6,2.5,cx=gx-o*2,cy=gy-6),'lever_black')
    for i in(-1,1):
        n_=f'Sw_Trim_{sx}{"a" if i<0 else "b"}'; W(join([slab(7.2,17,17.,20.5,2.4,1.2,cx=gx-o*2+i*4.4,cy=gy-4),slab(6.4,5,20.,23.,1.8,1.,cx=gx-o*2+i*4.4,cy=gy-4)]),'switch_white' if i<0 else 'knob_grey',n_,wh); anim(n_,'rotate',-u,WL(gx-o*2,gy-4,16),'controls/pitch-trim',factor=11.); ctl(n_,'controls/pitch-trim','momentary','Main electric stabiliser trim: left button = nose down, right button = nose up',values=[-1,1])
    dn=f'Pb_ApDisc_{sx}'; W(turned([(0,0),(5.4,0),(5.4,4),(4.6,5.2),(0,5.4)],22).xf(rot((0,1,0),90*o),(gx+o*14.,gy-22,2)),'red_plastic',dn,wh); anim(dn,'translate',-o*u,None,'controls/press/'+dn,factor=.0016); ctl(dn,'ap/cmd/b-ap-disc','set','Autopilot disengage button',value=1)
    mn_=f'Sw_Mic_{sx}'; W(slab(9,15,-24,-14,3,1.5,cx=gx,cy=gy-26),'knob_dark',mn_,wh); anim(mn_,'rotate',u,WL(gx,gy-26,-12),'controls/press/'+mn_,factor=8.); ctl(mn_,'com/ptt','momentary','MIC switch: push to talk',values=[1,1])
    # chronometer button on the other grip is not fitted on this type; plate with the trim arrow
    anim(wh,'rotate',-f,hub,'controls/roll',factor=88.); anim(nd,'rotate',(0,1,0),piv,'controls/pitch',table=[[-1,7.],[0,0.],[1,-9.5]]); ctl(wh,'controls/roll','drag','Control wheel and column: move the mouse sideways for roll, up and down for pitch',range=[-1,1],axes=['controls/roll','controls/pitch']); ctl(nd,'controls/pitch','drag','Control column',range=[-1,1],axes=['controls/roll','controls/pitch'])
def loft_(a,b,prof,y):
    ax=unit(b-a); u=np.array([0,1.,0]); w=np.cross(ax,u); L=np.linalg.norm(b-a); th=np.linspace(0,2*np.pi,24,endpoint=False); m=sweep(np.array([[a+ax*L*t+u*rx*np.cos(h)+w*ry*np.sin(h) for h in th] for t,rx,ry in prof]),None,smooth=60.); return m if m.volume()>0 else m.flip()
def turned_by(R,o,fn):
    """runs fn and turns everything it adds: x -> R x + o"""
    n0={(n,m):len(l) for n,d in sc.nodes.items() for m,l in d.items()}; fn()
    for n,d in sc.nodes.items():
        for m,l in d.items():
            for i in range(n0.get((n,m),0),len(l)): g,fx=l[i]; l[i]=(g.xf(R,np.asarray(o,float)),fx)
def folded_seat(o,yaw):
    """observer's seat folded against the breaker cabinet: back, raised pan, harness"""
    R=rot((0,0,1),yaw); T=lambda m: m.xf(R,o); A=lambda mat,m,t=None: tadd(mat,T(m),t) if t else add(mat,T(m))
    A('seat_shell',bbox((.050,0,.60),(.040,.38,.90),bev=.015),11.); [A('metal_dark',cyl((.03,s*.200,.20),(.03,s*.200,1.0),.011)) for s in(-1,1)]
    turned_by(R,o,lambda: (fz.cushion(np.array([.014,0,.78]),.065,.36,.48,mat='fabric',tile=16.7,ex=(3.,4.6,5.),n=30,m=18),fz.cushion(np.array([-.030,0,.38]),.065,.36,.36,mat='fabric',tile=16.7,ex=(3.,4.6,5.),n=30,m=18)))
    A('seat_shell',bbox((-.068,0,.38),(.012,.34,.34),bev=.006),11.); A('black_plastic',bbox((-.076,0,.50),(.006,.09,.03),bev=.002)); A('metal_dark',cyl((.0,-.19,.19),(.0,.19,.19),.012))
    for s in(-1,1): A('belt',sweep([np.array([(x,s*.07+w,z) for x,w in((a,-.022),(a,.022),(a-.0025,.022),(a-.0025,-.022))]) for z,a in((1.02,-.018),(.92,-.024),(.78,-.024),(.62,-.024),(.585,-.028))],None),16.7); A('metal',bbox((-.030,s*.07,.572),(.006,.050,.034),bev=.002))
def seat_arms(sd,x0,z0):
    """fold-up arm rests on both sides of the back"""
    o=np.array([x0,sd*SEAT_Y,z0])
    for s in(-1,1): c=o+[.045,s*.255,.60]; fz.cushion(c,.28,.050,.045,mat='leather_dark',tile=5.5,ex=(5.,4.,3.),n=36,m=16); add('metal_dark',cyl(o+[.21,s*.225,.595],o+[.21,s*.282,.595],.019)); add('metal_dark',bbox(c+[.10,0,-.026],(.10,.022,.016),bev=.004))
def build():
    X=2.60; Z=FLOOR-.055
    for sd,sx in SDS:
        yoke(sd,sx)
        with moved(np.array([1.535-2.225,sd*(SEAT_Y-fz.SEAT_Y),FLOOR-fz.FLOOR])): n0=len(sc.nodes['Cockpit'].get('floor_metal',[])); fz.pedals(sd,sx); q=sc.nodes['Cockpit']['floor_metal']; sc.nodes['Cockpit'].setdefault('floor_studs',[]).extend(q[n0:]); del q[n0:]          # heel plate with a studded cover
        fz.seat(sd,sx,x0=X,y0=sd*SEAT_Y,full=False,z0=Z); seat_arms(sd,X,Z)
    folded_seat(np.array([3.345,.268,FLOOR]),90.)
