"""787 main instrument panel with five wide displays, side displays, forward aisle stand (keypads, lower display) and glareshield."""
from lay787 import *
import main777 as M; use(M); ck.PAN=0x4C5054
from main777 import GS,gear
M.WING=0x242628
def main_panel():
    p=deck('main',MIP_TOP,TILT,MIP_W,MIP_H,6.,ts=1.75); X=lambda x: x+MIP_W/2
    for sd in(-1,1): xd=sd*(CEN+DUW/2+1); p.mod(min(X(sd*(CEN+.5)),X(sd*(MIP_W/2-1))),2,MIP_W/2-CEN-1.5,MIP_H-4,holes=[(X(xd),YD,DUW+1,DUH+1)],screws=0); p.wide_du(X(xd),YD,'DU_IL' if sd<0 else 'DU_IR'); [p.screw(X(sd*(CEN+k)),y,2.1) for k in(7,335) for y in(56,292)]
    # ---- strip between the inboard displays
    p.mod(X(-CEN+.5),2,2*CEN-1,MIP_H-4,holes=[(X(-56),119,100,100)],screws=3); x,y=X(-56.),119.; p.text(x,64,'STANDBY',1.8)
    p.put(flat_rect(74,74,1.6),x-3,y-3,'screen_ISFD','DU_ISFD'); scr('ISFD',(512,512)); p.put(prism(rr(98,98,4,n=5),-8,4.2,bev=1.1,holes=[rr(74.6,74.6,2,-3,3)]),x,y,'du_frame')
    for i,(l,pr,ac,tp) in enumerate((('APP','b/isfd/app','inc','approach deviation OFF / ILS'),('HP/IN','b/isfd/hpin','inc','altimeter setting in hPa / inches'),('+','b/isfd/plus','inc','brighter'),('-','b/isfd/minus','inc','dimmer'),('RST','b/isfd/rst','push','attitude reset'))):
        q=(x+42,y-38+i*12.); n=f'Pb_Isfd{i}'; p.put(slab(9.6,7.6,3.6,6.2,1.2,.5),*q,'knob_grey',n); u=LIT.cell(l,'PRINT',8.6,5.2); m=flat_rect(8.6,5.2,6.26); m.UV=u; p.put(m,*q,'legend_print',n); anim(n,'translate',-p.n,None,'controls/press/'+n,factor=.0012); ctl(n,pr,ac,'Standby instrument '+l+': '+tp)
    p.turn(x+40,y+38,'b/isfd/baro','IsfdBaro','Standby altimeter setting: scroll to set, press = STD',1,[940,1060],d=11,h=15,fac=15.,push='b/isfd/std'); anims[-1]['offset']=-15*1013.25
    gx=X(62.); gear(p,gx-6,124.); p.push(gx+31,92,10,10,None,'b/x/gear-lock-ovrd','LockOvrd','LOCK OVRD: releases the lock of the gear lever',label='LOCK\nOVRD',side='b',ls=1.4,face=0x33373B); k='controls/gear-gravity'; p.sq(gx+31,140,k,'AltnGear','ALTN\nGEAR','ALTN GEAR: NORM / DOWN (gear falls by its own weight)',('NORM','WHITE',k,-.5,.5),('DOWN','WHITE',k,.5,2),lid='black',ls=1.7,w=15.5,h=13.,labels=('NORM','DOWN')); p.ann(gx+31,166,24,9.,'GEAR\nDOORS','AMBER',LT('gear-doors'),'GearDoors')
    p.line([(X(-CEN+8),173),(X(-6),173)],LEG,.35); p.line([(X(8),184),(X(CEN-8),184)],LEG,.35); p.text(X(-56),178.5,'GND PROX',2.)
    for i,(t,k,nm) in enumerate((('G/S\nINHIBIT','controls/surv-gs-off','GpwsGs'),('FLAP\nOVRD','controls/surv-flap-off','GpwsFlap'),('GEAR\nOVRD','b/gpws-gear-off','GpwsGear'),('TERR\nOVRD','controls/surv-terr-off','GpwsTerr'))):
        px,py=X(-56-15+(i%2)*32),201+(i//2)*32; p.sq(px,py,k,nm,t,'GND PROX '+t.replace('\n',' '),(t.split('\n')[1] if i else 'INHB','WHITE',k,.5,2),None if i else ('GND\nPROX','AMBER',LT('below-gs')),w=15.5,h=12.6,ls=1.5,labels=('NORM',t.split('\n')[1]))
    p.text(gx,190,'AUTOBRAKE',2.); p.sel(gx-2,226,[(-132,'RTO',0),(-95,'OFF',1),(-58,'DISARM',2),(-20,'1',3),(16,'2',4),(52,'3',5),(90,'4',6),(130,'MAX\nAUTO',7)],'b/autobrake','AutoBrake','AUTOBRAKE selector',d=22,ts=1.7,lr=16.)
    p.rect(X(-108),249,103,43,0x1F2224,1); p.text(X(-56),254,'FLAP LIMIT (IAS)',1.8,0xE6E4DA,glow=False)
    for i,(a,b) in enumerate((('1','260K'),('5','240K'),('10','230K'),('15','220K'),('17','215K'),('18','215K'),('20','210K'),('25','190K'),('30','180K'))): cx=X(-105+(i//3)*34); yy=263.5+(i%3)*10.; p.text(cx,yy,a,1.7,0xE6E4DA,'l',False); p.text(cx+27,yy,b,1.7,0xE6E4DA,'r',False)
    p.put(slab(66,14,0,1.4,2,.5),X(62),276,'metal_dark'); m=flat_rect(60,11,1.46); m.UV=LIT.cell('787-9','PRINTW',60,8.); p.put(m,X(62),276,'legend_print'); return p
def outboard(sd,sx):
    a=OB_A; e=MIP_TOP+np.array([0,sd*(MIP_W/2000+.0006),0]); u=np.array([sd*S(a),C(a),0]); f=np.array([C(a),-sd*S(a),0]); v=f*S(TILT)+np.array([0,0,-C(TILT)]); p=BP('outb_'+sx,e if sd>0 else e-u*OB_W/1000,u,v,OB_W,MIP_H,6.,ts=1.7); Y=(lambda t:t) if sd>0 else (lambda t:OB_W-t); x=Y(3+DUW/2)
    p.poly_mod([(Y(q),y) for q,y in((1,2),(300,2),(OB_W-1,AUX_Y+4),(OB_W-1,MIP_H-2),(1,MIP_H-2))],[(Y(8),56),(Y(OB_W-8),58)],holes=[(x,YD,DUW+1,DUH+1)]); p.wide_du(x,YD,'DU_OL' if sd<0 else 'DU_OR'); return p
def aux(sd,sx):
    """narrow panel turned towards the pilot: instrument sources, screen brightness, air outlets"""
    o=[q for q in panels if q.name=='outb_'+sx][0]; y0=AUX_Y; e=o.P(OB_W if sd>0 else 0,y0,0); a=AUX_A; w,H=AUX_W,MIP_H-y0-2; u=np.array([sd*S(a),C(a),0]); f=np.array([C(a),-sd*S(a),0]); v=f*S(TILT)+np.array([0,0,-C(TILT)]); e=e+sd*u*.001; p=BP('aux_'+sx,e if sd>0 else e-u*w/1000,u,v,w,H,6.,ts=1.6); Y=(lambda t:t) if sd>0 else (lambda t:w-t); p.mod(0,0,w,H,screws=3)
    p.text(w/2,8,'INSTR SOURCE',1.8); g=f'b/sw/nav-{sx}'; ow,ot=('L','R') if sd<0 else ('R','L')
    p.sq(Y(29),30,g,'SrcNav_'+sx,'NAV',f'NAV source: FMC {ow}, FMC {ot}, CDU',('FMC '+ot,'WHITE',g,.5,1.5),('CDU','WHITE',g,1.5,3),act='set',values=(0,1,2),labels=('FMC '+ow,'FMC '+ot,'CDU'),ls=1.6,h=13.)
    for x,y,t,q,tp in((83,30,'EFIS/DSP','dspl','source of the display keys NORM / ALTN'),(29,62,'AIR DATA\nATT','adata','air data and attitude source NORM / ALTN')): g=f'b/sw/{q}-{sx}'; p.sq(Y(x),y,g,f'Src_{q}_{sx}',t,t.replace('\n','/')+': '+tp,('ALTN','WHITE',g,.5,2),labels=('NORM','ALTN'),ls=1.6,h=13.)
    nm=f'Pb_Chrono_{sx}'; p.key(Y(83),62,15.5,13,3.,node=nm,face=0x1C1E21); p.text(Y(83),62,'CHR',2.2,WHT); p.text(Y(83),49.5,'CLOCK',1.6); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,f'controls/chrono-{sx}','inc','CLOCK: stop watch start / stop / zero')
    p.line([(8,79),(w-8,79)],LEG,.4); p.text(w/2,84.5,'BRIGHTNESS',1.8)
    for i,(t,pr,nm,tp) in enumerate((('OUTBD DSPL',f'controls/pfd-brightness-{sx}','DuOut_','brightness of the outboard display'),('INBD DSPL',f'controls/nd-brightness-{sx}','DuIn_','brightness of the inboard display'),('LWR DSPL','controls/sd-brightness','DuLo_','brightness of the lower display'),('HUD','controls/hud-brightness','HudBrt_','brightness of the head-up displays'))): p.dim(Y(29+(i%2)*54),107+(i//2)*40,pr,nm+sx,t,tip=t+': '+tp,d=14,ls=1.6)
    p.line([(8,165),(w-8,165)],LEG,.4)
    for i,(t,pr,nm,tp) in enumerate((('FOOT\nHEATER',f'controls/foot-warmer-{sx}','FootHt_','air at the feet'),('SHOULDER\nHEATER',f'b/x/shoulder-heat-{sx}','ShoulderHt_','air at the shoulder'))): p.dim(Y(29+i*54),195,pr,nm+sx,t,tip=t.replace('\n',' ')+': '+tp,d=14,ls=1.6,hi='HIGH')
    p.push(Y(83),234,15,10,'HUD','controls/hud-declutter','HudDecl_'+sx,'HUD declutter: fewer symbols on the head-up displays',act='toggle',face=0x1C1E21,label='DECLUTTER',side='t',ls=1.4,capcol=WHT); k='controls/true-mag'
    if sd<0: p.sq(Y(29),234,k,'HdgRef','HDG REF','HDG REF: magnetic north NORM / TRUE',('NORM','WHITE',k,-.5,.5),('TRUE','GREEN',k,.5,2),labels=('NORM','TRUE'),ls=1.6,h=13.)
    else: p.sel(Y(29),236,[(-45,'L',0),(0,'AUTO',1),(45,'R',2)],'b/sw/fmc','FmcSel','FMC selector: L / AUTO / R',d=13,ts=1.6,lr=10.4,h=11.); p.text(Y(29),219,'FMC SEL',1.6)
    return p
def gs_side(sd,sx):
    """outer glareshield: master warning and caution, datalink keys, and the small panel at its end"""
    a=27.; w,H=236.,62.; u=np.array([sd*S(a),C(a),0]); f=np.array([C(a),-sd*S(a),0]); v=f*S(MCP_TILT)+np.array([0,0,-C(MCP_TILT)]); e=MCP_TOP+np.array([0,sd*(ROW_W/2000+.002),0]); p=BP('gs_'+sx,e if sd>0 else e-u*w/1000,u,v,w,H,7.); Y=(lambda t:t) if sd>0 else (lambda t:w-t); GS[sx]=(e,e+sd*u*w*.001,f,v)
    p.poly_mod([(Y(q),y) for q,y in((0,0),(142,0),(142,H-6),(136,H),(0,H))],[(Y(5),H-5),(Y(137),6)],col=M.WING); x=Y(24); nm='Pb_Master_'+sx; p.rect(x-14,5,28,27,0x08090B,1.5); p.bezel(x,18.5,25,24,1.4,2.4); p.key(x,18.5,24.6,23.6,3.4,node=nm,well=.4,face=0x17191B)
    for dy,t,c,k in((-5.9,'WARNING','FRED','master-warning'),(5.9,'CAUTION','FAMBER','master-caution')): p.text(x,18.5+dy,t,2.4/p.ts,0x3C3B38,glow=False); p.lamp(x,18.5+dy,23.6,11.2,t,c,LT(k),.5,99,f'{k}_{sx}',3.46,nm)
    anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,'warn/ack','set','MASTER WARNING / CAUTION: press to reset',value=1); xs=(64,88,112); p.text(Y(88),16,'ATC',1.8)
    for i,(t,k,tp) in enumerate((('ACPT','accept','accepts the message of the controller'),('CANC','cancel','removes the message from the display'),('RJCT','reject','rejects the message of the controller'))): p.pk(Y(xs[i]) if sd>0 else Y(xs[2-i]),28,19,12,t,'b/atc/'+k,f'Atc_{k}_{sx}',f'Datalink {t}: {tp}',ts=2.6)
    p.mod(min(Y(146),Y(234)),2,88,52,screws=2); p.pk(Y(163),30,13,13,'MIC','com/ptt','Mic_'+sx,'MIC: push to talk',act='momentary',ts=2.1); nm='Pb_GsClock_'+sx; x=Y(189); p.text(x,15.5,'CLOCK',1.7); p.put(turned([(0,0),(7.8,0),(7.8,2.),(6.6,2.6),(6.6,1.4),(0,1.4)],28),x,30,'metal_dark'); p.put(turned([(0,1.2),(6.,1.2),(6.,4.6),(5.2,5.4),(0,5.6)],24),x,30,'knob_ivory',nm); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0016); ctl(nm,f'controls/chrono-{sx}','inc','CLOCK: stop watch start / stop / zero'); p.dim(Y(216),32,f'controls/light-map-{sx}','MapLt_'+sx,'MAP',tip='Map light',d=11.5,ls=1.7); return p
def efb(sd,sx):
    """flight bag display in the side wall"""
    a,t=EFB_A,EFB_T; u=np.array([sd*S(a),C(a),0]); f=np.array([C(a),-sd*S(a),0]); v=f*S(t)+np.array([0,0,-C(t)]); c=EFB_C*[1,sd,1]; w,h=EFB_W,EFB_H; p=BP('efb_'+sx,c-u*w/2000-v*h/2000,u,v,w,h,4.,ts=1.7); n='12'[sd>0]; x,y=w/2,h/2-8; p.mod(0,0,w,h,screws=0,holes=[(x,y,254,194)]); p.wide_du(x,y,'EFB_'+n,(1280,960),253,193,240,180)
    k=f'b/efb/off-{sx}'; p.pk(26 if sd<0 else w-26,h-10,22,11,'PWR',k,'EfbPwr_'+sx,'Electronic flight bag: ON / OFF',act='toggle',lit=('GREEN',k,-.5,.5),labels=('ON','OFF')); p.text(w/2,h-10,'ELECTRONIC FLIGHT BAG',1.7); return p
def mfk(p,x0,n):
    """multifunction keypad: page keys of the FMC, letters, digits; keys count on mcdu/<n>/key/<KEY>"""
    W,H=112.,BAY_H-3; X=lambda x: x0+x; Y=lambda y: 1.5+y; p.mod(x0,1.5,W,H,screws=2); q='left' if n==1 else 'right'
    def k(x,y,w,h,t,key,face=0x26292D,th=2.5):
        nm=f'Mfk{n}_{key}'; p.key(X(x),Y(y),w,h,3.4,face=face,well=.5,r=1.,node=nm); L=t.split('\n'); p.text(X(x),Y(y),t,min(th,(w-1.6)/max(CW(l) for l in L),(h-1.4)/(1+1.5*(len(L)-1)))/p.ts,WHT); anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0012); ctl(nm,f'mcdu/{n}/key/{key}','push',f'Keypad ({q}): '+t.replace('\n',' '))
    R=(('INIT\nREF','INITREF'),('RTE','RTE'),('DEP\nARR','DEPARR'),('ALTN','ALTN'),('VNAV','VNAV'),('FIX','FIX'),('LEGS','LEGS'),('HOLD','HOLD'),('FMC\nCOMM','FMCCOMM'),('PROG','PROG'),('MENU','MENU'),('NAV\nRAD','NAVRAD'),('PREV\nPAGE','PREV'),('NEXT\nPAGE','NEXT'),('EXEC','EXEC'))
    for i,(t,c) in enumerate(R): k(16+(i%5)*20,18+(i//5)*14.6,18,12.6,t,c,th=2.4)
    p.rect(X(96)-8,Y(58.6)-1.7,16,3.4,0x08090A,.6); p.lamp(X(96),Y(58.6),15,2.6,'|','WHITE',LT(f'cdu-exec-{n}'),.5,99,f'MfkExec_{n}',.4)
    for t,x,c_ in(('CALL',18,'cdu-call'),('FAIL',40,'cdu-fail'),('MSG',62,'cdu-msg')): p.ann(X(x),Y(60),18,6.,t,'AMBER' if t=='FAIL' else 'WHITE',LT(f'{c_}-{n}'),f'Mfk{t}_{n}')
    for i,(t,c) in enumerate([(c,c) for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ']+[('SP','SP'),('DEL','DEL'),('/','SLASH'),('CLR','CLR')]): k(16+(i%5)*20.,77+(i//5)*17.,16.5,14.4,t,c,face=0x2E3237,th=4.8 if len(t)==1 else 2.8)
    p.line([(X(8),Y(173.5)),(X(104),Y(173.5))],LEG,.35)
    for i,(t,c) in enumerate([(c,c) for c in '1234567890']+[('.','DOT'),('+/-','PLUSMINUS')]): k(12+(i%6)*17.6,186+(i//6)*17.,15.4,14.4,t,c,face=0x2E3237,th=4.8 if len(t)==1 else 2.8)
    p.text(X(56),Y(220),'KEYPAD '+('L' if n==1 else 'R'),1.8); return p
def bay():
    p=deck('bay',BAY_TOP,BAY_TILT,BAY_W,BAY_H,6.5,ts=1.5); x=BAY_W/2; mfk(p,1.,1); mfk(p,BAY_W-113.,2); p.mod(x-172.5,1.5,345,BAY_H-3,screws=0,holes=[(x,DUH/2+3,DUW+.6,DUH+1)]); p.wide_du(x,DUH/2+3,'DU_LO'); return p
def dsp(p,x0,s):
    """display select panel of one pilot"""
    q=f'b/dsp/{s}/'; o='left' if s=='l' else 'right'; B=lambda i,j,t,k,tip,lit=None,h=13.: p.pk(x0+17+i*29,20+j*20.5,25.5,h,t,q+k if '/' not in k else k,f'Dsp_{k.split("/")[-1]}_{s}',tip,lit=lit,ts=2.5)
    p.text(x0+46,6.5,'DISPLAY SELECT',1.7); B(0,0,('L' if s=='l' else 'R')+'\nINBD','inbd',f'Display select panel: the next page goes to the {o} inboard display (press again = other half)',('GREEN',LT(f'dsp-{s}-inbd'))); B(1,0,'LWR\nCTR','lwr','Display select panel: the next page goes to the lower display (press again = other half)',('GREEN',LT(f'dsp-{s}-lwr'))); B(2,0,'EICAS','eicas','EICAS to the own inboard display')
    for i,(t,k,tp) in enumerate((('SYS','sys','system pages (press again = next page)'),('CDU','cdu','pages of the flight management computer'),('INFO','info','airport map'),('CHKL','chkl','electronic checklist'),('COMM','comm','communications'),('ND','nd','navigation display (press again = full width and back)'),('ENG','eng','secondary engine data on / off'),('CANC\nRCL','b/dsp/canc-rcl','cancels or recalls the caution messages'))): B((i%3) if i<6 else (0,2)[i-6],1+i//3,t,k,t.replace('\n','/')+': '+tp)
def mcp():
    G=MCP_G; W=ROW_W; H=MCP_H; p=deck('mcp',MCP_TOP,MCP_TILT,W,H,8.); XE=DSP_W+G; XM=XE+EFIS_W+G; X=lambda t: XM+t; wy,wh=29.,15.; F=[(100,46,0),(228,46,1),(302,46,2),(376,46,3)]
    p.mod(0,0,DSP_W,H,screws=2); p.mod(XE,0,EFIS_W,H,screws=3); p.mod(XM+MCP_W+G,0,EFIS_W,H,screws=3); p.mod(W-DSP_W,0,DSP_W,H,screws=2); p.mod(XM,0,MCP_W,H,screws=2,holes=[(X(x),wy,w,wh) for x,w,k in F]); M.efis(p,XE,'l'); M.efis(p,XM+MCP_W+G,'r'); dsp(p,0,'l'); dsp(p,W-DSP_W,'r')
    for x,w,k in F: p.win(X(x),wy,w,wh,'MCP',(1536,128),(k/4,0,(k+1)/4,1),1.2)
    def B(x,y,t,k,tip,lamp=None,w=17.,h=15.):
        nm='Pb_Mcp_'+k; n=t.count('\n'); p.key(X(x),y,w,h,3.2,node=nm,face=0x1C1E21,well=.7); p.text(X(x),y+(1.2 if lamp else 0),t,min(2.9,(w-2.4)/CW(t),(h-4.)/(1+1.5*n))/p.ts,WHT)
        if lamp: p.rect(X(x)-w*.32,y-h/2+1.3,w*.64,1.9,0x0A0F0B,.3); p.lamp(X(x),y-h/2+2.25,w*.6,1.7,'|','GREEN',f'ap/b/{lamp}',.5,99,'Mcp_'+k,3.27,nm)
        anim(nm,'translate',-p.n,None,'controls/press/'+nm,factor=.0014); ctl(nm,'ap/cmd/b-'+k,'set',tip,value=1)
    def slide(x,a,b,name,prop,tip,labels=None):
        """small lever between two words above a window"""
        p.text(X(x)-6.5,9.,a,2.,al='r'); p.text(X(x)+6.5,9.,b,2.,al='l'); nd='Sw_'+name; p.rect(X(x)-4,6.6,8,4.8,0x0B0C0E,2.); p.put(turned([(0,.2),(1.5,.2),(1.7,5.),(1.2,6.2),(0,6.4)],14),X(x),9.,'switch_white',nd); q=prop if prop.startswith('ap/trk') else 'ap/spd-is-mach'; anim(nd,'translate',p.u,None,q,table=[[0,-.0022],[1,.0022]])
        if q==prop: ctl(nd,prop,'toggle',tip,values=[0,1],labels=labels)
        else: ctl(nd,prop,'set',tip,value=1)
    B(21,30,'A/P','cmd-a','A/P: engages the autopilot (left switch)','cmd-a'); B(459,30,'A/P','cmd-b','A/P: engages the autopilot (right switch)','cmd-b')
    for i,x in((1,21),(2,459)): p.tog(X(x),68,f'controls/fd-{i}',f'Fd{i}',None,('F/D ON','OFF'),(1,0),f'F/D: flight director {"left" if i==1 else "right"}',sz=.62,ts=1.7)
    p.text(X(50),6.,'A/T ARM',1.9); p.text(X(43),13.,'L',1.8); p.text(X(57),13.,'R',1.8); [p.tog(X(50+k*7),26,'controls/at-arm',f'AtArm{"L" if k<0 else "R"}',None,('','OFF'),(1,0),'A/T ARM '+('L' if k<0 else 'R')+': autothrottle (both switches act together)',sz=.60,ts=1.6) for k in(-1,1)]
    B(50,55,'CLB\nCON','n1','CLB CON: thrust limit climb / continuous thrust'); B(50,79,'A/T','at','A/T: engages the autothrottle','speed')
    slide(100,'IAS','MACH','IasMach','ap/cmd/b-co','IAS / MACH: changes the speed window'); p.turn(X(100),64,'ap/target-spd-kt','McpSpd','Speed selector: scroll to set, press = speed intervention in VNAV',1,[100,350],d=21,h=16,push='ap/cmd/b-spdintv',alt=dict(when='ap/spd-is-mach',prop='ap/target-mach',step=.01,range=[.4,.90]))
    for y,t,k,tp in((30,'LNAV','lnav','LNAV: lateral path of the FMC'),(54.5,'VNAV','vnav','VNAV: vertical path of the FMC'),(79,'FLCH','lvlchg','FLCH: flight level change')): B(150,y,t,k,tp,k)
    p.c.drawCircle(X(178),30,5.4,p.paint(0x15171A)); p.put(turned([(0,.2),(4.2,.2),(4.2,1.2),(0,1.6)],20),X(178),30,'lens_dark')
    nd='ApDisengageBar'; x,y=X(186),79.; p.rect(x-23,y-7,46,20,0x0A0B0D,1.5); p.rect(x-21,y+4.5,42,8,0xE0A018,.5); p.put(join([slab(42,13,2.4,6.,2.,.9),slab(42,2.,.5,3.,.5,.2,cy=5.5)]),x,y,'knob_grey',nd); m=flat_rect(38,7.,6.05); m.UV=LIT.cell('A/P DISENGAGE','PRINT',38,7.); p.put(m,x,y,'legend_print',nd); anim(nd,'translate',p.v,None,'controls/ap-disengage-bar',factor=.0085); ctl(nd,'controls/ap-disengage-bar','toggle','A/P DISENGAGE bar: pull down = autopilots off and locked out',values=[0,1],labels=['UP','DOWN'])
    slide(228,'HDG','TRK','HdgTrk','ap/trk-fpa','HDG / TRK reference (together with V/S / FPA)',labels=['HDG','TRK']); p.sel(X(228),56,[(-90,'AUTO',0),(-58,'5',1),(-30,'10',2),(30,'15',3),(58,'20',4),(90,'25',5)],'controls/bank-limit','BankLimit','Bank angle limit (outer ring)',d=24,ts=1.5,lr=15.6,h=5.); p.turn(X(228),56,'ap/target-hdg-deg','McpHdg','Heading selector: scroll to set, press = SEL (turns to the selected heading)',1,[0,359],d=16.5,h=16,push='ap/cmd/b-hdgsel'); p.text(X(228)-24,65,'BANK\nLIMIT',1.4); p.text(X(228)+19,65,'SEL',1.6); B(228,83.5,'HOLD','hdghold','HOLD: holds the present heading or track','hdghold',h=13.)
    slide(302,'V/S','FPA','VsFpa','ap/trk-fpa','V/S / FPA reference (together with HDG / TRK)',labels=['V/S','FPA'])
    x,y=X(302),67.; p.rect(x-9.5,y-23,19,46,0x0A0B0D,3); p.put(prism(rr(20,48,3),0,2.,bev=.5,holes=[rr(12,40,2.)]),x,y,'metal_dark'); R=26.; a=np.linspace(0,2*np.pi,28*4,endpoint=False); q=R-1.*(.5-.5*np.cos(a*28)); p.put(prism(np.c_[q*np.sin(a),q*np.cos(a)],-5.2,5.2,bev=.8,smooth=50).xf(XR,(0,0,-14.)),x,y,'knob_grey','Knob_McpVs'); anim('Knob_McpVs','rotate',p.u,p.P(x,y,-14.),{'sum':[['ap/target-vs-fpm',1.],['ap/target-fpa-deg',1000.]]},factor=-.10); ctl('Knob_McpVs','ap/target-vs-fpm','drag','Vertical speed or flight path wheel: scroll up = climb',step=100,range=[-8000,6000],alt=dict(when='ap/trk-fpa',prop='ap/target-fpa-deg',step=.1,range=[-9.9,9.9])); p.text(x-20,y-18,'DOWN',1.7); p.text(x-20,y+18,'UP',1.7); p.line([(x-20,y-13),(x-20,y+13)],LEG,.5); [p.poly([(x-20,y+k*15),(x-21.8,y+k*11.6),(x-18.2,y+k*11.6)]) for k in(-1,1)]
    B(335,83.5,'VS/FPA','vs','VS/FPA: vertical speed or flight path angle mode','vs',h=13.)
    p.text(X(376),9.,'ALTITUDE',2.); p.sel(X(376),56,[(-55,'AUTO',0),(55,'1000',1)],'b/mcp/alt-1000','AltStep','Altitude steps: AUTO (100 ft) / 1000 ft (outer ring)',d=24,ts=1.6,lr=15.6,h=5.)
    p.turn(X(376),56,'ap/target-alt-ft','McpAlt','Altitude selector: scroll to set, press = altitude intervention in VNAV',100,[0,43100],d=16.5,h=16,fac=.12,push='ap/cmd/b-altintv',alt=dict(when='b/mcp/alt-1000',prop='ap/target-alt-ft',step=1000,range=[0,43000])); B(376,83.5,'HOLD','althold','HOLD: holds the present altitude','althold',h=13.)
    B(425,56,'LOC/FAC','vorloc','LOC/FAC: captures the localiser or the final approach course','vorloc'); B(425,80,'APP','app','APP: captures localiser and glide slope','app'); return p
def build():
    main_panel()
    for sd,sx,n in SIDES: outboard(sd,sx); aux(sd,sx); efb(sd,sx); gs_side(sd,sx)
    bay(); mcp()
