"""727-200 main instrument panel with mechanical instruments, side and lower panels, forward bay (weather radar, two CDUs), glareshield with fire handles and flight director panels."""
from lay727 import *
import main737 as M; use(M)
import gauges as G
from gauges import case,disc,hand,drum,slot,hole,counter,chole,place,sheet
SIDES=((-1,'l',1),(1,'r',2)); GS=M.GS
class Packed(G.Sheet):
    """sheet of the dials that fills the gaps beside the tall strips (lowest free place first)"""
    def __init__(s,*a,**k): super().__init__(*a,**k); s.top=np.full(int(s.p.w)-2,2.)
    def room(s,w,h):
        n=int(np.ceil(w+2.)); q=np.array([s.top[i:i+n].max() for i in range(len(s.top)-n+1)]); i=int(np.argmin(q)); y=float(q[i]); assert y+h<s.p.h,'sheet of the dials is full: %.0f'%(y+h); s.top[i:i+n]=y+h+2.; s.y=float(s.top.max()); return (i+2.,y)
G.SHEET=Packed(330,226)
def black(p,x,y,R): p.c.drawCircle(x,y,R+.5,p.paint(FACE)); p.e.drawCircle(x,y,R+.5,p.paint(0))
def dots(k,r,z,horizontal=True): return [turned([(0,z),(r,z),(r,z+.05),(0,z+.05)],12).xf(np.eye(3),(j*k,0,0) if horizontal else (0,j*k,0)) for j in(-2,-1,1,2)]
# ------------------------------------------------------------------------------------------------ the two large instruments
PWR=dict(l='b/elec/ess-ok',r='sys/elec/dc')                                   # power of the instruments: the captain's hang on the essential bus, the first officer's on the main bus
def flag(p,x,y,t,nd,pr,z=1.95,w=9.,h=4.4,plate=True):
    """small red flag with a word, in sight while pr is 0"""
    if plate: p.put(slab(w,h,z-.3,z,.4,0),x,y,'red_plastic',nd); anim(nd,'visible',prop=pr,min=-.5,max=.5)
    m=flat_rect(w-.8,h-.8,z+.05); m.UV=LIT.cell(t,'PRINTR',w-.8,h-.8); p.put(m,x,y,'legend_print',nd)
def adi(p,x,y,R,s,n):
    """attitude director indicator: ball, command bars of the flight director, glide slope at the left, localiser below, slip ball"""
    nm='Adi_'+s; G.horizon(p,x,y,R,nm,valid=PWR[s],wings=False,bez=3.,Rb=R*1.10,key='adi'); flag(p,x+R*.62,y+R*.60,'GYRO','Flag_'+nm,PWR[s],plate=False); k=np.radians(1)*R*1.10*.001; fd=f'b/ins/{s}/fd-on'
    p.put(join([slab(R*.34,2.2,3.0,3.8,.3,.2,cx=e*R*.53) for e in(-1,1)]+[slab(2.2,R*.12,3.0,3.8,.3,.2,cx=e*R*.37,cy=-R*.05) for e in(-1,1)]+[slab(2.8,2.8,3.0,3.8,.3,.2)]),x,y,'needle_amber')
    for t,pr,ax,w,h,r,q,z in(('Roll',f'b/ins/{s}/fd-roll',p.u,1.5,R*1.02,30.,R*.00042/30,2.1),('Pitch',f'b/ins/{s}/fd-pitch',-p.v,R*1.02,1.5,16.,k,2.5)): nd=f'Fd{t}_{s}'; p.put(slab(w,h,z,z+.3,.3,0),x,y,'needle_amber',nd); anim(nd,'translate',ax,None,pr,table=[[-r,-r*q],[r,r*q]]); anim(nd,'visible',prop=fd,min=.5,max=2)
    # deviation scales in front of the ball
    gx,gy=x-R*.86,y; p.put(slab(6.4,R*.92,3.9,4.3,1.2,.2),gx,gy,'black_plastic'); p.put(join([q.xf(np.eye(3),(1.2,0,0)) for q in dots(R*.19,.95,4.31,False)]+[slab(4.6,.7,4.31,4.36,.1,0)]),gx,gy,'needle_white')
    nd='AdiGs_'+s; p.put(prism([(-2.8,-2.2),(1.8,0),(-2.8,2.2)],4.5,4.9),gx,gy,'needle_amber',nd); anim(nd,'translate',-p.v,None,f'b/cdi/{s}/gs',table=[[-2.2,-2.2*R*.00019],[2.2,2.2*R*.00019]]); anim(nd,'visible',prop=f'b/cdi/{s}/gs-ok',min=.5,max=2)
    lx,ly=x,y+R*.80; p.put(slab(R*.86,6.,3.9,4.3,1.2,.2),lx,ly,'black_plastic'); p.put(join([q.xf(np.eye(3),(0,1.,0)) for q in dots(R*.18,.95,4.31)]+[slab(.7,4.4,4.31,4.36,.1,0)]),lx,ly,'needle_white')
    nd='AdiLoc_'+s; p.put(prism([(-2.2,-2.7),(2.2,-2.7),(0,1.8)],4.5,4.9),lx,ly,'needle_amber',nd); anim(nd,'translate',p.u,None,f'b/cdi/{s}/dev',table=[[-2.2,-2.2*R*.00018],[2.2,2.2*R*.00018]]); anim(nd,'visible',prop=f'b/cdi/{s}/ok',min=.5,max=2)
    sy=y+R*.935; p.put(slab(R*.42,4.2,3.6,4.0,2.,.2),x,sy,'black_plastic'); p.put(join([slab(.5,3.8,4.01,4.06,.1,0,cx=e*2.7) for e in(-1,1)]),x,sy,'needle_white'); nd='Slip_'+s; p.put(ellipsoid((0,0,4.4),(1.75,1.75,.8),14,8),x,sy,'needle_white',nd); anim(nd,'translate',p.u,None,'acc/ny',table=[[-.12,-R*.00017],[.12,R*.00017]])
