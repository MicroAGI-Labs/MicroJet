"""747-400 main instrument panel with mechanical standby instruments, forward aisle stand (CDUs, lower EICAS) and glareshield.  Written in the frame of lay747.py; parts that are the same as on the 777 come from main777.py."""
from lay747 import *
import main777 as M,main737 as M7,gauges as G; use(M)
from main777 import GS
SHEET=G.sheet(300,250,8.)
def keys(): M7.KEYS=[[('INIT\nREF','INITREF'),('RTE','RTE'),('DEP\nARR','DEPARR'),('ATC','ATC'),('VNAV','VNAV')],[('FIX','FIX'),('LEGS','LEGS'),('HOLD','HOLD'),('FMC\nCOMM','FMCCOMM'),('PROG','PROG')],[('MENU','MENU'),('NAV\nRAD','NAVRAD')],[('PREV\nPAGE','PREV'),('NEXT\nPAGE','NEXT')]]
BD={'sum':[['controls/baro-hpa',1.],['b/stby/baro-d',1.]]}                   # setting of the standby altimeter = that of the captain plus the difference turned in at the instrument
SALT={'sum':[['pos/alt-ind-ft',1.],['b/stby/baro-d',27.3]]}
def main_panel():
    p=deck('main',MIP_TOP,TILT,MIP_W,MIP_H,6.,ts=1.85); X=lambda x: x+MIP_W/2; hole=lambda x: (X(x),YD,204,204); y=326.
    for sd,sx,n in SIDES:
        a=[(217.5,2),(452,2),(560,47),(652,91),(699,124),(699,343),(217.5,343)]; p.poly_mod([(X(sd*x),y_) for x,y_ in a],[(X(sd*x),y_) for x,y_ in((223,8),(223,337),(692,136),(692,336),(446,8),(556,54))],holes=[hole(sd*541),hole(sd*324)])
        p.square_du(X(sd*541),YD,'DU_OL' if sd<0 else 'DU_OR'); p.square_du(X(sd*324),YD,'DU_IL' if sd<0 else 'DU_IR'); who='captain' if sd<0 else 'first officer'; p.ann(X(sd*575),y,30,10.,'GND PROX','AMBER',LT('below-gs'),'GndProx_'+sx)
        for x,k,t,pos,tp in((345,f'b/du/lwr-{sx}','LWR CRT',('EICAS\nPRI','NORM','ND'),'lower picture tube: EICAS primary / NORM / ND'),(462,f'b/du/inbd-{sx}','INBD CRT',('EICAS','NORM','PFD'),'inboard picture tube: EICAS / NORM / PFD')): x=X(sd*x); p.sel(x,y,[(-55,pos[0],0),(0,pos[1],1),(55,pos[2],2)],k,t.title().replace(' ','')+'_'+sx,f'{t} selector ({who}), {tp}',d=15,ts=1.55,lr=11.6,h=11.); p.text(x-31,y+5,t.replace(' ','\n'),1.7,al='r')
        if sd<0: p.sq(X(-262),y+3,'controls/true-mag','HdgRef','HDG REF','HDG REF: magnetic north NORM / TRUE',('NORM','WHITE','controls/true-mag',-.5,.5),('TRUE','GREEN','controls/true-mag',.5,2),labels=('NORM','TRUE'),ls=1.7,side='l')
        else: p.sel(X(272),y,[(-40,'L',0),(40,'R',2)],'b/sw/fmc','FmcSel','FMC MASTER selector: L / R',d=16,ts=1.7,lr=12.4,h=11.); p.text(X(272)-19,y+5,'FMC\nMASTER',1.6,al='r'); controls[-1].update(action='set',values=[0,2])
    # ---- standby instruments: horizon, airspeed, altimeter
    x=X(-172.); R=32.; ys=(140.,221.5,303.); hs=[G.hole(x,ys[0],R)]+G.althole(x,ys[2],R); p.mod(X(-215.5),2,109,341,holes=hs,screws=3); p.text(x,97.5,'STANDBY',1.9)
    G.horizon(p,x,ys[0],R,'Stby','b/ins/stby/pitch','b/ins/stby/roll',ils='b/stby/ils'); k='b/stby/ils'; p.sel(x+50.5,ys[0]-24,[(-40,'OFF',0),(40,'ILS',2)],k,'StbyIls','Standby horizon: ILS deviation bars OFF / ILS',d=9.5,ts=1.35,lr=9.4,h=9.); controls[-1].update(action='toggle',values=[0,2])
    nm='Knob_StbyCage'; p.knob(x+50.5,ys[0]+27,11.,'bround',nm,h=14); anim(nm,'translate',p.n,None,'controls/press/'+nm,factor=.004); ctl(nm,'b/x/stby-cage','momentary','Standby horizon: PULL TO CAGE'); p.text(x+50.5,ys[0]+16.5,'PULL TO\nCAGE',1.15)
    G.airspeed(p,x,ys[1],R,'StbyIas'); G.altimeter(p,x,ys[2],R,'StbyAlt',SALT,BD,'b/stby/baro-d','Standby altimeter setting: scroll to change it against the setting of the captain (hPa)',rng=(-60,60))
    # ---- centre: EICAS, type plate, flap limits, EIU selector
    p.mod(X(-104.5),2,209,341,holes=[hole(0)],screws=2); p.square_du(X(0),YD,'DU_UP'); p.put(slab(62,12,0,1.4,2,.5),X(66),334,'metal_dark'); m=flat_rect(56,9,1.46); m.UV=LIT.cell('747-400','PRINTW',56,9.); p.put(m,X(66),334,'legend_print')
    p.rect(X(-52),305,150,21,0x2B241C,1); p.text(X(-48),315.5,'FLAP\nLIMIT\n(IAS)',1.35,0xE6E4DA,'l',False)
    for i,(a,b) in enumerate((('1','280K'),('5','260K'),('10','240K'),('20','230K'),('25','205K'),('30','180K'))): cx=X(-28)+(i%3)*42; yy=311.+(i//3)*9.; p.text(cx,yy,a,1.8,0xE6E4DA,'l',False); p.text(cx+36,yy,b,1.8,0xE6E4DA,'r',False)
    p.sel(X(-80),326,[(-60,'L',0),(-20,'AUTO',1),(20,'C',2),(60,'R',3)],'b/x/eiu-sel','EiuSel','EIU selector: interface unit that feeds the EICAS, L / AUTO / C / R',d=14,ts=1.5,lr=11.,h=11.); p.text(X(-94.6),337.4,'EIU',1.7)
    # ---- gear, ground proximity, alternate gear and flaps, automatic brakes
    p.mod(X(106.5),2,109,341,screws=2); gx=X(161.); M.gear(p,gx-21,171.5); p.text(gx+28,98,'GND PROX',1.8)
    for i,(t,k,nm,lo) in enumerate((('G/S\nINHIBIT','controls/surv-gs-off','GpwsGs','INHB'),('FLAP\nOVRD','controls/surv-flap-off','GpwsFlap','OVRD'),('CONFIG\nGEAR OVRD','b/gpws-gear-off','GpwsGear','OVRD'),('TERR\nOVRD','controls/surv-terr-off','GpwsTerr','OVRD'))): p.sq(gx+14+(i%2)*28,117+(i//2)*28,k,nm,t,'GND PROX '+t.replace('\n',' '),(lo,'WHITE',k,.5,2),None if i else ('GND\nPROX','AMBER',LT('below-gs')),w=15.,h=11.6,ls=1.35,labels=('NORM',lo))
    p.text(gx+28,163.5,'ALTN GEAR EXTEND',1.55)
    for i,(t,k) in enumerate((('NOSE/BODY','controls/gear-gravity'),('WING','b/x/altn-gear-wing'))): p.sq(gx+14+i*28,186,k,'AltnGear'+'NW'[i],t,f'ALTN GEAR EXTEND {t}: OFF / ALTN (unlocks the gear, it falls by its own weight)',('ALTN','WHITE',k,.5,2),low=False,lid='black',up=2.2,ls=1.4,w=14.5,h=12.,labels=('OFF','ALTN'))
    p.ann(gx+28,207,30,8.6,'GEAR DOORS','AMBER',LT('gear-doors'),'GearDoors'); p.line([(gx-50,228),(gx+50,228)],LEG,.4)
    k='controls/alt-flaps-arm'; p.text(gx,234,'ALTN FLAPS',1.9); p.sq(gx-30,257,k,'AltnFlapsArm','ARM','ALTN FLAPS ARM: the flaps then follow the selector beside it, driven electrically',('ALTN','WHITE',k,.5,2),low=False,w=15,h=12.,lid='black',up=1.8,labels=('OFF','ALTN'),ls=1.6); p.sel(gx+18,258,[(-52,'RET',-1),(0,'OFF',0),(52,'EXT',1)],'controls/alt-flaps','AltnFlaps','ALTN FLAPS selector: RET / OFF / EXT (with ARM)',d=17,ts=1.7,lr=13.); p.line([(gx-50,277),(gx+50,277)],LEG,.4)
    p.text(gx-24,283.5,'AUTOBRAKES',1.9); p.sel(gx-10,315,[(-132,'RTO',0),(-95,'OFF',1),(-58,'DISARM',2),(-20,'1',3),(16,'2',4),(52,'3',5),(90,'4',6),(130,'MAX\nAUTO',7)],'b/autobrake','AutoBrake','AUTOBRAKES selector',d=21,ts=1.6,lr=15.6); p.ann(gx+35,286,28,10.,'BRAKE\nSOURCE','AMBER',LT('brake-press'),'BrakeSource')
    return p
def side_clock(sd,sx,n):
    """outer panel turned towards the pilot: clock, instrument source selectors, brightness, heaters"""
    a=44.; w,H=150.,220.; y0=126.; e=MIP_TOP+np.array([S(TILT)*y0*.001,sd*.7005,-C(TILT)*y0*.001]); u=np.array([sd*S(a),C(a),0]); f=np.array([C(a),-sd*S(a),0]); v=f*S(TILT)+np.array([0,0,-C(TILT)]); p=BP('clk_'+sx,e if sd>0 else e-u*w/1000,u,v,w,H,6.5); Y=(lambda t:t) if sd>0 else (lambda t:w-t); x,y=Y(45),50.
    p.mod(0,0,w,H,screws=3,holes=[(x,y,78,78,39)]); p.put(flat_rect(68,68,-1.),x,y,'screen_CLOCK_'+sx.upper(),'DU_CLOCK_'+sx.upper()); scr('CLOCK_'+sx.upper(),(256,256)); p.put(slab(76,76,-8,-1.6,1,0),x,y,'black_plastic')
    a_,b_=np.array(circle(39.5,48)),np.array(circle(33.6,48)); p.put(up(grid(np.stack([np.c_[a_,np.full(48,0.)],np.c_[a_,np.full(48,2.6)],np.c_[a_*.95,np.full(48,3.6)],np.c_[b_*1.02,np.full(48,2.6)],np.c_[b_,np.full(48,-1.2)]],1),cu=True)),x,y,'black_plastic'); k=f'b/clock/{sx}/'
    for i,(dx,dy,t,pr,ac,tp) in enumerate(((-35,-36,'CHR',f'controls/chrono-{sx}','inc','CHR: stop watch start / stop / zero'),(35,-36,'TIME/DATE',k+'time','inc','TIME/DATE: UTC time, UTC date, manual time, manual date'),(28,40,'-',k+'minus','inc','-: hour of the manual time back'),(40,40,'+',k+'plus','inc','+: hour of the manual time forward'))): nm=f'Pb_Clock{i}_{sx}'; p.put(turned([(0,1),(4.4,1),(4.4,5.6),(3.8,6.4),(0,6.4)],18),x+dx,y+dy,'knob_grey',nm); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,pr,ac,'Clock '+tp); p.text(x+dx,y+dy+(-8. if dy<0 else 8.2),t,1.4)
    p.sel(x-35,y+38,[(-60,'RESET',-1),(0,'HLD',0),(60,'RUN',1)],k+'et','ClockEt_'+sx,'Clock ET: elapsed time RUN / HLD / RESET (springs back)',d=9.5,ts=1.3,lr=8.6,h=9.)
    p.text(Y(118),7,'SOURCE SELECT',1.6); own,oth=(0,2) if sd<0 else (2,0); g=f'b/sw/nav-{sx}'; T=dict(d=10.5,ts=1.4,lr=8.8,h=9.)
    def src(X_,y_,t,pr,nm,tip,pos): p.sel(X_,y_,pos,pr,nm+sx,tip,**T); p.text(X_,y_-16.2,t,1.5)
    L_=lambda: [(-50,'L',0 if sd<0 else 2),(0,'C',1),(50,'R',2 if sd<0 else 0)]
    src(Y(103),30,'FLT DIR',f'b/x/src-fd-{sx}','SrcFd_','FLT DIR source selector: flight control computer L / C / R',L_()); src(Y(133),30,'NAV',g,'SrcNav_','NAV source selector: FMC L / FMC R / CDU',[(-50,'FMC\nL',0 if sd<0 else 1),(0,'FMC\nR',1 if sd<0 else 0),(50,'CDU',2)])
    src(Y(103),64,'EIU',f'b/sw/dspl-{sx}','SrcEiu_','EIU source selector: interface unit AUTO / L / C / R',[(-60,'L',1),(-20,'AUTO',0),(20,'C',2),(60,'R',3)]); src(Y(133),64,'IRS',f'b/x/src-irs-{sx}','SrcIrs_','IRS source selector: inertial reference unit L / C / R',L_()); src(Y(103),98,'AIR DATA',f'b/sw/adata-{sx}','SrcAdata_','AIR DATA source selector: air data computer L / C / R',L_())
    p.dim(Y(133),97,f'controls/wxr-bright-{sx}','WxBrt_'+sx,None,tip='WXR / TERR: brightness of the weather and terrain picture',d=11,lo=None,hi=None); p.text(Y(133),84.5,'WXR',1.5); p.line([(8,113),(w-8,113)],LEG,.4)
    for i,(t,pr,nm,tp) in enumerate((('OUTBD CRT',f'controls/pfd-brightness-{sx}','DuOut_','brightness of the outboard picture tube'),('INBD CRT',f'controls/nd-brightness-{sx}','DuIn_','brightness of the inboard picture tube'),('PANEL','controls/light-panel','PnlLt_','lettering of the main panel (both knobs act together)'),('FOOT\nHEATER',f'controls/foot-warmer-{sx}','FootHt_','air at the feet'),('SHOULDER\nHEATER',f'b/x/shoulder-heat-{sx}','ShoulderHt_','air at the shoulder'),('WINDSHIELD\nAIR',f'b/x/windshield-air-{sx}','WsAir_','air along the windshield'))): p.dim(Y(26+(i%3)*49),141+(i//3)*52,pr,nm+sx,t,tip=t.replace('\n',' ')+': '+tp,d=14,ls=1.6,hi='BRT' if i<3 else 'HIGH')
    return p
def bay():
    keys(); p=deck('bay',BAY_TOP,BAY_TILT,BAY_W,BAY_H,6.5); M7.cdu(p,3.,1.5,1); M7.cdu(p,BAY_W-149.,1.5,2); x=BAY_W/2; p.mod(x-111,1.5,222,229,screws=0,holes=[(x,104,204,204)]); p.square_du(x,104,'DU_LO'); [p.screw(x+k*106,y,2.) for k in(-1,1) for y in(5,226)]
    for dx,t,pr,nm in((-46,'UPR DSPL','controls/ewd-brightness','DuUp'),(24,'LWR DSPL','controls/sd-brightness','DuLo')): p.dim(x+dx,220.5,pr,nm,None,tip=t+' brightness',d=9.5,lo=None,hi=None,h=10.); p.text(x+dx+9.8,220.5,t,1.6,al='l')
    return p
def dsp(p,x0):
    """EICAS control panel: which page the lower unit shows"""
    X=lambda a: x0+a; N=dict(eng='engine',stat='status',elec='electrical system',hyd='hydraulic system',fuel='fuel system',air='air conditioning',door='doors',gear='landing gear'); p.text(X(56),7.5,'EICAS',2.)
    for x,y,t,k in((17,23,'ENG','eng'),(43,23,'STAT','stat'),(17,49,'ELEC','elec'),(43,49,'FUEL','fuel'),(69,49,'ECS','air'),(95,49,'HYD','hyd'),(17,75,'DRS','door'),(43,75,'GEAR','gear')): p.pk(X(x),y,22,15,t,'b/dsp/'+k,'Dsp_'+k,f'{t}: {N[k]} page on the lower unit (press again = blank)',ts=2.6)
    p.pk(X(69),23,22,15,'CANC','b/dsp/canc','Dsp_canc','CANC: next page of the caution messages, then hides them',ts=2.6); p.pk(X(95),23,22,15,'RCL','b/dsp/rcl','Dsp_rcl','RCL: shows the hidden messages again',ts=2.6)
def mcp():
    G_=MCP_G; W=ROW_W; H=MCP_H; p=deck('mcp',MCP_TOP,MCP_TILT,W,H,8.); XM=EFIS_W+G_; X=lambda t: XM+t; wy,wh=29.,15.; F=[(100,46,0),(214,46,1),(286,46,2),(358,46,3)]
    p.mod(0,0,EFIS_W,H,screws=3); p.mod(W-EFIS_W,0,EFIS_W,H,screws=3); p.mod(XM+MCP_W+G_,0,DSP_W,H,screws=2); p.mod(XM,0,MCP_W,H,screws=2,holes=[(X(x),wy,w,wh) for x,w,k in F]); M.efis(p,0,'l'); M.efis(p,W-EFIS_W,'r'); dsp(p,XM+MCP_W+G_)
    for x,w,k in F: p.win(X(x),wy,w,wh,'MCP',(1536,128),(k/4,0,(k+1)/4,1),1.2)
    def B(x,y,t,k,tip,lamp=None,w=17.,h=15.):
        nm='Pb_Mcp_'+k; n=t.count('\n'); p.key(X(x),y,w,h,3.2,node=nm,face=0x1C1E21,well=.7); p.text(X(x),y+(1.2 if lamp else 0),t,min(2.9,(w-2.4)/CW(t),(h-4.)/(1+1.5*n))/p.ts,WHT)
        if lamp: p.rect(X(x)-w*.32,y-h/2+1.3,w*.64,1.9,0x0A0F0B,.3); p.lamp(X(x),y-h/2+2.25,w*.6,1.7,'|','GREEN',f'ap/b/{lamp}',.5,99,'Mcp_'+k,3.27,nm)
        anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,'ap/cmd/b-'+k,'set',tip,value=1)
    for i,x in((1,15),(2,466)): p.tog(X(x),58,f'controls/fd-{i}',f'Fd{i}',None,('F/D ON','OFF'),(1,0),f'F/D: flight director {"left" if i==1 else "right"}',sz=.62,ts=1.7)
    p.tog(X(44),29,'controls/at-arm','AtArm',None,('A/T ARM','OFF'),(1,0),'A/T ARM: autothrottle',sz=.62,ts=1.7); B(44,61,'THR','n1','THR: thrust limit of the present phase','n1'); B(68,29,'SEL','co','SEL: speed window shows knots or Mach',w=13.,h=12.)
    p.text(X(100),9.,'IAS / MACH',2.); p.turn(X(100),57,'ap/target-spd-kt','McpSpd','Speed selector: scroll to set, press = speed intervention in VNAV',1,[100,365],d=19,h=16,push='ap/cmd/b-spdintv',alt=dict(when='ap/spd-is-mach',prop='ap/target-mach',step=.01,range=[.4,.92])); B(100,83.5,'SPD','speed','SPD: autothrottle holds the selected speed','speed',h=13.)
    for y,t,k,tp in((30,'LNAV','lnav','LNAV: lateral path of the FMC'),(54.5,'VNAV','vnav','VNAV: vertical path of the FMC'),(79,'FLCH','lvlchg','FLCH: flight level change')): B(150,y,t,k,tp,k)
    p.text(X(214),9.,'HDG',2.); p.sel(X(214),56,[(-90,'AUTO',0),(-58,'5',1),(-30,'10',2),(30,'15',3),(58,'20',4),(90,'25',5)],'controls/bank-limit','BankLimit','Bank angle limit (outer ring)',d=24,ts=1.5,lr=15.6,h=5.); p.turn(X(214),56,'ap/target-hdg-deg','McpHdg','Heading selector: scroll to set, press = SEL (turns to the selected heading)',1,[0,359],d=16.5,h=16,push='ap/cmd/b-hdgsel'); p.text(X(214)-24,65,'BANK\nLIMIT',1.4); p.text(X(214)+19,65,'SEL',1.6); B(214,83.5,'HOLD','hdghold','HOLD: holds the present heading','hdghold',h=13.)
    p.text(X(286),9.,'VERT SPD',2.); x,y=X(286),66.; p.rect(x-9.5,y-23,19,46,0x0A0B0D,3); p.put(prism(rr(20,48,3),0,2.,bev=.5,holes=[rr(12,40,2.)]),x,y,'metal_dark'); R=26.; a=np.linspace(0,2*np.pi,28*4,endpoint=False); q=R-1.*(.5-.5*np.cos(a*28)); p.put(prism(np.c_[q*np.sin(a),q*np.cos(a)],-5.2,5.2,bev=.8,smooth=50).xf(XR,(0,0,-14.)),x,y,'knob_ivory','Knob_McpVs'); anim('Knob_McpVs','rotate',p.u,p.P(x,y,-14.),'ap/target-vs-fpm',factor=-.10); ctl('Knob_McpVs','ap/target-vs-fpm','drag','Vertical speed wheel: scroll up = climb',step=100,range=[-8000,6000]); p.text(x-20,y-18,'DN',1.7); p.text(x-20,y+18,'UP',1.7); p.line([(x-20,y-13),(x-20,y+13)],LEG,.5); [p.poly([(x-20,y+k*15),(x-21.8,y+k*11.6),(x-18.2,y+k*11.6)]) for k in(-1,1)]; B(319,83.5,'V/S','vs','V/S: vertical speed mode','vs',h=13.)
    p.text(X(358),9.,'ALT',2.); p.turn(X(358),56,'ap/target-alt-ft','McpAlt','Altitude selector: scroll to set, press = altitude intervention in VNAV',100,[0,45100],d=19,h=16,fac=.12,push='ap/cmd/b-altintv'); B(358,83.5,'HOLD','althold','HOLD: holds the present altitude','althold',h=13.)
    p.text(X(424),8.,'A/P ENGAGE',2.)
    for i,(t,k) in enumerate((('L','cmd-a'),('C','cmd-b'),('R','cmd-c'))): B(402+i*22,25,'CMD',k,f'A/P ENGAGE {t} CMD: engages the autopilot',k,h=14.); p.text(X(402+i*22),36.5,t,2.)
    nd='ApDisengageBar'; x,y=X(424),50.; p.rect(x-23,y-7,46,20,0x0A0B0D,1.5); p.rect(x-21,y+4.5,42,8,0xE0A018,.5); p.put(join([slab(42,13,2.4,6.,2.,.9),slab(42,2.,.5,3.,.5,.2,cy=5.5)]),x,y,'knob_ivory',nd); m=flat_rect(38,7.,6.05); m.UV=LIT.cell('DISENGAGE','PRINT',38,7.); p.put(m,x,y,'legend_print',nd); anim(nd,'translate',p.v,None,'controls/ap-disengage-bar',factor=.0085); ctl(nd,'controls/ap-disengage-bar','toggle','A/P DISENGAGE bar: pull down = autopilots off and locked out',values=[0,1],labels=['UP','DOWN'])
    B(410,80,'LOC','vorloc','LOC: captures the localiser','vorloc'); B(438,80,'APP','app','APP: captures localiser and glide slope','app'); return p
def build():
    main_panel()
    for sd,sx,n in SIDES: side_clock(sd,sx,n); M.gs_side(sd,sx,n)
    bay(); mcp()
