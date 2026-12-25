"""Overhead panel.  Art 'up' is towards the tail, as read by a pilot looking up."""
from ck import *
from layout import *
import fuselage as fu
W,H=840.,812.
OFF=lambda pr: ('b','OFF','WHITE',pr,.5,2)
FLT=lambda pr: ('t','FAULT','AMBER',pr,.5,2)
def build():
    p=Panel('overhead',OVH_O,(0,1,0),OVH_V,W,H,6.,rough=.52,ts=1.12); p.ts=1.22; p.c.clear(skia.Color(*rgb(0x262C32)))
    M=[]                                                                    # modules (x,y,w,h)
    cL=[(6,6,150,60),(6,70,150,66),(6,140,150,92),(6,236,150,124),(6,364,150,92),(6,460,150,92),(6,556,150,110),(6,670,150,136)]
    cR=[(684,y,w,h) for _,y,w,h in cL]
    cC=[(162,6,516,86),(162,96,516,74),(162,174,516,108),(162,286,516,132),(162,422,516,104),(162,530,254,76),(420,530,258,76),(162,610,516,92),(162,706,254,100),(420,706,258,100)]
    for q in cL+cR+cC: p.rect(*q,PAN,2.); 
    def K(x,y,l,top='',bot='',pr=None,lit=(),**k): return p.korry(x,y,l,top,bot,w=k.pop('w',15),h=k.pop('h',15),prop=pr,lit=lit,**k)
    O=lambda n: f'controls/ovhd/{n}'
    # ------------------------------------------------------------------ centre column
    x0,y0=162,6; p.text(x0+16,y0+9,'FIRE',3.6)
    for n,cx,pr in(('ENG 1',x0+108,'eng-1'),('APU',x0+258,'apu'),('ENG 2',x0+408,'eng-2')):
        nm='Pb_Fire_'+n.replace(' ',''); p.frame(cx-64,y0+10,128,70,n,th=3.2); p.bezel(cx,y0+44,31,25,2.,3.,mat='guard_red'); p.key(cx,y0+44,30,24,4.,node=nm,face=0x5A1512,well=.6); p.text(cx,y0+41,n,3.4,0xF0E4DC,glow=False); p.text(cx,y0+48,'PUSH',2.8,0xF0E4DC,glow=False); f=f'{"eng/"+n[-1] if n!="APU" else "sys/apu"}/fire'
        p.lit(cx,y0+44,28,22,f'{n}\nFIRE','RED',f,.5,2,nm,4.1,parent=nm); anim(nm,'translate',-p.n,None,O('fire-'+pr),factor=.004); ctl(nm,O('fire-'+pr),'toggle',f'{n} FIRE push-button (guarded)'); p.guard(cx,y0+44,41,35,'red')
        for i,xx in enumerate((cx-42,cx+42) if n!='APU' else (cx-42,cx+42)): 
            if n=='APU' and i==1: K(xx,y0+48,'FIRE TEST','','',O('fire-test'),name='Pb_FireTest',ls=2.1,act='momentary'); continue
            K(xx,y0+48,f'AGENT {i+1}' if n!='APU' else 'AGENT','SQUIB','DISCH',O(f'agent-{pr}-{i+1}'),[('t','SQUIB','WHITE',{'sum':[[O('fire-'+pr),1.],['sys/fire/test',1.]]},.5,9),('b','DISCH','AMBER',{'sum':[[O(f'agent-{pr}-{i+1}'),1.],['sys/fire/test',1.]]},.5,9)],name=f'Pb_Agent_{pr}_{i+1}',ls=2.1)
    x0,y0=162,96; p.text(x0+14,y0+9,'HYD',3.6)
    for s,cx,l in((-1,x0+130,'GREEN'),(1,x0+386,'YELLOW')):
        c=l[0].lower(); p.frame(cx-122,y0+12,244,56,l+' SYSTEM' ,th=2.8,col=LEG); p.line([(cx-82,y0+46),(cx+82,y0+46)],GRN,.7)
        for i,dx in enumerate((-88,-44)): e=1 if s<0 else 2; K(cx+dx if s<0 else cx+(44,88)[i],y0+46,f'ENG {i+1}\nPUMP','FAULT','OFF',O(f'hyd-{c}-eng{i+1}-off'),[OFF(O(f'hyd-{c}-eng{i+1}-off')),FLT(f'sys/hyd/{c}-eng{i+1}-fault')],name=f'Pb_Hyd_{c}_eng{i+1}',ls=2.)
        K(cx+s*4,y0+46,'SUPPLY','','OFF',O(f'hyd-{c}-supply-off'),[OFF(O(f'hyd-{c}-supply-off'))],name=f'Pb_Hyd_{c}_supply',ls=2.,guard='red')
        for i,dx in enumerate((52,92)): K(cx+dx if s<0 else cx-dx,y0+46,('ELEC PUMP','ELEC\nAUTO')[i],'ON' if i==0 else 'FAULT','' if i==0 else 'OFF',(O(f'hyd-{c}-elec-on') if i==0 else O(f'hyd-{c}-elec-off')),[('t','ON','BLUE',O(f'hyd-{c}-elec-on'),.5,2)] if i==0 else [OFF(O(f'hyd-{c}-elec-off')),FLT(f'sys/hyd/{c}-elec-fault')],name=f'Pb_Hyd_{c}_elec{i}',ls=2.)
    x0,y0=162,174; p.text(x0+16,y0+9,'FUEL',3.6)
    for e,cx in((1,x0+70),(2,x0+446)): p.circ(cx,y0+17,6,GRN,.7); p.text(cx,y0+17,str(e),4.4,GRN); p.line([(cx,y0+23),(cx,y0+43.5)],GRN,.7); p.line([(cx,y0+48.5),(cx,y0+88)],GRN,.7)
    p.line([(x0+76,y0+30),(x0+440,y0+30)],GRN,.7); p.line([(x0+70,y0+57),(x0+446,y0+57)],GRN,.7); p.line([(x0+258,y0+30),(x0+258,y0+43.5)],GRN,.7); p.line([(x0+258,y0+48.5),(x0+258,y0+57)],GRN,.7)
    for i,a in enumerate('AB'): K(x0+238+i*40,y0+30,None,'OPEN','ON',O(f'xfeed-{a.lower()}') if i else 'controls/fuel-xfeed',[('b','ON','WHITE',O(f'xfeed-{a.lower()}') if i else 'controls/fuel-xfeed',.5,2),('t','OPEN','GREEN',O(f'xfeed-{a.lower()}') if i else 'controls/fuel-xfeed',.5,2)],name='Pb_Xfeed'+a,bar=False); p.text(x0+238+i*40,y0+18,a,2.6)
    p.text(x0+258,y0+11,'CROSSFEED',2.6)
    for t,cx,items in(('L TK',x0+70,(('MAIN',-24,'l-main'),('STBY',24,'l-stby'))),('R TK',x0+446,(('MAIN',-24,'r-main'),('STBY',24,'r-stby')))):
        p.frame(cx-52,y0+46,104,56,t+' PUMPS',th=2.6)
        for l,dx,k in items: K(cx+dx,y0+78,l,'FAULT','OFF',O(f'fuel-{k}-off'),[OFF(O(f'fuel-{k}-off')),FLT(f'sys/fuel/{k}-fault')],name=f'Pb_Fuel_{k}',ls=2.4)
    p.frame(x0+170,y0+46,176,56,'CTR TK',th=2.6)
    for l,dx,k in(('L PUMP',-62,'ctr-l'),('FEED',0,'ctr-feed-man'),('R PUMP',62,'ctr-r')): K(x0+258+dx,y0+78,l,'FAULT' if dx else 'AUTO','OFF' if dx else 'MAN',O(f'fuel-{k}-off' if dx else 'fuel-'+k),[('b','OFF' if dx else 'MAN','WHITE',O(f'fuel-{k}-off' if dx else 'fuel-'+k),.5,2)]+([FLT(f'sys/fuel/{k}-fault')] if dx else []),name=f'Pb_Fuel_{k}',ls=2.4)
    for l,cx,k in(('L TK XFR',x0+146,'xfr-l'),('R TK XFR',x0+370,'xfr-r')): K(cx,y0+78,l,'FWD' if 0 else '','ON',O('fuel-'+k),[('b','ON','WHITE',O('fuel-'+k),.5,2)],name=f'Pb_Fuel_{k}',ls=1.9)
    # ELEC
    x0,y0=162,286; p.text(x0+16,y0+9,'ELEC',3.6)
    for i,(l,k) in enumerate((('BAT 1','bat-1'),('BAT EMER 1','bat-e1'),('BAT EMER 2','bat-e2'),('BAT 2','bat-2'))): xx=x0+58+i*34; K(xx,y0+30,l,'FAULT','OFF',O(k+'-off'),[OFF(O(k+'-off')),FLT(f'sys/elec/{k}-fault')],name='Pb_'+k,ls=1.8)
    for i,(l,k,b) in enumerate((('SIDE 1&2\nISOL','side-isol','ISOL'),('BUS TIE','bus-tie-off','OFF'),('ELMU','elmu-off','OFF'),('PAX SYS','pax-sys-off','OFF'),('GALLEY','galley-off','OFF'),('COM-\nMERCIAL 1','comm1-off','OFF'),('COM-\nMERCIAL 2','comm2-off','OFF'),('EMER\nCOOL','emer-cool','ON'))): xx=x0+208+i*38.5; K(xx,y0+30,l,'',b,O(k),[('b',b,'WHITE',O(k),.5,2)],name='Pb_El_'+k,ls=1.8)
    yb=y0+50
    for i,b in enumerate(('AC 1A','AC 1B','AC 2B','AC 2A')): xx=x0+76+i*121; p.rect(xx-20,yb-3.2,40,6.6,PAN_D,1); p.rect(xx-20,yb-3.2,40,6.6,GRN,1,.6,True); p.text(xx,yb,b+' BUS',2.6); p.line([(xx,yb+3.5),(xx,yb+42)],GRN,.7)
    p.line([(x0+76+20,yb),(x0+76+121-20,yb)],GRN,.7); p.line([(x0+76+262,yb),(x0+76+343,yb)],GRN,.7); p.line([(x0+76+141,yb),(x0+76+222,yb)],GRN,.7); p.line([(x0+258,yb),(x0+258,yb+17)],GRN,.7)
    for i,(d,g) in enumerate((('1A','1a'),('1B','1b'),('2B','2b'),('2A','2a'))):
        xx=x0+76+i*121; K(xx-(14 if i<2 else -14),yb+21,'GEN '+d,'FAULT','OFF',O(f'gen-{g}-off'),[OFF(O(f'gen-{g}-off')),('t','FAULT','AMBER',f'sys/elec/gen-{g}-lamp',.5,2)],name='Pb_Gen'+d,ls=1.9,lab_dy=-10.2); K(xx-(14 if i<2 else -14),yb+59,'DRIVE '+d,'FAULT','DISC',O(f'drive-{g}-disc'),[('b','DISC','WHITE',O(f'drive-{g}-disc'),.5,2),('t','FAULT','AMBER',f'sys/elec/drive-{g}-fault',.5,2)],name='Pb_Drive'+d,ls=1.9,guard='red')
        if i in(0,3): K(xx+(24 if i==0 else -24),yb+21,f'EXT {1 if i==0 else 2}','AVAIL','AUTO','controls/ext-power',[('t','AVAIL','GREEN','sys/elec/ext-avail',.5,2),('b','ON','BLUE','sys/elec/ext',.5,2)],name=f'Pb_Ext{1 if i==0 else 2}',ls=1.9,lab_dy=-10.2)
    K(x0+258,yb+32,'APU GEN','FAULT','OFF',O('apu-gen-off'),[OFF(O('apu-gen-off')),FLT('sys/elec/apu-gen-fault')],name='Pb_ApuGen',ls=2.2); 
    # AIR
    x0,y0=162,422; p.text(x0+12,y0+9,'AIR',3.6); p.line([(x0+62,y0+34),(x0+454,y0+34)],GRN,.7); p.line([(x0+90,y0+84),(x0+426,y0+84)],GRN,.7)
    for l,cx,k in(('PACK 1',x0+62,'pack-1'),('PACK 2',x0+454,'pack-2')): K(cx,y0+34,l,'FAULT','OFF',O(k+'-off'),[OFF(O(k+'-off')),FLT(f'sys/cond/{k}-fault')],name='Pb_'+k,ls=2.4); p.line([(cx+(28 if cx<400 else -28),y0+42),(cx+(28 if cx<400 else -28),y0+69)],GRN,.7)
    p.rotary(x0+124,y0+36,15,[(-60,'MAN',0),(-20,'LO',1),(20,'NORM',2),(60,'HI',3)],O('air-flow'),'Knob_AirFlow',ts=2.,lr=13,title='AIR FLOW',titledy=20,tip='AIR FLOW selector')
    for l,cx,k in(('COCKPIT',x0+206,'temp-ckpt'),('CABIN',x0+310,'temp-cabin')): p.arc(cx,y0+37,11.4,-60,60,LEG,.6); p.text(cx-13,y0+42,'COLD',1.9,al='r'); p.text(cx+13,y0+42,'HOT',1.9,al='l'); p.text(cx,y0+18,l,2.4); p.knob(cx,y0+37,15,'cream','Knob_'+k); anim('Knob_'+k,'rotate',-p.n,p.P(cx,y0+37),O(k),table=[[-1,-60.],[1,60.]]); ctl('Knob_'+k,O(k),'drag',l+' temperature',range=[-1,1],step=.05)
    for l,cx,k in(('HOT AIR 1',x0+364,'hot-air-1'),('HOT AIR 2',x0+404,'hot-air-2')): K(cx,y0+34,l,'FAULT','OFF',O(k+'-off'),[OFF(O(k+'-off')),FLT(f'sys/cond/{k}-fault')],name='Pb_'+k,ls=1.9)
    for l,cx,k,e in(('ENG 1 BLEED',x0+90,'bleed-1',1),('ENG 2 BLEED',x0+426,'bleed-2',2)): K(cx,y0+84,l,'FAULT','OFF',O(k+'-off'),[OFF(O(k+'-off')),('t','FAULT','AMBER',f'eng/{e}/bleed-fault',.5,2)],name='Pb_'+k,ls=2.1)
    p.rotary(x0+258,y0+82,17,[(-50,'CLOSE',0),(0,'AUTO',1),(50,'OPEN',2)],O('xbleed'),'Knob_Xbleed',ts=2.1,lr=14.5,title='X BLEED',titledy=20.5,tip='X BLEED selector')
    K(x0+178,y0+84,'APU BLEED','FAULT','ON','controls/apu-bleed',[('b','ON','BLUE','controls/apu-bleed',.5,2),FLT('sys/bleed/apu-fault')],name='Pb_ApuBleed',ls=2.1); K(x0+340,y0+84,'RAM AIR','','ON',O('ram-air'),[('b','ON','WHITE',O('ram-air'),.5,2)],name='Pb_RamAir',ls=2.1,guard='red'); K(x0+486,y0+84,'W/S\nDEFOG','','OFF',O('defog-off'),[OFF(O('defog-off'))],name='Pb_Defog',ls=1.9); K(x0+30,y0+84,'CAB FANS','','OFF',O('cab-fans-off'),[OFF(O('cab-fans-off'))],name='Pb_CabFans',ls=1.9)
    # ANTI ICE / CABIN PRESS
    x0,y0=162,530; p.text(x0+20,y0+9,'ANTI ICE',3.); 
    for i,(l,k,pr) in enumerate((('WING','wing','controls/anti-ice-wing'),('ENG 1','eng1','controls/anti-ice-eng'),('ENG 2','eng2','controls/anti-ice-eng2'),('PROBE & WINDOW\nHEAT','probe',O('probe-heat')))): K(x0+44+i*56,y0+46,l,'FAULT','ON',pr,[('b','ON','BLUE',pr,.5,2),FLT(f'sys/ice/{k}-fault')],name='Pb_Ai_'+k,ls=2.2)
    x0=420; p.text(x0+27,y0+9,'CABIN PRESS',3.)
    for i,(l,k) in enumerate((('CABIN ALT TRGT','cab-alt'),('CABIN V/S TRGT','cab-vs'))): cx=x0+32+i*86; p.knob(cx,y0+48,15,'flute','Knob_'+k,h=12); p.arc(cx,y0+48,12,-120,120,LEG,.5); p.text(cx,y0+30,l,1.9); anim('Knob_'+k,'rotate',-p.n,p.P(cx,y0+48),O(k),factor=120.); ctl('Knob_'+k,O(k),'drag',l,range=[-1,1],step=.05); K(cx+34,y0+48,'MODE','','MAN',O(k+'-man'),[('b','MAN','WHITE',O(k+'-man'),.5,2)],name='Pb_'+k+'_man',ls=2.)
    K(x0+212,y0+48,'DITCHING','','ON',O('ditching'),[('b','ON','WHITE',O('ditching'),.5,2)],name='Pb_Ditching',ls=2.2,guard='black')
    # EXT LT
    x0,y0=162,610; p.text(x0+20,y0+9,'EXT LT',3.6); p.rect(x0+4,y0+14,W and 508,74,LEG,2,.4,True)
    E=(('STROBE','strobe',('ON','AUTO','OFF'),(1,.5,0)),('BEACON','beacon',('ON','OFF'),(1,0)),('NAV','nav',('ON','OFF'),(1,0)),('LOGO','logo',('ON','OFF'),(1,0)),('WING','wing',('ON','OFF'),(1,0)),('RWY TURN\nOFF','turnoff',('ON','OFF'),(1,0)),('LAND','landing',('ON','OFF'),(1,0)),('NOSE','taxi',('T.O','TAXI','OFF'),(1,.5,0)))
    for i,(l,k,ps,vs) in enumerate(E): p.toggle(x0+36+i*62,y0+56,'controls/light-'+k,'Sw_Lt_'+k,l,ps,vs,tip=l.replace('\n',' ')+' lights',ls=2.7,ts=2.2,sz=1.25)
    # APU + wipers / INT LT + SIGNS
    x0,y0=162,706; p.text(x0+14,y0+9,'APU',3.4); K(x0+44,y0+48,'MASTER SW','FAULT','ON','controls/apu-master',[('b','ON','BLUE','controls/apu-master',.5,2),FLT('sys/apu/fault')],name='Pb_ApuMaster',ls=2.4,w=17,h=17); K(x0+44,y0+82,'START','AVAIL','ON','controls/apu-start',[('t','AVAIL','GREEN','sys/apu/running',.5,2),('b','ON','BLUE','controls/apu-start',.5,2)],name='Pb_ApuStart',ls=2.4,w=17,h=17)
    p.frame(x0+82,y0+12,166,82,'INT LT',th=2.8); p.toggle(x0+106,y0+56,'controls/light-dome','Sw_Dome','DOME',('BRT','DIM','OFF'),(1,.4,0),tip='Dome light',ts=2.,sz=1.15); p.toggle(x0+156,y0+56,'controls/light-stby-compass','Sw_StbyComp','STBY COMPASS\nICE IND',('ON','OFF'),(1,0),tip='Standby compass light',ls=1.9,ts=2.,sz=1.15); p.toggle(x0+208,y0+56,'controls/ann-light','Sw_AnnLt','ANN LT',('TEST','BRT','DIM'),(2,0,1),tip='Annunciator lights',ts=2.,sz=1.15)
    x0=420; p.frame(x0+6,y0+12,246,82,'SIGNS',th=2.8); p.toggle(x0+34,y0+56,'controls/seat-belts','Sw_SeatBelts','SEAT BELTS',('ON','AUTO','OFF'),(1,.5,0),tip='SEAT BELTS sign',ts=2.,sz=1.15); p.toggle(x0+92,y0+56,'controls/no-mobile','Sw_NoMobile','NO MOBILE',('ON','AUTO','OFF'),(1,.5,0),tip='NO MOBILE sign',ts=2.,sz=1.15); p.toggle(x0+150,y0+56,'controls/emer-exit-lt','Sw_EmerExit','EMER EXIT LT',('ON','ARM','OFF'),(1,0,-1),tip='Emergency exit lights',ts=2.,sz=1.15); K(x0+214,y0+60,'EMER EXIT\nLT','','OFF',None,[('b','OFF','WHITE','controls/emer-exit-lt',-2,-.5)],name='Lt_EmerExit',ls=2.)
    # ------------------------------------------------------------------ left / right columns
    RST=('PRIM','SEC','FCDC','ADR','IR','FMS','CDS','AESS','ATC','RMP','LGERS','BRK','SFCC','CIDS','AFS','OIS','FWS','BMC')
    for sd,x0 in((-1,6.),(1,684.)):
        L=sd<0; X=lambda i,n=4,w=150: x0+w*(i+.5)/n
        y0=6; p.text(x0+75,y0+7,'RESET',2.6)
        for r in range(2):
            for i in range(9): bx,by=x0+13+i*15.5,y0+21+r*21; rn=RST[r*9+i]; rp=O(f'rst-{rn.lower()}-{1 if L else 2}'); nm=f'Pb_Rst_{rn}_{1 if L else 2}'; p.put(turned([(0,0),(4.6,0),(4.6,1),(3.4,1.3),(0,1.3)],18),bx,by,'metal_dark'); p.put(turned([(0,.2),(2.2,.2),(2.2,2.2),(3.2,2.4),(3.2,6.),(2.6,6.8),(0,6.8)],18),bx,by,'black_plastic',nm); p.put(turned([(0,.1),(2.3,.1),(2.3,1.9),(0,1.9)],14),bx,by,'white_paint',nm); anim(nm,'translate',p.n,None,rp,factor=.0045); ctl(nm,rp,'toggle',f'{rn} {1 if L else 2} reset: pull = off, push = restart'); p.text(bx,by+9.4,('PRIM','SEC','FCDC','ADR','IR','FMS','CDS','AESS','ATC','RMP','LGERS','BRK','SFCC','CIDS','AFS','OIS','FWS','BMC')[r*9+i],1.5)
        y0=70; s='l' if L else 'r'; p.text(x0+75,y0+7,'CAPT ESPP' if L else 'F/O ESPP',2.4); p.key(x0+75,y0+37,110,42,1.6,face=0x20262B,r=3); 
        for i in range(12): p.put(turned([(0,1.6),(3.1,1.6),(3.1,3.6),(0,3.6)],16),x0+30+(i%6)*18,y0+28+(i//6)*18,'knob_grey')
        if L:
            y0=140; p.text(x0+75,y0+7,'ADIRS',2.8)
            for i,l in enumerate(('1','3','2')): cx=x0+27+i*48; p.rotary(cx,y0+39,14,[(-50,'OFF',0),(0,'NAV',1),(50,'ATT',2)],f'controls/ir-{l}',f'Knob_IR{l}',ts=1.9,lr=12,tip=f'IR {l} mode selector'); p.text(cx,y0+17,f'IR {l}',2.2); K(cx,y0+74,f'ADR {l}','FAULT','OFF',O(f'adr-{l}-off'),[OFF(O(f'adr-{l}-off')),('t','FAULT','AMBER',f'sys/adr-{l}-lamp',.5,2)],name=f'Pb_ADR{l}',ls=2.)
        else:
            y0=140; p.text(x0+40,y0+7,'CVR',2.6); p.text(x0+110,y0+7,'SURV',2.6); K(x0+24,y0+30,'CVR TEST','','',O('cvr-test'),name='Pb_CvrTest',ls=1.9,act='momentary'); K(x0+58,y0+30,'CVR\nERASE','','',O('cvr-erase'),name='Pb_CvrErase',ls=1.9,act='momentary'); K(x0+100,y0+30,'TERR SYS','FAULT','OFF',O('terr-off'),[OFF(O('terr-off')),FLT('sys/surv/terr-fault')],name='Pb_OvTerr',ls=1.9); K(x0+130,y0+30,'TCAS','FAULT','OFF',O('tcas-off'),[OFF(O('tcas-off')),FLT('sys/surv/tcas-fault')],name='Pb_OvTcas',ls=1.9); p.text(x0+75,y0+53,'GND HYD',2.4); 
            for i,l in enumerate(('G ELEC','Y ELEC','LG DOOR')): K(x0+30+i*45,y0+76,l,'','ON',O('gnd-hyd-'+l[0].lower()+str(i)),[('b','ON','BLUE',O('gnd-hyd-'+l[0].lower()+str(i)),.5,2)],name=f'Pb_GndHyd{i}',ls=1.9)
        y0=236; p.text(x0+75,y0+7,'F/CTL',2.8); q=(('PRIM 1','SEC 1'),('PRIM 3','SEC 3')) if L else (('PRIM 2','SEC 2'),)
        for r,row in enumerate(q):
            for i,l in enumerate(row): k=l.lower().replace(' ','-'); K(x0+48+i*54,y0+(36 if L else 38)+r*46,l,'FAULT','OFF',O(k+'-off'),[OFF(O(k+'-off')),FLT('sys/fctl/'+k.replace('-','')+'-fault')],name='Pb_'+k,ls=2.4)
        if not L: p.text(x0+75,y0+66,'CARGO AIR COND',2.4); K(x0+30,y0+98,'FWD ISOL','FAULT','OFF',O('cargo-fwd-off'),[OFF(O('cargo-fwd-off')),FLT('sys/cond/fwd-cargo-fault')],name='Pb_CargoFwd',ls=1.9); K(x0+120,y0+98,'BULK ISOL','FAULT','OFF',O('cargo-bulk-off'),[OFF(O('cargo-bulk-off')),FLT('sys/cond/bulk-cargo-fault')],name='Pb_CargoBulk',ls=1.9); p.arc(x0+75,y0+98,11,-60,60); p.knob(x0+75,y0+98,14,'cream','Knob_CargoTemp'); anim('Knob_CargoTemp','rotate',-p.n,p.P(x0+75,y0+98),O('temp-cargo'),table=[[-1,-60.],[1,60.]]); ctl('Knob_CargoTemp',O('temp-cargo'),'drag','Bulk cargo temperature',range=[-1,1],step=.05)
        y0=364
        if L: p.frame(x0+4,y0+9,88,78,'EMER ELEC PWR',th=2.3); K(x0+28,y0+44,'EMER GEN','FAULT','',O('emer-gen-test'),[FLT('sys/elec/emer-gen-fault')],name='Pb_EmerGen',ls=1.9,act='momentary'); K(x0+68,y0+44,'RAT\nMAN ON','','',O('rat-man-on'),[('b','ON','GREEN','sys/rat/on',.5,2)],name='Pb_RatMan',ls=1.9,guard='red'); K(x0+121,y0+44,'ELT','','ON',O('elt'),[('b','ON','RED','sys/elt',.5,2)],name='Pb_Elt',ls=2.4,guard='red'); p.text(x0+48,y0+76,'AUTO DEPLOY',1.9)
        else: p.frame(x0+4,y0+9,142,78,'CARGO SMOKE',th=2.4); K(x0+28,y0+44,'FWD','SMOKE','DISCH',O('smoke-fwd'),[('t','SMOKE','RED','sys/smoke/fwd',.5,2),('b','DISCH','AMBER','sys/smoke/bottle',-1,.5)],name='Pb_SmkFwd',ls=2.2,guard='red'); K(x0+75,y0+44,'TEST','','',O('smoke-test'),name='Pb_SmkTest',ls=2.2,act='momentary'); K(x0+122,y0+44,'AFT/BULK','SMOKE','DISCH',O('smoke-aft'),[('t','SMOKE','RED','sys/smoke/aft',.5,2),('b','DISCH','AMBER','sys/smoke/bottle',-1,.5)],name='Pb_SmkAft',ls=2.2,guard='red')
        y0=460
        if L:
            for i,(l,k) in enumerate((('ACMS\nTRIGGER','acms'),('DFDR\nEVENT','dfdr'),('RCDR\nGND CTL','rcdr'))): K(x0+28+i*47,y0+30,l,'','ON' if i==2 else '',O(k),[('b','ON','BLUE',O(k),.5,2)] if i==2 else (),name='Pb_'+k,ls=1.9)
            p.text(x0+75,y0+50,'OXYGEN',2.4); K(x0+28,y0+76,'MASK\nMAN ON','','',O('mask-man-on'),name='Pb_MaskMan',ls=1.9,guard='black'); K(x0+75,y0+76,'CREW\nSUPPLY','','OFF',O('crew-oxy-off'),[OFF(O('crew-oxy-off'))],name='Pb_CrewOxy',ls=1.9); K(x0+122,y0+76,'PASSENGER','SYS','ON',None,[('f','SYS\nON','WHITE','sys/oxygen/pax-masks',.5,2)],name='Lt_PaxOxy',ls=1.7)
        else:
            p.text(x0+75,y0+7,'VENT',2.6)
            for i,(l,k) in enumerate((('AVNCS EXTRACT','avnc'),('COOLING','cool'),('CAB FANS','fans'))): K(x0+28+i*47,y0+32,l,'FAULT','OFF',O(f'vent-{k}'),[('b','OFF','WHITE',O(f'vent-{k}'),.5,2),FLT(f'sys/vent/{k}-fault')],name='Pb_Vent_'+k,ls=1.6)
            p.text(x0+75,y0+53,'ENG',2.6)
            for i,(l,k) in enumerate((('MAN\nSTART 1','man-start-1'),('FADEC\nGND PWR','fadec'),('MAN\nSTART 2','man-start-2'))): K(x0+28+i*47,y0+78,l,'','ON',O(k),[('b','ON','BLUE',O(k),.5,2)],name='Pb_'+k,ls=1.8,guard='black' if i!=1 else None)
        y0=556
        if L:
            p.text(x0+36,y0+7,'EVAC',2.6); K(x0+24,y0+32,'COMMAND','EVAC','ON',O('evac'),[('f','EVAC\nON','RED','cabin/evac-lamp',.5,2)],name='Pb_Evac',ls=1.9,guard='red'); K(x0+56,y0+32,'HORN\nSHUT OFF','','',O('horn-off'),name='Pb_HornOff',ls=1.8,act='momentary'); p.text(x0+110,y0+7,'CALLS',2.6)
            for i,l in enumerate(('MECH','ALL','PURS','FWD','EXIT 2','AFT','REST','EMER')): p.btn(x0+90+(i%4)*15.5-2,y0+24+(i//4)*26,12.5,10.5,l,None,O('call-'+l.lower().replace(' ','')),name='Pb_Call'+l.replace(' ',''),tip='CALL '+l,ls=1.7,side='b',act='momentary')
            p.text(x0+75,y0+84,'RCDR',1.8,glow=False) if False else None
        else:
            p.text(x0+75,y0+7,'CAB SYS SMOKE / IFEC',2.2)
            for i,(l,k) in enumerate((('CAB SMOKE','cab-smoke'),('IFEC','ifec-off'),('PAX SYS','pax-off'))): K(x0+28+i*47,y0+36,l,'SMOKE' if i==0 else '','OFF',O(k),[OFF(O(k))]+([('t','SMOKE','AMBER','sys/smoke/cabin',.5,2)] if i==0 else []),name='Pb_Cs_'+k,ls=1.9)
            K(x0+28,y0+82,'MLG BAY\nFIRE TEST','','',O('mlg-test'),name='Pb_MlgTest',ls=1.9,act='momentary'); K(x0+75,y0+82,'COCKPIT\nDOOR','OPEN','FAULT',None,[('t','OPEN','GREEN','sys/doors/cockpit-open',.5,2),('b','FAULT','AMBER','sys/doors/cockpit-fault',.5,2)],name='Lt_CkptDoor',ls=1.9); K(x0+122,y0+82,'LDG ELEVN','','MAN',O('ldg-elev-man'),[('b','MAN','WHITE',O('ldg-elev-man'),.5,2)],name='Pb_LdgElev',ls=1.9)
        y0=670; p.rotary(x0+(46 if L else 104),y0+58,20,[(-70,'OFF',0),(-24,'INTMT',1),(24,'SLOW',2),(70,'FAST',3)],f'controls/wiper-{s}',f'Knob_Wiper_{s}',ts=2.3,lr=17,title='WIPER',titledy=26,tip='Windshield wiper',h=15); K(x0+(112 if L else 38),y0+58,'RAIN\nRPLNT','','',O(f'rain-rplnt-{s}'),name=f'Pb_RainRplnt_{s}',ls=2.2,act='momentary')
        p.pot(x0+(112 if L else 38),y0+104,14,f'controls/light-map-{s}',f'Knob_Map_{s}','READING LT',tip='Reading light'); p.pot(x0+(46 if L else 104),y0+110,14,'controls/light-ovhd','Knob_OvhdInteg' + ('' if L else 'R'),'OVHD INTEG LT',tip='Overhead integral lighting')
    for q in cL+cR+cC: p.module(*q,True)
    p.put(slab(W+20,H+20,-9.,-7.,6.,0.),W/2,H/2,'black_plastic')
    return p
def clampin(a,b,d=.055):
    """pull b back towards a until it is d below the outer skin"""
    dep=lambda p: float(fu.radius(p[0],np.degrees(np.arctan2(p[1],p[2]-fu.z_mid(p[0]))))-np.hypot(p[1],p[2]-fu.z_mid(p[0])))
    if dep(b)>=d: return b
    lo,hi=0.,1.
    for _ in range(24): m=(lo+hi)/2; lo,hi=(m,hi) if dep(a+(b-a)*m)>d else (lo,m)
    return a+(b-a)*lo
def housing():
    """raised shell around the overhead panel, blending into the ceiling lining"""
    n=np.cross(OVH_V,[0,1.,0]); o=np.array(OVH_O); P=lambda x,y,z=0.: o+np.array([0,1.,0])*x*.001+OVH_V*y*.001+n*z*.001
    out=rr(W+34,H+34,22,W/2,H/2,n=10); inn=rr(W+4,H+4,4,W/2,H/2,n=10); R=np.stack([[0,1.,0],OVH_V,n],1)*.001
    fr=prism(out,-9,5,bev=4.,holes=[inn]).xf(R,o); tadd('trim_grey',fr,11.)
    # skirt flaring up to the ceiling
    k=len(out); q=np.asarray(out); c=np.array([W/2,H/2]); rings=[]
    for t in np.linspace(0,1,9): off=(q-c)/np.linalg.norm(q-c,axis=1,keepdims=True)*(26*np.sin(t*np.pi/2)**1.4); b=q+off; rings.append(np.array([clampin(P(x,y,-7.),P(x,y,-7.-118*t)) for x,y in b]))
    G=np.stack(rings,1); m=grid(G,cu=True); s=np.sign(((m.P-P(W/2,H/2,-60))*m.N).sum(1).mean()); m=m if s>0 else m.flip(); tadd('trim_grey',m,11.)