def hsi(p,x,y,R,s,n):
    """horizontal situation indicator: turning card with heading bug, course arrow and deviation bar, TO / FROM, glide slope at the left"""
    black(p,x,y,R); Rc=R*.84
    def draw(q,cx,cy):
        q.c.drawCircle(cx,cy,Rc,q.paint(FACE)); q.e.drawCircle(cx,cy,Rc,q.paint(0)); q.ticks(cx,cy,Rc*.87,Rc*.99,range(0,360,10),float,.6); q.ticks(cx,cy,Rc*.93,Rc*.99,range(5,360,10),float,.4)
        for v in range(0,360,30): a=np.radians(v); q.text(cx+Rc*.76*np.sin(a),cy-Rc*.76*np.cos(a),{0:'N',90:'E',180:'S',270:'W'}.get(v,str(v//10)),4.6*R/55,WHT,rot=v)
    p.ticks(x,y,R*.87,R*.97,[45,90,135,180,225,315],float,.7); c='HsiCard_'+s; disc(p,x,y,Rc,.35,draw,c,key=('hsi',R)); anim(c,'rotate',p.n,p.P(x,y),f'b/ins/{s}/hdg',factor=1.)
    b='HsiBug_'+s; p.put(prism([(-3.4,Rc*1.10),(-3.4,Rc*.955),(-1.6,Rc*.955),(0,Rc*1.02),(1.6,Rc*.955),(3.4,Rc*.955),(3.4,Rc*1.10)],.9,1.5),x,y,'needle_amber',b,parent=c); anim(b,'rotate',-p.n,p.P(x,y),'ap/target-hdg-deg',factor=1.)
    a='HsiCourse_'+s; r=Rc*.66; w=.9; ds=r*.29
    p.put(join([prism([(-w,r*.50),(w,r*.50),(w,r*.80),(3.,r*.80),(0,r),(-3.,r*.80),(-w,r*.80)],1.,1.4),slab(1.8,r*.48,1.,1.4,.2,0,cy=-r*.76)]+dots(ds,1.05,.9)),x,y,'needle_white',a,parent=c); anim(a,'rotate',-p.n,p.P(x,y),f'b/cdi/{s}/crs-deg',factor=1.)
    d='HsiBar_'+s; p.put(slab(1.8,r*.94,1.5,1.9,.3,0),x,y,'needle_white',d,parent=a); anim(d,'translate',p.u,None,f'b/cdi/{s}/dev',table=[[-2.4,-2.4*ds*.001],[2.4,2.4*ds*.001]]); anim(d,'visible',prop=f'b/cdi/{s}/ok',min=.5,max=2)
    for t,e in(('To',1),('From',-1)): f=f'Hsi{t}_{s}'; p.put(prism([(-2.6,0),(2.6,0),(0,4.4)],1.,1.3).xf(np.eye(3) if e>0 else rot((0,0,1),180),(r*.42,e*r*.16,0)),x,y,'needle_white',f,parent=a); anim(f,'visible',prop=f'b/cdi/{s}/to',min=.5 if e>0 else -1.5,max=1.5 if e>0 else -.5)
    p.put(join([slab(1.5,13.,2.3,3.,.4,.1,cy=-1.),slab(13.,1.5,2.3,3.,.4,.1),slab(6.,1.4,2.3,3.,.4,.1,cy=-6.)]),x,y,'needle_amber'); p.put(prism([(-1.9,R*.985),(1.9,R*.985),(0,R*.86)],2.,2.3),x,y,'needle_amber')
    gx=x-R*.895; p.put(slab(5.6,R*.80,2.2,2.5,1.,.1),gx,y,'black_plastic'); p.put(join([q.xf(np.eye(3),(1.,0,0)) for q in dots(R*.16,.8,2.5,False)]+[slab(3.6,.6,2.5,2.55,.1,0)]),gx,y,'needle_white')
    g='HsiGs_'+s; p.put(prism([(-2.4,-2.),(1.6,0),(-2.4,2.)],2.6,3.),gx,y,'needle_amber',g); anim(g,'translate',-p.v,None,f'b/cdi/{s}/gs',table=[[-2.3,-2.3*R*.00016],[2.3,2.3*R*.00016]]); anim(g,'visible',prop=f'b/cdi/{s}/gs-ok',min=.5,max=2)
    for t,pr,q in(('NAV',f'b/cdi/{s}/ok',(R*.40,R*.40)),('GS',f'b/cdi/{s}/gs-ok',(-R*.52,-R*.52)),('HDG',PWR[s],(R*.40,-R*.46))): f=f'HsiFlag{t}_{s}'; p.put(slab(9.,4.6,3.1,3.4,.4,0),x+q[0],y+q[1],'red_plastic',f); m=flat_rect(8.2,3.8,3.45); m.UV=LIT.cell(t,'PRINTR',8.2,3.8); p.put(m,x+q[0],y+q[1],'legend_print',f); anim(f,'visible',prop=pr,min=-.5,max=.5)
    case(p,x,y,R,3.,z=4.4,square=True)
    p.turn(x-R-.5,y+R+.5,f'nav/crs-{n}',f'Course{n}',f'COURSE {n}: scroll to set',1,[1,360],d=11,h=14,fac=10.); p.turn(x+R+.5,y+R+.5,'ap/target-hdg-deg','HdgBug_'+s,'HEADING: scroll to set the heading bug (both pilots together)',1,[0,359],d=11,h=14,fac=10.)
    p.text(x-R+9.5,y+R+6.4,'CRS',1.5); p.text(x+R-9.5,y+R+6.4,'HDG',1.5)
def courserow(p,x,y,s):
    """strip between the two instruments: distance window, course counter"""
    p.win(x-30,y,27,9.,'DME_'+s.upper(),(384,128)); p.text(x-46.5,y,'DME',1.5,al='r'); counter(p,x+40,y,5.4,8.,'HsiCrs_'+s,f'b/cdi/{s}/crs-deg',(100,10,1),370.,cont=False); p.text(x+29.5,y,'CRS',1.5,al='r')
def rowholes(x,y): return [(x-30,y,27.,9.),chole(x+40,y,5.4,8.,3)]
RA=(0,100,200,300,400,500,1000,1500,2000,2500)
def radalt(p,x,y,R,s):
    """radio altimeter: 0 to 2500 ft, spread below 500 ft, decision height bug with its knob"""
    kt=p.ts; k=R/31; an=lambda v: float(np.interp(v,RA,(0,36,72,108,144,180,220,252,282,312))); black(p,x,y,R); p.ticks(x,y,R*.82,R*.97,RA,an,.8); p.ticks(x,y,R*.90,R*.97,[v for v in range(0,500,20) if v%100],an,.4); p.nums(x,y,R*.64,RA[:-1],an,2.7*k/kt,fmt=lambda v: str(v//100)); p.text(x,y-R*.32,'RADIO ALT',1.6*k/kt,WHT); p.text(x,y+R*.32,'X 100 FT',1.6*k/kt,WHT)
    tb=[[-20.,-7.]]+[[float(v),an(v)] for v in RA]+[[2700.,330.]]; hand(p,x,y,R*.90,'RadAlt_'+s,f'b/ins/{s}/ra',z=1.3,w=2.2,table=tb); hand(p,x,y,R,'RadAlt_'+s+'_Dh',f'b/efis/{s}/mins',z=1.9,w=2.4,mat='needle_amber',hub=0,shape='bug',table=[[0.,0.]]+tb[2:]); case(p,x,y,R,3.,square=True)
    p.turn(x-R,y+R,f'b/efis/{s}/mins','Mins_'+s,'Decision height: scroll to set the bug, press = reset',10,[0,2500],d=9.5,h=13,fac=1.8,push=f'b/efis/{s}/mins-rst'); p.push(x+R,y+R,8.,8.,None,f'b/x/ra-test-{s}','RaTest_'+s,'Radio altimeter: press to test',z=6.)
def turnbank(p,x,y,R,s):
    """turn and slip indicator"""
    k=R/31.; kt=p.ts; black(p,x,y,R); [p.poly([(x+a*R*.42-3*k,y-R*.80),(x+a*R*.42+3*k,y-R*.80),(x+a*R*.42+3*k,y-R*.66),(x+a*R*.42-3*k,y-R*.66)],WHT) for a in(-1,1)]; p.poly([(x-2.6*k,y-R*.90),(x+2.6*k,y-R*.90),(x+2.6*k,y-R*.66),(x-2.6*k,y-R*.66)],WHT); p.text(x-R*.62,y-R*.30,'L',3.4*k/kt,WHT); p.text(x+R*.62,y-R*.30,'R',3.4*k/kt,WHT); p.text(x,y+R*.76,'2 MIN TURN',1.8*k/kt,WHT)
    hand(p,x,y,R*.62,'Turn_'+s,'att/r-dps',z=1.2,w=3.,hub=3.4,table=[[-7.5,-66.],[-3.,-34.],[0,0.],[3.,34.],[7.5,66.]]); sy=y+R*.40; q=[(R*1.2*np.sin(a),R*1.2*(1-np.cos(a))) for a in np.radians(np.linspace(-26,26,15))]; p.put(tube(np.array([[u,v,1.6] for u,v in q]),2.7*k,12),x,sy,'black_gloss'); [p.put(slab(.6,5.6*k,4.2,4.4,.1,0,cx=e*3.4*k),x,sy,'needle_white') for e in(-1,1)]; nd='SlipBall_'+s; p.put(ellipsoid((0,0,3.4),(2.4*k,2.4*k,1.2),14,8),x,sy,'needle_white',nd); anim(nd,'rotate',p.n,p.P(x,sy-R*1.2),'acc/ny',table=[[-.14,-22.],[.14,22.]]); case(p,x,y,R,3.,square=True)
def progress(p,x,y,s):
    """approach progress display: modes of the flight director (left) and of the autopilot (right)"""
    W,H=60.,72.; p.rect(x-W/2,y-H/2,W,H,0x0D0F11,1.5); p.put(prism(rr(W+3,H+3,2.),0,1.8,bev=.5,holes=[rr(W-1,H-1,1.)]),x,y,'black_plastic'); p.text(x-14.5,y-H/2+4.6,'F/D',1.7); p.text(x+14.5,y-H/2+4.6,'A/P',1.7)
    for i,(t,k) in enumerate((('GO AROUND',None),('ALT SEL','lvlchg'),('ALT HOLD','althold'),('HDG','hdgsel'),('VOR LOC','vorloc'),('GLIDE SLOPE','app'),('NAV','lnav'))):
        for j,(q,e) in enumerate(((f'ap/fd{1 if s=="l" else 2}',-14.5),('ap/ap1',14.5))): p.ann(x+e,y-H/2+12.+i*8.6,27,7.4,t,'GREEN',{'sum':([[f'ap/b/{k}',1.],[q,1.]] if k else [])+[['b/lights-test',9.]]},f'Progress{i}{j}_{s}',mn=1.5)
def comparator(p,x,y,s):
    """row of the instrument comparator (the simulation has no differences between the two sides: lamp test and loss of power only)"""
    for i,t in enumerate(('MON\nPWR','HDG','PITCH','ROLL','GS','LOC','ALT')): p.ann(x+(i-3)*15.6,y,14.4,9.,t,'AMBER',{'sum':[['b/lights-test',9.]]},f'Compare{i}_{s}')
# ------------------------------------------------------------------------------------------------ engine instruments
def eng(p,x,y,R,name,prop,vals,ang,text,labels,green=None,red=None,amber=None,win=None,bug=None,sub=None):
    """2 inch engine instrument: pointer, coloured arcs, red line, digits in a window; win = (values of the drums, top, place of the decimal point)"""
    kt=p.ts; k=R/23.; an=lambda v: float(np.interp(v,vals,ang)); black(p,x,y,R); p.ticks(x,y,R*.80,R*.95,vals,an,.75); tb=[[float(v),float(a)] for v,a in zip(vals,ang)]
    if sub: p.ticks(x,y,R*.87,R*.95,[v for v in np.arange(vals[0],vals[-1]+1e-6,sub) if min(abs(v-q) for q in vals)>1e-6],an,.38)
    for q,c in((green,GRN),(amber,0xF0A818)):
        if q: p.arc(x,y,R*.90,an(q[0]),an(q[1]),c,1.2)
    if red is not None: a=np.radians(an(red)); p.line([(x+R*.76*np.sin(a),y-R*.76*np.cos(a)),(x+R*.97*np.sin(a),y-R*.97*np.cos(a))],0xE82A1C,1.2)
    for v,t in zip(vals,labels):
        if t: p.nums(x,y,R*.60,[v],an,2.75*k/kt,fmt=lambda q,t=t: t)
    p.text(x,y+R*.80,text,1.75*k/kt,WHT)
    if bug: hand(p,x,y,R*.99,name+'_Bug',bug,z=1.8,w=1.7,mat='needle_amber',hub=0,shape='bug',table=tb)
    if win: pl,top,dot=win; n=len(pl); w,h=3.9*k,6.*k; counter(p,x,y+R*.40,w,h,name,prop,pl,top,cont=False); dot is not None and p.text(x+(dot-n/2)*w*1.04,y+R*.40+h*.28,'.',3.6*k/kt,WHT)
    hand(p,x,y,R*.90,name,prop,z=1.1,w=1.9,hub=3.,table=tb); case(p,x,y,R,2.4)
def ewin(x,y,R,n): k=R/23.; return chole(x,y+R*.40,3.9*k,6.*k,n)
def even(vals,a0=-140.,a1=140.): return [a0+(v-vals[0])/(vals[-1]-vals[0])*(a1-a0) for v in vals]
XE=(-81.,-25.,31.); YE=(67.,116.,165.,214.,263.); RE=22.
def engines(p,X):
    hs=[ewin(X(x),y,RE,n) for y,n in zip(YE,(3,3,3,3,4)) for x in XE]+[chole(X(-81),323,5.,8.,3)]; p.mod(X(-110),2,170,341,holes=hs,screws=3)
    ev=[1.+.2*i for i in range(9)]; nv=[0,20,40,60,80,90,100,110]; na=(-140,-104,-68,-32,28,62,96,130); nl=['0','2','4','6','8','9','10','11']; tv=[0,100,200,300,400,500,600,700]; fv=[0,1000,2000,3000,4000,5000,6000]
    for i,x in enumerate(XE):
        n=i+1; e=f'eng/{n}/'; x=X(x); p.ann(x,36.5,44,8.6,'REVERSER\nOPERATING','AMBER',lt(LT(f'reverser-{n}')),f'Reverser{n}')
        eng(p,x,YE[0],RE,f'Epr{n}',f'b/epr/{n}',ev,even(ev),'EPR',[f'{v:.1f}' for v in ev],win=((1.,.1,.01),3.,1),bug='b/epr/lim',sub=.1)
        eng(p,x,YE[1],RE,f'N1_{n}',e+'n1',nv,na,'N1 %',nl,green=(45,100),red=101.5,win=((100,10,1),130.,None))
        eng(p,x,YE[2],RE,f'Egt{n}',e+'egt-c',tv,even(tv),'EGT °C',list('01234567'),green=(200,535),amber=(535,600),red=620,win=((100,10,1),900.,None),sub=50)
        eng(p,x,YE[3],RE,f'N2_{n}',e+'n2',nv,na,'N2 %',nl,green=(50,100),red=100.5,win=((100,10,1),130.,None))
        eng(p,x,YE[4],RE,f'Ff{n}',e+'ff-kgph',fv,even(fv),'FUEL KG/H',list('0123456'),win=((1000,100,10,1),8000.,None),sub=500)
        p.text(x,294,str(n),2.6)
    counter(p,X(-81),323,5.,8.,'EprLim','b/epr/lim',(1.,.1,.01),3.,cont=False); p.text(X(-83.6),325.6,'.',2.6,WHT); p.text(X(-81),312,'EPR LIMIT',1.8); p.rect(X(-46),312,42,22,0x14171A,1); p.text(X(-25),323,'ENGINE\nMODEL -15',1.9,0xE6E4DA,glow=False); p.push(X(31),325,20,11,'RESET','b/x/fuel-used-reset','FuelUsedReset','Fuel used counters: reset',label='FUEL USED',side='t',ls=1.6)
# ------------------------------------------------------------------------------------------------ main panel
YA,YH=110.,244.; YS=(110.,200.,288.); Y5=(140.,212.,284.)                # (the glareshield hides the uppermost 35 mm of the panel from the pilots' eyes)
def main_panel():
    p=deck('main',MIP_TOP,TILT,MIP_W,MIP_H,5.6,ts=1.85); X=lambda x: x+MIP_W/2
    for sd,sx,n in SIDES:
        i0=219. if sd>0 else 217.; a=[(i0,2),(545,2),(640,92),(671,150),(671,343),(i0,343)]; xa,xl,xo,x5=X(sd*450),X(sd*345),X(sd*555),X(sd*262); xs,xt=(xo,xl) if sd<0 else (xl,xo)          # airspeed and compass indicator at the left, altimeter and vertical speed at the right of both pilots
        hs=[hole(xa,YA,55.)]+rowholes(xa,177.)+G.masiholes(xs,YS[0],37.)+G.althole(xt,YS[0],37.)+([hole(x5,Y5[1],31.)]+G.althole(x5,Y5[2],31.) if sd<0 else [chole(x5,Y5[0]+12.4,4.4,6.6,3)])
        p.poly_mod([(X(sd*x),y) for x,y in a],[(X(sd*x),y) for x,y in((i0+5,6),(i0+5,337),(664,166),(664,336),(436,338),(504,8))],holes=hs)
        adi(p,xa,YA,55.,sx,n); hsi(p,xa,YH,55.,sx,n); courserow(p,xa,177.,sx); comparator(p,xa,47.,sx)
        G.masi(p,xs,YS[0],37.,'Ias_'+sx,390.,.90,marks=('b/spd/v1','b/spd/vr','b/spd/v2','b/spd/vref'),src=[f'b/ins/{sx}/'+q for q in('ias','mach','alt-press')],modeb=('b/x/airspeed-warning-mode',350.)); p.turn(xs-37,YS[0]+37,'ap/target-spd-kt','SpdBug_'+sx,'Airspeed command bug: scroll to set',1,[100,390],d=9.5,h=13,fac=4.)
        G.rmi(p,xs,YS[1],37.,'Rmi_'+sx,sx,hdg=f'b/ins/{"r" if sx=="l" else "l"}/hdg'); flag(p,xs,YS[1]-37*.40,'OFF',f'RmiFlagHdg_{sx}',PWR[sx],z=2.25); [p.sel(xs+(-29 if i==1 else 29),YS[1]+50.,[(-42,'VOR',0),(42,'ADF',1)],f'b/rmi/n{i}-adf',f'RmiSw{i}_{sx}',f'Radio magnetic indicator: {"thin" if i==1 else "hollow"} pointer shows VOR {i} / ADF {i}',d=8.,ts=1.3,lr=9.2,h=9.) for i in(1,2)]
        G.altimeter(p,xt,YS[0],37.,'Alt_'+sx,f'b/ins/{sx}/alt','controls/baro-hpa','controls/baro-hpa','Altimeter setting: scroll to set, press = 1013',push=f'controls/efis-{sx}-std',bug='ap/target-alt-ft'); G.vsi(p,xt,YS[1],37.,'Vsi_'+sx)
        for j,(t,pr) in enumerate((('MDA',f'b/efis/{sx}/mins-seen'),('ALT',LT('alt-alert')))): u,v=(xt-12+j*24,58) if sd<0 else (xt-22,47+j*11); p.ann(u,v,22,9.,t,'AMBER',lt(pr),t.title()+'Light_'+sx)
        progress(p,x5,68.,sx); radalt(p,*((x5,Y5[0],29.) if sd<0 else (xo,YS[2],31.)),sx)
        x=X(sd*637); p.sel(x,188,[(-40,'NORM',0),(40,'ALT',1)],f'b/x/static-{sx}','Static_'+sx,'STATIC SOURCE: NORMAL / ALTERNATE',d=12,ts=1.5,lr=11.6); p.text(x,166,'STATIC\nSOURCE',1.6); p.sel(x,238,[(-40,'SLAVED',0),(40,'FREE',1)],f'b/x/compass-free-{n}',f'CompassFree{n}',f'COMPASS {n}: SLAVED / FREE',d=12,ts=1.4,lr=11.6); p.text(x,217,f'COMPASS {n}',1.6); p.dim(x,288,f'controls/loudspeaker-{sx}','Speaker_'+sx,'SPEAKER',tip='Loudspeaker volume',d=13); p.push(x,324,17,11,'TEST',f'b/x/fd-test-{n}',f'FdTest{n}',f'Flight director {n}: test',label='F/D',side='t',ls=1.6)
    [turnbank(p,X(q),YS[2],31.,s) for q,s in((-555,'l'),(345,'r'))]                                             # third row at the airspeed side
    xl=X(-345); p.box(xl-36,250,72,40,lw=.4); p.text(xl,256.5,'MARKER BEACON',1.6); [p.ann(xl-23+i*23,270,21,11,t,c,lt('nav/marker/'+q),f'Marker{i}') for i,(t,c,q) in enumerate((('OUTER','BLUE','outer'),('MIDDLE','AMBER','middle'),('AIRWAYS','WHITE','inner')))]; p.sel(xl,318,[(-40,'LOW',0),(40,'HIGH',1)],'b/x/marker-high','MarkerSens','MARKER BEACON sensitivity LOW / HIGH',d=12,ts=1.6,lr=11.6); p.text(xl,302,'SENSITIVITY',1.6)
    # captain: standby horizon and altimeter; first officer: air temperature with true airspeed, brake pressures
    xc=X(-262); G.horizon(p,xc,Y5[1],31.,'Stby','b/ins/stby/pitch','b/ins/stby/roll'); p.put(turned([(0,0),(5.,0),(5.,3.),(4.,3.6),(4.,8.),(0,8.4)],18),xc+31,Y5[1]+31,'knob_grey','Pb_StbyCage'); anim('Pb_StbyCage','translate',p.n,None,'controls/press/Pb_StbyCage',factor=.004); ctl('Pb_StbyCage','b/x/stby-cage','momentary','Standby horizon: pull to cage')
    G.altimeter(p,xc,Y5[2],31.,'StbyAlt','pos/alt-ind-ft','controls/baro-hpa',None,None); p.text(xc,326,'STANDBY',1.8)
    xc=X(262); tv=list(range(-80,51,10)); y=Y5[0]; black(p,xc,y,31.); an=lambda v: -100+(v+80)*200/130.; p.ticks(xc,y,25.4,30.,tv,an,.7); p.nums(xc,y,19.8,tv[::2],an,1.55); p.text(xc,y-9.4,'STATIC AIR\nTEMP °C',.85,WHT); counter(p,xc,y+12.4,4.4,6.6,'Tas','vel/tas-kt',(100,10,1),700.,cont=False); p.text(xc,y+20.6,'TAS KT',.95,WHT); hand(p,xc,y,27.,'Sat','air/sat-c',z=1.2,w=1.8,table=[[-80.,an(-80)],[50.,an(50)]]); case(p,xc,y,31.,3.,square=True)
    for y,t,k,nm in((Y5[1],'PNEUMATIC','b/x/pneu-brake-psi','PneuBrake'),(Y5[2],'HYDRAULIC','sys/brakes/accu-psi','HydBrake')): pressure(p,xc,y,31.,t,k,nm)
    p.text(xc,326,'BRAKE PRESSURE',1.8); engines(p,X); centre_left(p,X); centre_right(p,X); return p
def pressure(p,x,y,R,t,prop,nm,vals=(0,1000,2000,3000,4000),red=(0,1000),green=(2800,3500),unit='PSI X 1000',div=1000):
    kt=p.ts; k=R/31.; an=lambda v: -130+(v-vals[0])/(vals[-1]-vals[0])*260.; black(p,x,y,R)
    for q,c in((red,0xE02A1C),(green,GRN)):
        if q: p.arc(x,y,R*.90,an(q[0]),an(q[1]),c,2.2*k)
    p.ticks(x,y,R*.80,R*.96,vals,an,.8*max(k,.7)); p.nums(x,y,R*.60,vals,an,4.*k/kt,fmt=lambda v: f'{v/div:g}'); p.text(x,y+R*.40,t,2.6*k/kt,WHT); p.text(x,y+R*.78,unit,2.*k/kt,WHT); hand(p,x,y,R*.88,nm,prop,z=1.1,w=2.2*max(k,.7),hub=3.*max(k,.75),table=[[float(vals[0]),-130.],[float(vals[-1]),130.]]); case(p,x,y,R,3. if k>.8 else 2.4,square=k>.8)
def centre_left(p,X):
    c=X(-164.5); wx,wy=c-7,102.; tx=c-25; p.mod(X(-217),2,105.5,341,screws=3,holes=[chole(wx,wy,7.2,11.,3),(c+27,149,46.,46.,23.)])
    # pneumatic brake handle
    nd='PneuBrakeHandle'; x,y=c-26,56.; p.dial(x,y,17.,2.2,glass=False); p.text(x,y+23.5,'PNEUMATIC BRAKE',1.5); [p.text(x+e*12,y+11.,t,1.0,WHT) for e,t in((-1,'OFF'),(1,'ON'))]; p.put(turned([(0,0),(5.,0),(5.,14.),(0,14.)],20),x,y,'metal_dark',nd); p.put(join([slab(34,9,14,22,4.,1.6),slab(10,16,14,20,4.,1.4,cy=-6)]),x,y,'handle_red',nd); anim(nd,'rotate',-p.n,p.P(x,y),'b/x/pneu-brake',table=[[0,-30.],[1,35.]]); ctl(nd,'b/x/pneu-brake','drag','PNEUMATIC BRAKE handle: turn for more pressure (reserve for a failure of both hydraulic systems)',range=[0,1],step=.1,detents=[0.,1.])
    p.ann(c+27,43,46,10.4,'STAB OUT\nOF TRIM','AMBER',lt(LT('stab-out-of-trim')),'StabOutOfTrim'); p.ann(c+27,56,46,10.4,'ELEVATOR\nLOW PRESSURE','AMBER',lt(LT('fc-low-1'),LT('fc-low-2')),'ElevLow'); p.ann(c+27,69,46,10.4,'CABIN\nALTITUDE','RED',lt(LT('cabin-alt')),'CabinAlt')
    p.text(wx,wy-12.,'ALTITUDE SELECT',1.8); counter(p,wx,wy,7.2,11.,'AltSel','ap/target-alt-ft',(10000,1000,100),50000.,cont=False); p.text(wx+13.,wy,'00',4.1,WHT,al='l'); p.turn(c+36,wy,'ap/target-alt-ft','AltSelKnob','ALTITUDE SELECT: scroll to set',100,[0,42000],d=16,h=15,fac=.12); p.push(wx,wy+15,30,10,'ALT SEL','ap/cmd/b-lvlchg','AltSelBtn','ALT SEL: climb or descend to the selected altitude at the airspeed of the bug',act='set',val=1)
    # total air temperature, stabiliser units on a turning tape
    vals=list(range(-70,51,10)); an=lambda v: -130+(v+70)*260/120.; x,y=tx,149.; black(p,x,y,21.); p.ticks(x,y,16.8,20.4,vals,an,.6); p.nums(x,y,12.6,vals[1::3],an,1.75); p.text(x,y+11.4,'TOTAL AIR\nTEMP °C',.92,WHT); hand(p,x,y,18.4,'Tat','air/tat-c',z=1.,w=1.6,hub=2.6,table=[[-70.,-130.],[50.,130.]]); case(p,x,y,21.,2.6)
    x=c+27; p.put(slab(46,46,-6.,-5.,1.,0),x,y,'black_plastic'); case(p,x,y,21.,2.6,cav=5.); p.text(x+2,y-25.6,'STAB UNITS',1.5); s=sheet(); w,h=30.,5.4; n=18; H=h*(n+3); X_,Y_=s.room(w,H); q=s.p; q.rect(X_,Y_,w,H,0x0A0B0D); q.e.drawRect(skia.Rect.MakeXYWH(X_,Y_,w,H),q.paint(0)); q.rect(X_+23,Y_+h*(1.5+2.),4,h*(8.5-2.),0x2FC46A,0,0,True)
    for u in range(n):
        yy=Y_+h*(u+1.5); q.line([(X_+3,yy),(X_+(12 if u%5==0 else 8),yy)],WHT,.6)
        if u%5==0: q.text(X_+17,yy,str(u),4.4,WHT)
    r=30.; vv=np.linspace(0,1,64); b_=(vv-.5)*H/r; zc=-r-1.6; g=grid(np.array([[[e*w/2,-r*np.sin(b),r*np.cos(b)+zc] for b in b_] for e in(-1,1)])); g=g if (g.N*(g.P-[0,0,zc])).sum()>0 else g.flip(); g.UV=s.uv(X_+w/2+g.P[:,0],Y_+np.r_[vv,vv]*H); nd='Drum_StabUnits'; place(g,p,x,y,nd); k=np.degrees(h/r); m0=1.5-(n+3)/2; anim(nd,'rotate',p.u,p.P(x,y,zc),'surf/stab',table=[[-4.,-m0*k],[13.,-(m0+17)*k]]); p.put(prism([(-21,-1.4),(-15.5,0),(-21,1.4)],-1.2,-.6),x,y,'needle_amber')
    # rudder and elevator position indicator
    x0,y0,w,h=c-46,176.,92.,76.; p.rect(x0,y0,w,h,0x0D0F11,2); p.put(prism(rr(w+3,h+3,2.5),0,2.2,bev=.6,holes=[rr(w-2,h-2,1.5)]),c,y0+h/2,'black_plastic'); p.text(c,y0+6,'CONTROL POSITION',1.6,WHT)
    for k,t in enumerate(('UPPER','LOWER')):
        y=y0+20+k*24; p.line([(c-26,y),(c+26,y)],WHT,.5); [p.line([(c+j*8.6,y-3),(c+j*8.6,y+(0 if j else 3))],WHT,.6) for j in range(-3,4)]; p.text(c,y+7.4,t+' RUDDER',1.2,WHT); nd=f'Needle_Rudder{k}'; p.put(prism([(-2.6,.6),(2.6,.6),(0,6.4)][::1],.7,1.2).xf(rot((0,0,1),180),(0,-.2,0)),c,y,'needle_white',nd); anim(nd,'translate',p.u,None,'surf/rudder',table=[[-30.,.0258],[30.,-.0258]])
    for e,t in((-1,'l'),(1,'r')):
        x=c+e*37; p.line([(x,y0+16),(x,y0+60)],WHT,.5); [p.line([(x-3 if e<0 else x,y0+38+j*7.2),(x if e<0 else x+3,y0+38+j*7.2)],WHT,.6) for j in range(-3,4)]; p.text(x,y0+68,('LEFT','RIGHT')[e>0]+'\nELEV',1.15,WHT); nd='Needle_Elev_'+t; q=[(-e*6.6,-2.6),(-e*6.6,2.6),(-e*.6,0)]; p.put(prism(q if e>0 else q[::-1],.7,1.2),x,y0+38,'needle_white',nd); anim(nd,'translate',-p.v,None,'surf/elevator-'+t,table=[[-25.,.0216],[25.,-.0216]])
    # yaw dampers
    p.text(c,260,'YAW DAMPER',2.); p.path((c-44,260),(c-20,260)); p.path((c+20,260),(c+44,260))
    for e,t,k in((-1,'UPPER','controls/yaw-damper-off'),(1,'LOWER','b/x/yaw-damper-lwr-off')): p.tog(c+e*24,303,k,'YawDamper_'+t.lower(),t,('OFF','ON'),(1,0),f'YAW DAMPER {t}',guard='red',closed=0,ts=1.6,ls=1.8,sz=.85)
    p.ann(c,335,40,9.6,'YAW DAMPER','AMBER',lt(LT('yaw-damper')),'YawDamperLt')
def centre_right(p,X):
    p.mod(X(62),2,155,341,screws=3); xf=(X(124),X(186)); y=62.; vs=(0,2,5,15,20,25,30,40); ag=(-90,-52,-14,42,72,102,132,170); mk=[(v,a,'UP' if v==0 else str(v)) for v,a in zip(vs,ag)]
    for x,t in zip(xf,('OUTBD','INBD')): G.flapgauge(p,x,y,25.,'Flap'+t,mk,bez=2.6,square=False); p.text(x,93.5,t+' FLAPS',1.7)
    p.tog(X(80),56,'controls/ann-light','Lights','LIGHTS',('TEST','BRT','DIM'),(2,0,1),'INDICATOR LIGHTS: TEST / BRT / DIM',ts=1.5,ls=1.7,sz=.72); p.ann(X(80),90,30,10,'WARN','RED',lt('warn/config',LT('ap-disc')),'Warn')
    p.ann(X(93),105,42,9.6,'LE FLAPS','AMBER',lt(LT('le-transit')),'LeFlapsA'); p.ann(X(139.5),105,42,9.6,'LE FLAPS','GREEN',lt(LT('le-full')),'LeFlapsG'); p.ann(X(186),105,42,9.6,'TAKEOFF\nCONFIG','RED',lt(LT('to-config')),'ToConfig')
    p.text(X(139.5),115.5,'LOW OIL PRESSURE OR FILTER BYPASS',1.45); [p.ann(X(93+i*46.5),123.5,42,9.6,f'ENGINE {i+1}','AMBER',lt(LT(f'oil-press-{i+1}')),f'OilLow{i+1}') for i in range(3)]
    M.gear_lever(p,X(196),195); p.text(X(188),134.5,'LANDING GEAR',2.); p.box(X(66),134,92,43,lw=.4)
    for i,(nm,t) in enumerate((('left','LEFT\nGEAR'),('nose','NOSE\nGEAR'),('right','RIGHT\nGEAR'))): x=X(83+i*29); p.ann(x,143,26,12,t,'RED',lt(LT(f'gear-{nm}-red')),f'Gear_{nm}_red'); p.ann(x,156.5,26,12,t,'GREEN',lt(LT(f'gear-{nm}-green')),f'Gear_{nm}_green')
    p.ann(X(112),170,55,9.6,'GEAR DOORS','RED',lt(LT('gear-doors')),'GearDoors'); p.text(X(107),183,'FLT CONTROL LOW PRESS',1.35); [p.text(X(91+j*32),189,t,1.6) for j,t in enumerate(('SYS A','SYS B'))]
    for i,t in enumerate(('AILERON','ELEVATOR','RUDDER')): [p.ann(X(91+j*32),197+i*11.4,29,9.6,t,'AMBER',lt(LT(f'fc-low-{j+1}')),f'FcLow_{t}{j}') for j in(0,1)]
    p.ann(X(107),233,55,9.6,'ANTISKID INOP','AMBER',lt(LT('antiskid-inop')),'AntiskidInop'); p.ann(X(107),245,55,9.6,'SPEED BRAKE','AMBER',lt(LT('speedbrake-ext')),'SpeedbrakeExt')
    p.rect(X(68),255,143,85,0x14171A,1); p.text(X(139.5),262,'LANDING GEAR AND FLAP SPEEDS',1.8,0xE6E4DA,glow=False)
    for i,(a,b) in enumerate((('GEAR EXTEND','270 / .83'),('GEAR EXTENDED','320 / .83'),('GEAR RETRACT','200'),('ALT EXTENSION','225'))): p.text(X(72),271.5+i*17,a,1.7,0xE6E4DA,'l',False); p.text(X(72),279+i*17,b,2.1,0xE6E4DA,'l',False)
    for i,(a,b) in enumerate((('2','245'),('5','230'),('15','215'),('20','205'),('25','195'),('30','185'),('40','175'))): p.text(X(160),272.5+i*9.8,'FLAPS '+a,1.75,0xE6E4DA,'l',False); p.text(X(207),272.5+i*9.8,b,2.1,0xE6E4DA,'r',False)
# ------------------------------------------------------------------------------------------------ side panels
def pull(p,x,y,prop,node,t,tip,w=24.):
    """T handle on a rod"""
    p.put(turned([(3.4,0),(9.,0),(9.,2.),(7.,3.),(3.4,3.)],24),x,y,'metal_dark'); p.put(turned([(0,-26),(2.8,-26),(2.8,8),(0,8)],14),x,y,'metal',node); p.put(slab(w,11,8,16,4.,1.8),x,y,'lever_black',node); anim(node,'translate',p.n,None,prop,factor=.024); ctl(node,prop,'drag',tip,range=[0,1],step=.25,detents=[0.,1.]); p.text(x,y-13.5,t,1.45)
def side_clock(sd,sx,n):
    """narrow outer panel turned towards the pilot: mechanical clock with stop watch, speed card, air pulls"""
    a=47.; w,H=112.,226.; e=MIP_TOP+np.array([S(TILT)*.118,sd*.6735,-.118*C(TILT)]); u=np.array([sd*S(a),C(a),0]); f=np.array([C(a),-sd*S(a),0]); v=f*S(TILT)+np.array([0,0,-C(TILT)]); p=BP('clk_'+sx,e if sd>0 else e-u*w/1000,u,v,w,H,5.6); Y=(lambda t:t) if sd>0 else (lambda t:w-t); x,y=Y(54),54.; R=33.
    p.mod(0,0,w,H,screws=3); kt=p.ts; black(p,x,y,R); h30=lambda q:q*30.; p.ticks(x,y,R*.86,R*.97,range(12),h30,.9); p.ticks(x,y,R*.91,R*.97,[i/5 for i in range(60) if i%5],h30,.4); p.nums(x,y,R*.72,range(1,13),h30,4./kt); p.text(x,y-R*.30,'GMT',1.9/kt,WHT)
    hand(p,x,y,R*.52,'ClockH_'+sx,'sim/time-utc-s',z=.9,w=2.8,hub=0,factor=1/120.); hand(p,x,y,R*.82,'ClockM_'+sx,'sim/time-utc-s',z=1.3,w=2.,hub=0,factor=.1); hand(p,x,y,R*.88,'ClockS_'+sx,f'b/clock/{sx}/chr-s',z=1.7,w=.9,mat='needle_amber',hub=2.4,factor=6.); case(p,x,y,R,3.2,square=True)
    for i,(dx,pr,ac,tp) in enumerate(((-33,f'controls/chrono-{sx}','inc','stop watch start / stop / zero'),(33,f'b/x/clock-wind-{sx}','momentary','wind and set'))): nm=f'Pb_Clock{i}_{sx}'; p.put(turned([(0,1),(4.6,1),(4.6,8.),(4.,9.),(0,9.)],18),x+dx,y+33,'knob_grey',nm); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,pr,ac,'Clock: '+tp)
    p.text(x,99,'STOP WATCH: LEFT KNOB',1.2)
    x0=x-43; p.rect(x0,106,86,66,0xDAD5C2,1.5); T=lambda a,b,t,h: p.text(x0+a,106+b,t,h/p.ts,0x1B1D20,glow=False); T(43,6,'REFERENCE SPEEDS',3.4); [T(q,14,t,2.6) for q,t in((14,'T X 1000'),(43,'FLAPS 30'),(70,'FLAPS 40'))]
    for i,(m,q,b) in enumerate((('50',118,114),('55',124,120),('60',129,125),('65',135,130),('70',140,135))): T(14,23+i*8.6,m,3.9); T(43,23+i*8.6,str(q),3.9); T(70,23+i*8.6,str(b),3.9)
    for i,(t,pr) in enumerate((('FOOT AIR','b/x/foot-air-'+sx),('WINDSHIELD AIR','b/x/windshield-air-'+sx))): pull(p,Y(32+i*46),204.,pr,('FootAir_','WsAir_')[i]+sx,t,t+' pull: out = open')
    return p
def kick(sd,sx,n):
    """narrow panels under the main panel, in the plane of the forward bay"""
    w=406.; p=deck('kick_'+sx,BAY_TOP+np.array([0,sd*(BAY_W/2000+.0015+w/2000),0]),BAY_TILT,w,KICK_H,4.6); Y=(lambda t:t) if sd>0 else (lambda t:w-t); p.mod(min(Y(0),Y(254)),0,254,KICK_H,screws=2); p.poly_mod([(Y(a),b) for a,b in((255.5,0),(405,0),(405,62),(385,103.5),(255.5,103.5))],[(Y(262),5),(Y(262),98),(Y(398),6),(Y(380),97)])
    x=Y(334); p.put(turned([(0,-4),(34,-4),(34,0),(40,0),(40,3),(37,6.4),(31,6.4),(29,2),(0,2)],40),x,54,'black_plastic'); [p.put(slab(57*np.sqrt(1-t*t*.9),2.2,2.2,7.4,.8,.3,cy=t*28),x,54,'black_plastic',rot=18*sd) for t in(-.6,-.2,.2,.6)]; p.text(x,9.5,'AIR',1.8)
    def head(x0,bw,t,tw): p.box(x0,8,bw,89); p.rect(x0+bw/2-tw/2,6.5,tw,3.4,ck.PAN); p.e.drawRect(skia.Rect.MakeXYWH(x0+bw/2-tw/2,6.5,tw,3.4),p.paint(0)); p.text(x0+bw/2,8.4,t,2.2)
    if sd<0:                                                                # x counts from the left edge here: the outer part with the air outlet is at the left (0..150), the knobs from 152 on
        X_=lambda a: w-a; head(X_(142),134,'WARNING TESTS',84.)
        for i,(t,k,l) in enumerate((('MACH 1','b/test/mach-1','Mach airspeed warning 1: clacker'),('MACH 2','b/test/mach-2','Mach airspeed warning 2: clacker'),('STALL 1','b/test/stall-1','Stall warning 1: stick shaker'),('STALL 2','b/test/stall-2','Stall warning 2: stick shaker'))): p.push(X_(125-i*32),44,18,12,'TEST',k,'WarnTest'+str(i),l+' test',label=t.replace(' ','\n'),side='t',ls=1.8)
        p.sel(X_(112),78,[(-40,'A',0),(40,'B',1)],'b/x/airspeed-warning-mode','AirspeedWarn','AIRSPEED WARNING: mode A = 390 kt / B = 350 kt',d=11,ts=1.7,lr=8.6); p.text(X_(62),78,'AIRSPEED\nWARNING MODE',1.7)
        K=((234,31,'MAIN PANEL','controls/light-panel','PanelLt_l','Lettering of the main panel and pedestal'),(198,31,'BACKGROUND','controls/light-flood','Background','Light over the main panel'),(162,31,'PEDESTAL','controls/light-flood-ped','PedFlood','Light over the pedestal'),(234,80,'RADAR','controls/wxr-bright-l','WxBrt_l','Weather radar picture brightness'),(198,80,'GLARESHIELD','controls/light-console-l','GlareLt','Light on the glareshield panels'),(162,80,'COMPASS','controls/light-stby-compass','CompassLt','Light of the magnetic compass'))
        for a,y,t,pr,nm,tip in K: p.dim(X_(a),y,pr,nm,t,tip=tip,d=13,ls=1.5)
    else:
        head(8,152,'GROUND PROXIMITY',92.); p.ann(29,31,28,13,'INOP','AMBER',lt(LT('gpws-inop')),'GpwsInop'); p.push(29,64,15,11,None,'controls/surv-gpws-test','GpwsTest','GROUND PROXIMITY system test',label='SYS TEST',side='b')
        for i,(t,k) in enumerate((('FLAP','controls/surv-flap-off'),('GEAR','b/gpws-gear-off'),('TERR','controls/surv-terr-off'))): p.tog(66+i*35,58,k,'Gpws_'+t,t,('INHIBIT','NORM'),(1,0),f'GROUND PROXIMITY {t} INHIBIT',guard='red',closed=0,sz=.85,ts=1.7,ls=2.1)
        for a,y,t,pr,nm,tip in((226,31,'MAIN PANEL','controls/light-panel','PanelLt_r','Lettering of the main panel and pedestal'),(184,31,'BACKGROUND','controls/light-flood','Background_r','Light over the main panel'),(226,80,'RADAR','controls/wxr-bright-r','WxBrt_r','Weather radar picture brightness'),(184,80,'GLARESHIELD','controls/light-console-l','GlareLt_r','Light on the glareshield panels')): p.dim(a,y,pr,nm,t,tip=tip,d=13,ls=1.6)
    return p
def bay():
    """forward bay: weather radar between two CDUs (added later to these aircraft)"""
    p=deck('bay',BAY_TOP,BAY_TILT,BAY_W,BAY_H,6.); M.cdu(p,3.,1.5,1); M.cdu(p,BAY_W-149.,1.5,2); x=BAY_W/2; y=88.; W,H=150.,128.; p.mod(x-111,1.5,222,229,screws=3,holes=[(x,y,W+2,H+2,10)]); bow=lambda u,v: 1.6-2.2*((u/75.)**2+(v/64.)**2)*.5
    p.put(prism(rr(W+18,H+18,14.,n=8),-6.,8.,bev=2.2,holes=[rr(W,H,9.)]),x,y,'black_plastic'); m=grid(np.array([[[u,v,bow(u,v)] for u in np.linspace(-W/2,W/2,13)] for v in np.linspace(-H/2,H/2,11)])); p.put(m if m.N[:,2].mean()>0 else m.flip(),x,y,'radar_glass'); o=-H/2+8
    for r in(36,72,108): P_=[(r*np.sin(t),o+r*np.cos(t)) for t in np.radians(np.linspace(-48,48,40))]; p.put(tube(np.array([[u,v,bow(u,v)+.1] for u,v in P_ if abs(u)<W/2-3 and v<H/2-3]),.35,5),x,y,'needle_white')
    y=204.; p.text(x,174.,'WEATHER RADAR',2.1); p.sel(x-84,y,[(-90,'OFF',0),(-30,'WX',1),(30,'WX+T',2),(90,'MAP',3)],'controls/wxr-mode','WxrMode','Weather radar: OFF / weather / weather and turbulence / ground map',d=14,ts=1.5,lr=10.8); p.dim(x-30,y,'controls/wxr-gain','WxrGain','GAIN',rng=(-1,1),lo='MIN',hi='MAX',tip='Weather radar gain (middle = automatic)',d=13); p.dim(x+18,y,'controls/wxr-tilt','WxrTilt','TILT',rng=(-1,1),lo='-15',hi='+15',tip='Weather radar antenna tilt',d=13); p.sel(x+78,y,[(-90,'20',20),(-30,'40',40),(30,'80',80),(90,'160',160)],'controls/efis-l-range','WxrRange','Weather radar range (nautical miles)',d=14,ts=1.5,lr=10.8); return p
# ------------------------------------------------------------------------------------------------ glareshield
def wheel(p,x,y,name,tip,R=22.,w=9.):
    """thumb wheel of the pitch command (vertical speed)"""
    p.rect(x-8,y-14,16,28,0x0A0B0D,2.5); p.put(prism(rr(17,30,3),0,1.8,bev=.5,holes=[rr(10.5,24,1.6)]),x,y,'metal_dark'); a=np.linspace(0,2*np.pi,24*4,endpoint=False); q=R-.9*(.5-.5*np.cos(a*24)); nd='Knob_'+name; p.put(prism(np.c_[q*np.sin(a),q*np.cos(a)],-w/2,w/2,bev=.7,smooth=50).xf(XR,(0,0,5.-R)),x,y,'knob_ivory',nd); anim(nd,'rotate',p.u,p.P(x,y,5.-R),'ap/target-vs-fpm',factor=-.10); ctl(nd,'ap/target-vs-fpm','drag',tip,step=100,range=[-6000,6000])
def modekeys(p,cx,cy,name,Q,d,r0,r1,tip,table):
    """mode selector whose knob follows the mode in force; every printed word is the key of its mode.  Q = [(angle, word, mode, explanation, lamp)]"""
    nm='Knob_'+name; b='ap/cmd/b-'; p.c.drawCircle(cx,cy,d/2+1.4,p.paint(0x1B1F23)); p.knob(cx,cy,d,'bsel',nm,h=12.); anim(nm,'rotate',-p.n,p.P(cx,cy),{'sum':[['ap/b/hdgsel',1.],['ap/b/hdghold',1.],['ap/b/lnav',2.],['ap/b/vorloc',3.],['ap/b/app',4.]]},table=table); ctl(nm,b+'hdghold','set',tip+': holds the present heading (a printed word beside it selects a mode)',value=1)
    for a,t,k,tp in Q:
        q=np.radians(a); w=max(14.,CW(t)*3.1+4.); up_=abs(np.sin(q))<.35; r=r0 if up_ else r1; x,y=cx+(r+(0 if up_ else (w/2-7)))*np.sin(q),cy-r*np.cos(q); p.line([(cx+(d/2+1.8)*np.sin(q),cy-(d/2+1.8)*np.cos(q)),(cx+(d/2+3.8)*np.sin(q),cy-(d/2+3.8)*np.cos(q))],LEG,.6); nd=f'Pb_{name}_{k}'; p.key(x,y,w,8.4,1.2,node=nd,face=0x23282C,well=.4); p.text(x,y+.7,t,3.1/p.ts,WHT); ctl(nd,b+k,'set',f'{t}: {tp}',value=1); anim(nd,'translate',-p.n,None,'controls/press/'+nd,factor=.0008)
        if k!='toga': p.lamp(x,y-3.1,w*.7,1.2,'|','GREEN',f'ap/b/{k}',.5,99,f'{name}_{k}',1.27,nd)
def modebtn(p,x,y,w,h,t,k,name,tip):
    M_=p.push(x,y,w,h,None,'ap/cmd/b-'+k,name,tip,act='set',val=1); p.text(x,y+1.1,t,min(3.1,(w-2)/CW(t.split(chr(10))[0]),(h-3.)/(1+1.5*t.count('\n')))/p.ts,WHT); p.lamp(x,y-h/2+1.6,w*.66,1.3,'|','GREEN','ap/b/'+k,.5,99,name,3.06,M_)
def fdpanel(p,x0,n):
    """flight director panel: switch, mode selector, pitch command wheel, altitude hold"""
    X=lambda a: x0+a; p.text(X(EFIS_W/2),5.2,f'FLIGHT DIRECTOR {n}',1.9); Q=[(-108,'HDG','hdgsel','turns to the heading bug'),(-55,'NAV','lnav','follows the route of the navigation computer'),(0,'VOR LOC','vorloc','captures the VOR radial or localiser'),(55,'APP','app','captures localiser and glide slope'),(108,'GA','toga','go-around')]
    p.tog(X(15),40,f'controls/fd-{n}',f'Fd{n}','F/D',('ON','OFF'),(1,0),f'Flight director {n}',sz=.7,ts=1.6,ls=1.8); modekeys(p,X(60),44.,f'FdMode{n}',Q,19.,20.5,21.5,f'Flight director {n} mode selector',[[0,-150.],[1,-108.],[2,-55.],[3,0.],[4,55.]])
    modebtn(p,X(118),20,24,14,'ALT\nHOLD','althold',f'FdAlt{n}','ALT HOLD: holds the present altitude'); wheel(p,X(122),54.,f'PitchCmd{n}','PITCH COMMAND wheel: vertical speed, scroll up = climb'); modebtn(p,X(101),65,16,10,'V/S','vs',f'FdVs{n}','V/S: vertical speed mode with the value of the pitch wheel'); p.text(X(102),52,'PITCH\nCMD',1.4)
GSH=68.
def glare():
    from ped737 import knob_loft
    g=1.2; W=2*(EFIS_W+g)+MCP_W; H=MCP_H; p=deck('mcp',MCP_TOP,MCP_TILT,W,H,7.4,ts=1.6); XM=EFIS_W+g; X=lambda t: XM+t; p.mod(0,0,EFIS_W,H,screws=2); p.mod(W-EFIS_W,0,EFIS_W,H,screws=2); p.mod(XM,0,MCP_W,H,screws=3); fdpanel(p,0,1); fdpanel(p,W-EFIS_W,2)
    for n,x in((1,104),(2,270),(3,436)):
        t=str(n); cx,cy=X(x),35.; pr=O(f'fire-eng-{t}'); p.rect(cx-34,cy-21,68,42,0x14171A,4); p.rect(cx-34,cy-21,68,42,LEG,4,.5,True); p.text(cx,cy-28.,f'ENGINE {t} FIRE',2.); nd='FireHandle_'+t
        p.put(join([slab(9,9,-30,16,2,.5),turned([(0,0),(12,0),(12,2),(9,3),(0,3)],24)]),cx,cy,'metal_dark',nd); p.put(knob_loft(58.,[(12,6,0,.86),(14,9.4,0,.98),(22,11.2,0,1.),(32,10.6,0,1.),(37,7.4,0,.93)]),cx,cy,'handle_red',nd); m=flat_rect(28,10,37.2); m.UV=LIT.cell('FIRE '+t,'FRED',28,10.); nl='Lit_'+nd; p.put(slab(30,12,36.6,37.1,2,.1),cx,cy,'handle_dark',nd); p.put(m,cx,cy,'legend_lit',nl,parent=nd); anim(nl,'visible',prop=lt(LT('fire-eng-'+t)),min=.5,max=99); anim(nd,'translate',p.n,None,pr,factor=.026); ctl(nd,pr,'toggle',f'Fire handle engine {t}: pull / push back (fuel, hydraulic fluid, bleed air and generator off)',labels=['IN','PULLED'],values=[0,1])
        for e,b in((-1,'1'),(1,'2')): x_=cx+e*18; p.push(x_,65.6,29,11,'DISCH '+b,O(f'agent-eng-{t}-{b}'),f'Disch{t}_{b}',f'DISCH: extinguisher bottle {b} into engine {t} (after pulling the handle)',act='toggle')
    for x,t,c,k in((22,'WHEEL\nWELL','RED','wheel-well'),(187,'BOTTLE 1\nDISCHARGE','AMBER','bottle-1'),(353,'BOTTLE 2\nDISCHARGE','AMBER','bottle-2')): p.ann(X(x),17,34,13,t,c,lt(LT(k)),'Fire_'+k)
    p.tog(X(168),53,'b/fire-test','FireTest','FIRE',('TEST','OFF'),(1,0),'FIRE TEST: detectors of engines, APU and wheel well',ts=1.5,ls=1.7,sz=.66); p.push(X(203),58,17,12,None,'b/bell-cutout','BellCutout','BELL CUTOUT: silences the fire bell',label='BELL\nCUTOUT',side='t',ls=1.6)
    p.sel(X(353),57,[(-50,'A',-1),(0,'BOTH',0),(50,'B',1)],'b/x/ovht-det-1','DetLoop','Fire detector loops A / BOTH / B',d=12,ts=1.5,lr=9.); p.text(X(353),35.5,'DETECTOR LOOP',1.5)
    p.push(X(22),56,28,14,'BELL\nOFF','warn/ack','FireBellReset','Silences the present warning',act='set',val=1); p.ann(X(516),17,34,13,'APU\nFIRE','RED',lt(LT('fire-apu')),'ApuFire'); p.push(X(516),56,28,14,'RECALL','b/recall','Recall','Recalls all warning lights'); return p
def gs_side(sd,sx,n):
    """outer glareshield panels: warning lights, microphone and clock buttons, map light"""
    W0=2*(EFIS_W+1.2)+MCP_W; a=37.; w,H=262.,GSH; u=np.array([sd*S(a),C(a),0]); f=np.array([C(a),-sd*S(a),0]); v=f*S(MCP_TILT)+np.array([0,0,-C(MCP_TILT)]); e=MCP_TOP+np.array([0,sd*(W0/2000+.002),0]); p=BP('gs_'+sx,e if sd>0 else e-u*w/1000,u,v,w,H,6.); Y=(lambda t:t) if sd>0 else (lambda t:w-t); GS[sx]=(e,e+sd*u*w*.001,f,v)
    p.poly_mod([(Y(q),y) for q,y in((0,0),(w-40,0),(w,14),(w,H-16),(w-24,H),(0,H))],[(Y(5),5),(Y(5),H-5),(Y(w-8),24),(Y(w-30),H-6)])
    def light(q,t,c,pr,nm,prop,act,tip,val=None,w_=30.,h_=20.,y=34.): x=Y(q); nd=f'Pb_{nm}_{sx}'; p.rect(x-w_/2-1.6,y-h_/2-1.6,w_+3.2,h_+3.2,0x08090B,1.5); p.bezel(x,y,w_+.4,h_+.4,1.4,2.4); p.key(x,y,w_,h_,3.4,node=nd,well=.4,face=0x17191B); p.text(x,y,t,min(3.2,capfit(t,w_-2,h_-2))/p.ts,0x3C3B38,glow=False); p.lamp(x,y,w_-1,h_-1,t,c,pr,.5,99,nm+'_'+sx,3.46,nd); anim(nd,'translate',-p.n,None,'controls/press/'+nd,factor=.0014); ctl(nd,prop,act,tip,value=val)
    light(28,'AUTOPILOT\nDISENGAGE','FRED',lt(LT('ap-disc')),'ApDiscLt','ap/cmd/b-ap-disc','set','AUTOPILOT DISENGAGE light: press to reset',1,36.); light(71,'PULL UP','FRED',lt(LT('pull-up')),'PullUp','warn/ack','set','PULL UP light: press to silence a warning',1); light(109,'BELOW\nG/S','FAMBER',lt(LT('below-gs')),'BelowGs','controls/surv-gs-off','toggle','BELOW G/S light: press to inhibit the glide slope warning'); light(147,'MASTER\nWARNING','FRED',lt(LT('master-warning')),'MasterWarn','warn/ack','set','Warning light: press to silence',1)
    p.push(Y(180),33,14,11,'MIC','com/ptt','Mic_'+sx,'MIC: push to talk'); nm='Pb_GsClock_'+sx; x=Y(205); p.text(x,20,'CLOCK',2.); p.put(turned([(0,0),(8.4,0),(8.4,2.),(7.,2.6),(7.,1.4),(0,1.4)],28),x,33,'metal_dark'); p.put(turned([(0,1.2),(6.4,1.2),(6.4,4.6),(5.6,5.4),(0,5.6)],24),x,33,'knob_grey',nm); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0016); ctl(nm,f'controls/chrono-{sx}','inc','CLOCK: stop watch start / stop / zero'); p.dim(Y(233),35,f'controls/light-map-{sx}','MapLt_'+sx,'MAP',tip='Map light',d=11,hi='BRT',lo='OFF',ls=1.7); return p
def build():
    main_panel()
    for sd,sx,n in SIDES: side_clock(sd,sx,n); kick(sd,sx,n); gs_side(sd,sx,n)
    bay(); glare()
