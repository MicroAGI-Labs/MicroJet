"""777 main instrument panel, forward aisle stand (CDUs, lower display) and glareshield."""
from lay777 import *
import main737 as M7
GS={}                                                                        # end points of the outer glareshield panels, used by the shell
WING=0x2B2622                                                                # colour of the glareshield face beside the panels
M7.KEYS=[[('INIT\nREF','INITREF'),('RTE','RTE'),('DEP\nARR','DEPARR'),('ALTN','ALTN'),('VNAV','VNAV')],[('FIX','FIX'),('LEGS','LEGS'),('HOLD','HOLD'),('FMC\nCOMM','FMCCOMM'),('PROG','PROG')],[('MENU','MENU'),('NAV\nRAD','NAVRAD')],[('PREV\nPAGE','PREV'),('NEXT\nPAGE','NEXT')]]
def main_panel():
    p=deck('main',MIP_TOP,TILT,MIP_W,MIP_H,6.,ts=1.85); X=lambda x: x+MIP_W/2; hole=lambda x: (X(x),YD,204,204)
    for sd,sx,n in SIDES:
        a=[(217.5,2),(452,2),(560,47),(652,91),(699,124),(699,343),(217.5,343)]; p.poly_mod([(X(sd*x),y) for x,y in a],[(X(sd*x),y) for x,y in((223,8),(223,337),(692,136),(692,336),(446,8),(556,54))],holes=[hole(sd*541),hole(sd*324)])
        p.square_du(X(sd*541),YD,'DU_OL' if sd<0 else 'DU_OR'); p.square_du(X(sd*324),YD,'DU_IL' if sd<0 else 'DU_IR'); y=326.
        x=sd*(384 if sd<0 else 400); p.sel(X(x),y,[(-75,'EICAS',0),(-28,'NAV',1),(28,'MFD',2),(75,'PFD',3)],f'b/du/inbd-{sx}','InbdDspl_'+sx,'INBOARD DISPLAY selector: EICAS / NAV / MFD / PFD',d=16,ts=1.6,lr=12.4,h=11.); p.text(X(x)-34,y+5,'INBOARD\nDSPL',1.8,al='r')
        if sd<0: p.sq(X(-262),y+3,'controls/true-mag','HdgRef','HDG REF','HDG REF: magnetic north NORM / TRUE',('NORM','WHITE','controls/true-mag',-.5,.5),('TRUE','GREEN','controls/true-mag',.5,2),labels=('NORM','TRUE'),ls=1.7,side='l')
        else: p.sel(X(272),y,[(-45,'L',0),(0,'AUTO',1),(45,'R',2)],'b/sw/fmc','FmcSel','FMC selector: L / AUTO / R',d=16,ts=1.7,lr=12.4,h=11.); p.text(X(272)-19,y+5,'FMC',1.8,al='r')
    # ---- standby instrument strip
    sx=-161.; p.mod(X(-215.5),2,109,341,holes=[(X(sx),226,100,100)],screws=3); x,y=X(sx),226.; p.put(slab(78,56,0,1.6,3,.6),x,136,'panel_plain'); [p.screw(x+i*33,136+j*22,1.9,1.6) for i in(-1,1) for j in(-1,1)]; p.text(x,170,'STANDBY',1.8)
    p.put(flat_rect(74,74,1.6),x-3,y-3,'screen_ISFD','DU_ISFD'); scr('ISFD',(512,512)); p.put(prism(rr(98,98,4,n=5),-8,4.2,bev=1.1,holes=[rr(74.6,74.6,2,-3,3)]),x,y,'du_frame')
    for i,(l,pr,ac,tp) in enumerate((('APP','b/isfd/app','inc','approach deviation OFF / ILS'),('HP/IN','b/isfd/hpin','inc','altimeter setting in hPa / inches'),('+','b/isfd/plus','inc','brighter'),('-','b/isfd/minus','inc','dimmer'),('RST','b/isfd/rst','push','attitude reset'))):
        q=(x+42,y-38+i*12.); n=f'Pb_Isfd{i}'; p.put(slab(9.6,7.6,3.6,6.2,1.2,.5),*q,'knob_grey',n); u=LIT.cell(l,'PRINT',8.6,5.2); m=flat_rect(8.6,5.2,6.26); m.UV=u; p.put(m,*q,'legend_print',n); anim(n,'translate',-p.n,None,'controls/press/'+n,factor=.0012); ctl(n,pr,ac,'Standby instrument '+l+': '+tp)
    p.turn(x+40,y+38,'b/isfd/baro','IsfdBaro','Standby altimeter setting: scroll to set, press = STD',1,[940,1060],d=11,h=15,fac=15.,push='b/isfd/std'); anims[-1]['offset']=-15*1013.25
    p.rect(X(sx)-44,287,88,48,0x2A241F,1); p.text(X(sx),293,'STANDBY COMPASS',1.7,0xE6E4DA,glow=False)
    for i,(a,b) in enumerate((('FOR','N  30  60  E  120  150'),('STEER','0  31  61  90  119  149'),('FOR','S  210  240  W  300  330'),('STEER','181  211  240  269  300  330'))): p.text(X(sx)-41,303+i*8.4,a,1.35,0xE6E4DA,'l',False); p.text(X(sx)+41,303+i*8.4,b,1.35,0xE6E4DA,'r',False)
    # ---- centre: EICAS and type plate
    p.mod(X(-104.5),2,209,341,holes=[hole(0)],screws=2); p.square_du(X(0),YD,'DU_UP'); p.put(slab(150,16,0,1.4,2,.5),X(0),322,'metal_dark'); m=flat_rect(140,12,1.46); m.UV=LIT.cell('777-300ER','PRINTW',70,6.); p.put(m,X(0),322,'legend_print')
    # ---- ground proximity, landing gear, automatic brakes
    p.mod(X(106.5),2,109,341,screws=2); gx=X(161.); p.text(gx,96,'GND PROX',2.)
    for i,(t,k,nm) in enumerate((('G/S\nINHIBIT','controls/surv-gs-off','GpwsGs'),('FLAP\nOVRD','controls/surv-flap-off','GpwsFlap'),('GEAR\nOVRD','b/gpws-gear-off','GpwsGear'),('TERR\nOVRD','controls/surv-terr-off','GpwsTerr'))):
        px,py=((gx-34+i*34,119) if i<3 else (gx+34,150)); p.sq(px,py,k,nm,t,'GND PROX '+t.replace('\n',' '),(t.split('\n')[1] if i else 'INHB','WHITE',k,.5,2),None if i else ('GND\nPROX','AMBER',LT('below-gs')),w=15.5,h=12.6,ls=1.45,labels=('NORM',t.split('\n')[1]))
    gear(p,gx-20,184); p.push(gx+10,150,10,10,None,'b/x/gear-lock-ovrd','LockOvrd','LOCK OVRD: releases the lock of the gear lever',label='LOCK\nOVRD',side='b',ls=1.4,face=0x33373B); k='controls/gear-gravity'; p.sq(gx+32,196,k,'AltnGear','ALTN\nGEAR','ALTN GEAR: NORM / DN (gear falls by its own weight)',('NORM','WHITE',k,-.5,.5),('DN','WHITE',k,.5,2),lid='black',ls=1.7,w=15.5,h=13.,labels=('NORM','DN')); p.ann(gx+32,222,24,9.,'GEAR\nDOORS','AMBER',LT('gear-doors'),'GearDoors')
    p.text(gx-34,247,'AUTOBRAKE',2.); p.sel(gx,276,[(-132,'RTO',0),(-95,'OFF',1),(-58,'DISARM',2),(-20,'1',3),(16,'2',4),(52,'3',5),(90,'4',6),(130,'MAX\nAUTO',7)],'b/autobrake','AutoBrake','AUTOBRAKE selector',d=22,ts=1.7,lr=16.)
    p.rect(gx-48,308,96,30,0x2A241F,1); p.text(gx,312.5,'FLAP LIMIT (IAS)',1.8,0xE6E4DA,glow=False)
    for i,(a,b) in enumerate((('1','265K'),('5','245K'),('15','230K'),('20','225K'),('25','200K'),('30','180K'))): cx=gx-44+(i//3)*48; yy=319.5+(i%3)*6.4; p.text(cx,yy,a,1.8,0xE6E4DA,'l',False); p.text(cx+40,yy,b,1.8,0xE6E4DA,'r',False)
    return p
def gear(p,x,y):
    """landing gear lever: wheel shaped knob, UP and DN"""
    p.rect(x-8,y-44,16,90,0x08090A,3); p.put(prism(rr(17,94,5),0,1.6,bev=.4,holes=[rr(8.6,84,3)]),x,y+1,'metal_dark'); p.text(x-9,y-50.5,'UP',2.8); p.text(x-9,y+52,'DN',2.8); p.text(x-24,y-16,'RETRACT\n270K\n.82M',1.3); p.text(x-24,y+18,'EXTEND\n270K\n.82M',1.3); Q=rot((0,1,0),90); nd='GearLever'
    p.put(join([slab(5.6,9,-50,46,1.6,.6),turned([(0,40),(4.6,40),(4.6,48),(0,48)],16)]),x,y+1,'metal',nd); p.put(turned([(5.2,-3.8),(7.8,-6.2),(11.8,-6.6),(14.2,-5.2),(15.,-2.6),(15.,2.6),(14.2,5.2),(11.8,6.6),(7.8,6.2),(5.2,3.8)],36).xf(Q,(0,0,54)),x,y+1,'knob_ivory',nd); p.put(turned([(0,-5.),(5.,-5.),(5.6,-3.8),(5.6,3.8),(5.,5.),(0,5.)],22).xf(Q,(0,0,54)),x,y+1,'lever_black',nd)
    anim(nd,'rotate',p.u,p.P(x,y+1,-52),'controls/gear',table=[[0,-20.],[1,20.]]); ctl(nd,'controls/gear','toggle','Landing gear lever: UP / DN',values=[0,1],labels=['UP','DN'])
def side_clock(sd,sx,n):
    """outer panel turned towards the pilot: clock, source switches, screen brightness, heaters"""
    a=44.; w,H=150.,220.; y0=126.; e=MIP_TOP+np.array([S(TILT)*y0*.001,sd*.7005,-C(TILT)*y0*.001]); u=np.array([sd*S(a),C(a),0]); f=np.array([C(a),-sd*S(a),0]); v=f*S(TILT)+np.array([0,0,-C(TILT)]); p=BP('clk_'+sx,e if sd>0 else e-u*w/1000,u,v,w,H,6.); Y=(lambda t:t) if sd>0 else (lambda t:w-t); x,y=Y(47),50.
    p.mod(0,0,w,H,screws=3,holes=[(x,y,78,78,39)]); p.put(flat_rect(68,68,-1.),x,y,'screen_CLOCK_'+sx.upper(),'DU_CLOCK_'+sx.upper()); scr('CLOCK_'+sx.upper(),(256,256)); p.put(slab(76,76,-8,-1.6,1,0),x,y,'black_plastic')
    a_,b_=np.array(circle(39.5,48)),np.array(circle(33.6,48)); p.put(up(grid(np.stack([np.c_[a_,np.full(48,0.)],np.c_[a_,np.full(48,2.6)],np.c_[a_*.95,np.full(48,3.6)],np.c_[b_*1.02,np.full(48,2.6)],np.c_[b_,np.full(48,-1.2)]],1),cu=True)),x,y,'black_plastic'); k=f'b/clock/{sx}/'
    for i,(dx,dy,t,pr,ac,tp) in enumerate(((-36,-36,'CHR',f'controls/chrono-{sx}','inc','CHR: stop watch start / stop / zero'),(36,-36,'TIME/DATE',k+'time','inc','TIME/DATE: UTC time, UTC date, manual time, manual date'),(29,40,'-',k+'minus','inc','-: hour of the manual time back'),(41,40,'+',k+'plus','inc','+: hour of the manual time forward'))): nm=f'Pb_Clock{i}_{sx}'; p.put(turned([(0,1),(4.4,1),(4.4,5.6),(3.8,6.4),(0,6.4)],18),x+dx,y+dy,'knob_grey',nm); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,pr,ac,'Clock '+tp); p.text(x+dx,y+dy+(-8. if dy<0 else 8.2),t,1.5)
    p.sel(x-36,y+38,[(-60,'RESET',-1),(0,'HLD',0),(60,'RUN',1)],k+'et','ClockEt_'+sx,'Clock ET: elapsed time RUN / HLD / RESET (springs back)',d=9.5,ts=1.3,lr=8.6,h=9.)
    X=Y(122); p.text(X,8,'INSTR SOURCE',1.7); g=f'b/sw/nav-{sx}'; ow,ot=('L','R') if sd<0 else ('R','L')
    p.sq(X,24,g,'SrcNav_'+sx,'NAV',f'NAV source: FMC {ow}, FMC {ot}, CDU',('FMC '+ot,'WHITE',g,.5,1.5),('CDU','WHITE',g,1.5,3),act='set',values=(0,1,2),labels=('FMC '+ow,'FMC '+ot,'CDU'),side='b',ls=1.6,h=13.)
    for i,(t,q,tp) in enumerate((('DSPL CTRL','dspl','display control source NORM / ALTN'),('AIR DATA/ATT','adata','air data and attitude source NORM / ALTN'))): g=f'b/sw/{q}-{sx}'; p.sq(X,51+i*27,g,f'Src_{q}_{sx}',t,t+': '+tp,('ALTN','WHITE',g,.5,2),labels=('NORM','ALTN'),side='b',ls=1.6,h=13.)
    p.line([(8,112),(w-8,112)],LEG,.4)
    for i,(t,pr,nm,tp) in enumerate((('OUTBD DSPL',f'controls/pfd-brightness-{sx}','DuOut_','brightness of the outboard display'),('INBD DSPL',f'controls/nd-brightness-{sx}','DuIn_','brightness of the inboard display'),('WXR / TERR',f'controls/wxr-bright-{sx}','WxBrt_','brightness of the weather and terrain picture'),('FOOT\nHEATER',f'controls/foot-warmer-{sx}','FootHt_','air at the feet'),('SHOULDER\nHEATER',f'b/x/shoulder-heat-{sx}','ShoulderHt_','air at the shoulder'),('WINDSHIELD\nAIR',f'b/x/windshield-air-{sx}','WsAir_','air along the windshield'))): p.dim(Y(26+(i%3)*49),141+(i//3)*52,pr,nm+sx,t,tip=t.replace('\n',' ')+': '+tp,d=14,ls=1.6,hi='BRT' if i<3 else 'HIGH')
    return p
def bay():
    p=deck('bay',BAY_TOP,BAY_TILT,BAY_W,BAY_H,6.5); M7.cdu(p,3.,1.5,1); M7.cdu(p,BAY_W-149.,1.5,2); x=BAY_W/2; p.mod(x-111,1.5,222,229,screws=0,holes=[(x,104,204,204)]); p.square_du(x,104,'DU_LO'); [p.screw(x+k*106,y,2.) for k in(-1,1) for y in(5,226)]
    for dx,t,pr,nm in((-78,'UPPER DSPL','controls/ewd-brightness','DuUp'),(-40,'LOWER DSPL','controls/sd-brightness','DuLo')): p.dim(x+dx,220.5,pr,nm,None,tip=t+' brightness',d=9.5,lo=None,hi=None,h=10.); p.text(x+dx+7.6,220.5,t.replace(' ','\n'),1.3,al='l')
    p.sq(x+64,220.5,'b/sw/dspl-c','CtrSrc','CENTER DSPL\nCTRL SOURCE','CENTER DSPL CTRL SOURCE: NORM / ALTN',('ALTN','WHITE','b/sw/dspl-c',.5,2),low=False,w=17,h=9.6,side='l',ls=1.3,labels=('NORM','ALTN')); return p
def efis(p,x0,s):
    X=(lambda a: x0+a); c=f'controls/efis-{s}-'; b=f'b/efis/{s}/'; W=EFIS_W; a,o=('L','l') if s=='l' else ('R','r')
    p.sel(X(24),23,[(-36,'RADIO',0),(36,'BARO',1)],b+'mins-ref','MinsMode_'+s,'MINS reference: RADIO / BARO',d=20,ts=1.6,lr=13.6,h=5.); p.text(X(24),5.,'MINS',2.); p.turn(X(24),23,b+'mins','Mins_'+s,'MINS: scroll to set the minimum, press = RST',10,[-10,15000],d=12.5,h=16,fac=1.2,push=b+'mins-rst'); p.text(X(24)-13,33,'RST',1.4,al='r')
    p.sel(X(W-24),23,[(-36,'IN',1),(36,'HPA',0)],'controls/baro-inhg','BaroUnit_'+s,'BARO unit: inches / hectopascal',d=20,ts=1.6,lr=13.6,h=5.); p.text(X(W-24),5.,'BARO',2.); p.turn(X(W-24),23,'controls/baro-hpa','Baro_'+s,'BARO: scroll to set, press = STD',1,[940,1060],d=12.5,h=16,fac=15.,push=c+'std',pull=c+'std'); anims[-1]['offset']=-15*1013.25; p.text(X(W-24)+13,33,'STD',1.4,al='l')
    p.pk(X(60),17,13,10,'FPV',b+'fpv','Fpv_'+s,'FPV: flight path vector',act='toggle',ts=2.2); p.pk(X(80),17,13,10,'MTRS',b+'mtrs','Mtrs_'+s,'MTRS: metric altitude',act='toggle',ts=2.2)
    for i,x in((1,12.),(2,W-12.)): l='LR'[i-1]; p.tog(X(x),53,c+f'brg{i}',f'Vor{i}_{s}',None,(f'VOR {l}','',f'ADF {l}'),(1,0,-1),f'Bearing pointer {l}: VOR / OFF / ADF',sz=.55,ts=1.5); p.text(X(x+(6. if i==1 else -6.)),53,'OFF',1.4,al='l' if i==1 else 'r')
    p.sel(X(48),52,[(-66,'APP',0),(-24,'VOR',1),(24,'MAP',3),(66,'PLN',4)],c+'mode','NdMode_'+s,'Navigation display mode: APP / VOR / MAP / PLN',d=18,ts=1.6,lr=13.2,h=10.); M7.mid(p,X(48),52,'CTR',b+'ctr','NdCtr_'+s,'CTR: centred picture'); p.sel(X(91),52,[(-108,'10',10),(-72,'20',20),(-36,'40',40),(0,'80',80),(36,'160',160),(72,'320',320),(108,'640',640)],c+'range','NdRange_'+s,'Navigation display range (nautical miles)',d=18,ts=1.5,lr=12.4,h=10.); M7.mid(p,X(91),52,'TFC',c+'traf','NdTfc_'+s,'TFC: traffic')
    for i,(t,k,l) in enumerate((('WXR','wx','weather radar'),('STA','vord','radio stations'),('WPT','wpt','waypoints'),('ARPT','arpt','airports'),('DATA','data','altitude and time at the waypoints'),('POS','pos','positions of the inertial units and radio bearings'),('TERR','terr','terrain'))): p.pk(*((X(15.5+i*21.8),75.) if i<6 else (X(124.5),88.)),17.,9.6,t,c+k,f'Efis_{t}_{s}',t+f': {l} on the navigation display',act='toggle',ts=2.3)
def dsp(p,x0):
    """display select panel"""
    X=lambda a: x0+a; B=lambda x,y,t,k,tip,w=20.,h=10.,lit=None: p.pk(X(x),y,w,h,t,'b/dsp/'+k,'Dsp_'+k,tip,lit=lit,ts=2.3)
    for x,t,k in((21,'L\nINBD','l'),(56,'LWR\nCTR','c'),(91,'R\nINBD','r')): B(x,14,t,'sel-'+k,f'Display select panel: the next page goes to {dict(l="the left inboard",c="the lower centre",r="the right inboard")[k]} display',22,13.5,('GREEN',LT('dsp-sel-'+k)))
    N=dict(eng='engine',stat='status',elec='electrical system',hyd='hydraulic system',fuel='fuel system',air='air system',door='doors',gear='landing gear',fctl='flight controls',cam='cameras',chkl='electronic checklist',comm='communications',nav='navigation display')
    for x,y,t in((21,33,'ENG'),(56,33,'STAT'),(91,33,'CAM'),(17,49,'ELEC'),(43,49,'HYD'),(69,49,'FUEL'),(95,49,'AIR'),(17,64,'DOOR'),(43,64,'GEAR'),(69,64,'FCTL'),(17,81,'CHKL'),(43,81,'COMM'),(69,81,'NAV')): k=t.lower(); B(x,y,t,k,f'{t}: {N[k]} page (press again = blank)')
    B(95,72.5,'CANC\nRCL','canc-rcl','CANC/RCL: cancels or recalls the caution messages',20,27)
def mcp():
    G=MCP_G; W=ROW_W; H=MCP_H; p=deck('mcp',MCP_TOP,MCP_TILT,W,H,8.); XM=EFIS_W+G; X=lambda t: XM+t; wy,wh=29.,15.; F=[(100,46,0),(228,46,1),(302,46,2),(376,46,3)]
    p.mod(0,0,EFIS_W,H,screws=3); p.mod(W-EFIS_W,0,EFIS_W,H,screws=3); p.mod(XM+MCP_W+G,0,DSP_W,H,screws=2); p.mod(XM,0,MCP_W,H,screws=2,holes=[(X(x),wy,w,wh) for x,w,k in F]); efis(p,0,'l'); efis(p,W-EFIS_W,'r'); dsp(p,XM+MCP_W+G)
    for x,w,k in F: p.win(X(x),wy,w,wh,'MCP',(1536,128),(k/4,0,(k+1)/4,1),1.2)
    def B(x,y,t,k,tip,lamp=None,w=17.,h=15.):
        nm='Pb_Mcp_'+k; n=t.count('\n'); p.key(X(x),y,w,h,3.2,node=nm,face=0x1C1E21,well=.7); p.text(X(x),y+(1.2 if lamp else 0),t,min(2.9,(w-2.4)/CW(t),(h-4.)/(1+1.5*n))/p.ts,WHT)
        if lamp: p.rect(X(x)-w*.32,y-h/2+1.3,w*.64,1.9,0x0A0F0B,.3); p.lamp(X(x),y-h/2+2.25,w*.6,1.7,'|','GREEN',f'ap/b/{lamp}',.5,99,'Mcp_'+k,3.27,nm)
        anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,'ap/cmd/b-'+k,'set',tip,value=1)
    def slide(x,a,b,name,prop,tip,vals=(0,1),labels=None):
        """small lever between two words above a window"""
        p.text(X(x)-6.5,9.,a,2.,al='r'); p.text(X(x)+6.5,9.,b,2.,al='l'); nd='Sw_'+name; p.rect(X(x)-4,6.6,8,4.8,0x0B0C0E,2.); p.put(join([turned([(0,.2),(1.5,.2),(1.7,5.),(1.2,6.2),(0,6.4)],14)]),X(x),9.,'switch_white',nd)
        if prop.startswith('ap/trk'): anim(nd,'translate',p.u,None,prop,table=[[0,-.0022],[1,.0022]]); ctl(nd,prop,'toggle',tip,values=[0,1],labels=labels)
        else: anim(nd,'translate',p.u,None,'ap/spd-is-mach',table=[[0,-.0022],[1,.0022]]); ctl(nd,prop,'set',tip,value=1)
    B(21,30,'A/P','cmd-a','A/P: engages the autopilot (left switch)','cmd-a'); B(459,30,'A/P','cmd-b','A/P: engages the autopilot (right switch)','cmd-b')
    for i,x in((1,21),(2,459)): p.tog(X(x),68,f'controls/fd-{i}',f'Fd{i}',None,('F/D ON','OFF'),(1,0),f'F/D: flight director {"left" if i==1 else "right"}',sz=.62,ts=1.7)
    p.text(X(50),6.,'A/T ARM',1.9); p.text(X(43),13.,'L',1.8); p.text(X(57),13.,'R',1.8); [p.tog(X(50+k*7),26,'controls/at-arm',f'AtArm{"L" if k<0 else "R"}',None,('','OFF'),(1,0),'A/T ARM '+('L' if k<0 else 'R')+': autothrottle (both switches act together)',sz=.60,ts=1.6) for k in(-1,1)]
    B(50,55,'CLB\nCON','n1','CLB CON: thrust limit climb / continuous thrust'); B(50,79,'A/T','at','A/T: engages the autothrottle','speed')
    slide(100,'IAS','MACH','IasMach','ap/cmd/b-co','IAS / MACH: changes the speed window'); p.turn(X(100),64,'ap/target-spd-kt','McpSpd','Speed selector: scroll to set, press = speed intervention in VNAV',1,[100,360],d=21,h=16,push='ap/cmd/b-spdintv',alt=dict(when='ap/spd-is-mach',prop='ap/target-mach',step=.01,range=[.4,.89]))
    for y,t,k,tp in((30,'LNAV','lnav','LNAV: lateral path of the FMC'),(54.5,'VNAV','vnav','VNAV: vertical path of the FMC'),(79,'FLCH','lvlchg','FLCH: flight level change')): B(150,y,t,k,tp,k)
    p.c.drawCircle(X(178),30,5.4,p.paint(0x15171A)); p.put(turned([(0,.2),(4.2,.2),(4.2,1.2),(0,1.6)],20),X(178),30,'lens_dark')
    nd='ApDisengageBar'; x,y=X(186),79.; p.rect(x-23,y-7,46,20,0x0A0B0D,1.5); p.rect(x-21,y+4.5,42,8,0xE0A018,.5); p.put(join([slab(42,13,2.4,6.,2.,.9),slab(42,2.,.5,3.,.5,.2,cy=5.5)]),x,y,'knob_ivory',nd); m=flat_rect(38,7.,6.05); m.UV=LIT.cell('A/P DISENGAGE','PRINT',38,7.); p.put(m,x,y,'legend_print',nd); anim(nd,'translate',p.v,None,'controls/ap-disengage-bar',factor=.0085); ctl(nd,'controls/ap-disengage-bar','toggle','A/P DISENGAGE bar: pull down = autopilots off and locked out',values=[0,1],labels=['UP','DOWN'])
    slide(228,'HDG','TRK','HdgTrk','ap/trk-fpa','HDG / TRK reference (together with V/S / FPA)',labels=['HDG','TRK']); p.sel(X(228),56,[(-90,'AUTO',0),(-58,'5',1),(-30,'10',2),(30,'15',3),(58,'20',4),(90,'25',5)],'controls/bank-limit','BankLimit','Bank angle limit (outer ring)',d=24,ts=1.5,lr=15.6,h=5.); p.turn(X(228),56,'ap/target-hdg-deg','McpHdg','Heading selector: scroll to set, press = SEL (turns to the selected heading)',1,[0,359],d=16.5,h=16,push='ap/cmd/b-hdgsel'); p.text(X(228)-24,65,'BANK\nLIMIT',1.4); p.text(X(228)+19,65,'SEL',1.6); B(228,83.5,'HOLD','hdghold','HOLD: holds the present heading or track','hdghold',h=13.)
    slide(302,'V/S','FPA','VsFpa','ap/trk-fpa','V/S / FPA reference (together with HDG / TRK)',labels=['V/S','FPA'])
    x,y=X(302),67.; p.rect(x-9.5,y-23,19,46,0x0A0B0D,3); p.put(prism(rr(20,48,3),0,2.,bev=.5,holes=[rr(12,40,2.)]),x,y,'metal_dark'); R=26.; a=np.linspace(0,2*np.pi,28*4,endpoint=False); q=R-1.*(.5-.5*np.cos(a*28)); p.put(prism(np.c_[q*np.sin(a),q*np.cos(a)],-5.2,5.2,bev=.8,smooth=50).xf(XR,(0,0,-14.)),x,y,'knob_ivory','Knob_McpVs'); anim('Knob_McpVs','rotate',p.u,p.P(x,y,-14.),{'sum':[['ap/target-vs-fpm',1.],['ap/target-fpa-deg',1000.]]},factor=-.10); ctl('Knob_McpVs','ap/target-vs-fpm','drag','Vertical speed or flight path wheel: scroll up = climb',step=100,range=[-8000,6000],alt=dict(when='ap/trk-fpa',prop='ap/target-fpa-deg',step=.1,range=[-9.9,9.9])); p.text(x-20,y-18,'DOWN',1.7); p.text(x-20,y+18,'UP',1.7); p.line([(x-20,y-13),(x-20,y+13)],LEG,.5); [p.poly([(x-20,y+k*15),(x-21.8,y+k*11.6),(x-18.2,y+k*11.6)]) for k in(-1,1)]
    B(335,83.5,'VS/FPA','vs','VS/FPA: vertical speed or flight path angle mode','vs',h=13.)
    p.text(X(376),9.,'ALTITUDE',2.); p.sel(X(376),56,[(-55,'AUTO',0),(55,'1000',1)],'b/mcp/alt-1000','AltStep','Altitude steps: AUTO (100 ft) / 1000 ft (outer ring)',d=24,ts=1.6,lr=15.6,h=5.)
    p.turn(X(376),56,'ap/target-alt-ft','McpAlt','Altitude selector: scroll to set, press = altitude intervention in VNAV',100,[0,43100],d=16.5,h=16,fac=.12,push='ap/cmd/b-altintv',alt=dict(when='b/mcp/alt-1000',prop='ap/target-alt-ft',step=1000,range=[0,43000])); B(376,83.5,'HOLD','althold','HOLD: holds the present altitude','althold',h=13.)
    B(425,56,'LOC','vorloc','LOC: captures the localiser','vorloc'); B(425,80,'APP','app','APP: captures localiser and glide slope','app'); return p
def gs_side(sd,sx,n):
    """outer glareshield: master warning and caution, datalink keys, and the small panel at its end"""
    a=25.; w,H=240.,80.; u=np.array([sd*S(a),C(a),0]); f=np.array([C(a),-sd*S(a),0]); v=f*S(MCP_TILT)+np.array([0,0,-C(MCP_TILT)]); e=MCP_TOP+np.array([0,sd*(ROW_W/2000+.002),0]); p=BP('gs_'+sx,e if sd>0 else e-u*w/1000,u,v,w,H,7.); Y=(lambda t:t) if sd>0 else (lambda t:w-t); GS[sx]=(e,e+sd*u*w*.001,f,v)
    p.poly_mod([(Y(q),y) for q,y in((0,0),(150,0),(150,H-14),(110,H),(0,H))],[(Y(5),5),(Y(5),H-5),(Y(144),6)],col=WING)
    x=Y(40); nm='Pb_Master_'+sx; p.rect(x-14,8,28,27,0x08090B,1.5); p.bezel(x,21.5,25,24,1.4,2.4); p.key(x,21.5,24.6,23.6,3.4,node=nm,well=.4,face=0x17191B)
    for dy,t,c,k in((-5.9,'WARNING','FRED','master-warning'),(5.9,'CAUTION','FAMBER','master-caution')): p.text(x,21.5+dy,t,2.4/p.ts,0x3C3B38,glow=False); p.lamp(x,21.5+dy,23.6,11.2,t,c,LT(k),.5,99,f'{k}_{sx}',3.46,nm)
    anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,'warn/ack','set','MASTER WARNING / CAUTION: press to reset',value=1)
    for i,(t,k,tp) in enumerate((('ACPT','accept','accepts the message of the controller'),('CANC','cancel','removes the message from the display'),('RJCT','reject','rejects the message of the controller'))): p.pk(Y(22+i*21) if sd>0 else Y(64-i*21),53,17,10.5,t,'b/atc/'+k,f'Atc_{k}_{sx}',f'Datalink {t}: {tp}',ts=2.4)
    # small panel at the end of the glareshield
    p.mod(min(Y(154),Y(238)),4,84,54,screws=2); p.pk(Y(170),31,12,12,'MIC','com/ptt','Mic_'+sx,'MIC: push to talk',act='momentary',ts=2.); nm='Pb_GsClock_'+sx; x=Y(195); p.text(x,17,'CLOCK',1.7); p.put(turned([(0,0),(7.8,0),(7.8,2.),(6.6,2.6),(6.6,1.4),(0,1.4)],28),x,31,'metal_dark'); p.put(turned([(0,1.2),(6.,1.2),(6.,4.6),(5.2,5.4),(0,5.6)],24),x,31,'knob_ivory',nm); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0016); ctl(nm,f'controls/chrono-{sx}','inc','CLOCK: stop watch start / stop / zero'); p.dim(Y(221),33,f'controls/light-map-{sx}','MapLt_'+sx,'MAP',tip='Map light',d=11.5,ls=1.7); return p
def build():
    main_panel()
    for sd,sx,n in SIDES: side_clock(sd,sx,n); gs_side(sd,sx,n)
    bay(); mcp()
