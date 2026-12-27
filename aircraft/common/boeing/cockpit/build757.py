"""Builds the flight deck of the 757-200 (build757.py) or of the 767-300ER (build767.py): aircraft/<type>/cockpit/{cockpit.glb,cockpit.json,textures/}.   usage: build757.py [--notex] [--tiles] [--loose]     (COCKPIT_OUT = other folder)"""
from lay757 import *
import deck,main757,ovh757,ped757,shell757,furn757
from deck import m,t,V,L
deck.begin()
with moved(SHIFT): main757.build(); ped757.build(); ovh757.build(); shell757.build(); furn757.build()
OWN=lambda: dict(trim_side=t('plastic',0xAFA28C,1.,.8),trim_light=t('plastic',0xCAC3B3,1.05,.8),trim_grey=t('plastic',0x766A59,1.,.8),trim_frame=t('plastic',0x837764,1.,.8),glareshield=t('leather',0x241F1B,1.15,.9),soft_black=t('plastic',0x1A1816,1.05,1.),
 seat_shell=t('plastic',0x8A7F6E,.85,.5),leather_dark=t('leather',0x2E2722,.95,1.),fabric=t('fabric',0x4F4A50,1.,1.),sheepskin=t('sheep',0x86806F,1.,1.),carpet=t('carpet',0x4A4038,1.,1.),floor_studs=t('studs',0x3A352F,1.,1.),panel_plain=m(ck.PAN,.5),du_frame=m(0x34302B,.45),knob_grey=m(0xA49D91,.45))
H=lambda p: [round(float(a+b),4) for a,b in zip(p,SHIFT)]                   # frame of the parts -> aircraft
E0=H(EYE); EF=[E0[0],-E0[1],E0[2]]
ox=float(OVH_F[0])-1.965; views=[V('Captain',E0,0,-18,64),V('First Officer',EF,0,-18,64),V('Centre',H([2.70,0,.93]),0,-17,66),V('Overhead',H([2.415+ox,0,.573]),0,70,64),V('Aft overhead',H([2.83+ox,0,.79]),0,72,56),V('Pedestal',H([2.36,0,.62]),0,-73,62),V('Aft pedestal',H([2.62,0,.55]),0,-73,56),V('MCP',H([2.26,-.06,.76]),0,-16,50),V('Captain displays',H([1.93,-.41,.585]),0,-37,60),V('Standby instruments',H([1.92,-.14,.52]),0,-24,44),V('CDU',H([2.04,-.15,.50]),0,-56,46),V('Jump seat',H([3.02,.12,.95]),0,-12,62)]
rx=('vhf1','vhf2','vhf3','int','cab','pa','hf1','hf2','sat1','sat2','ils','vor1')
D={'b/x/fire-ovrd-l':0,'b/x/fire-ovrd-r':0,'b/x/src-irs-l':0,'b/x/src-irs-r':0,**{f'controls/rmp{n}-vol-{k}':.6 for n in(1,2) for k in rx},**{f'b/x/obs-vol-{k}':.6 for k in rx},**{f'controls/rmp{n}-rx-{k}':1 for n in(1,2) for k in('vhf1','vhf2','int','cab')},**{f'mcdu/{n}/bright':.8 for n in(1,2)},**{f'controls/{d}-brightness-{s}':.85 for d in('pfd','nd') for s in 'lr'},**{f'b/start-{n}':1 for n in(1,2)},**{f'controls/loudspeaker-{s}':.6 for s in 'lr'},
 'cfg/rmp-classic':1,'controls/wxr-mode':1,'controls/wxr-bright-l':1,'controls/wxr-bright-r':1,'controls/xpdr-sys':1,'controls/tcas-mode':3,'cockpit/lamp':1,'cockpit/integ':.35,'cockpit/integ-ovhd':.35,'controls/light-panel':.35,'controls/light-ovhd':.35,'controls/light-cabin':1,'controls/light-fcu':.8,'controls/sd-brightness':.8,'controls/ewd-brightness':.8,
 'controls/ir-1':1,'controls/ir-2':1,'controls/ir-3':1,'controls/ovhd/air-flow':1,'controls/ovhd/xbleed':1,'controls/apu-bleed':1,'controls/seat-belts':1,'controls/no-mobile':1,'controls/at-arm':1,'controls/fd-1':1,'controls/fd-2':1,'sys/brakes/accu-psi':3000,'b/elec/stby-sel':1,
 'b/x/eicas-comp':1,'b/x/thr-ref':1,'b/x/irs-sys':1,'b/x/hf-l':1,'b/x/hf-r':1,'b/x/cab-rate':.35,'b/stby/ils':0,'b/hsi/l':4,'b/hsi/r':4,'cfg/eadi-tape':1,
 'controls/efis-l-range':20,'controls/efis-r-range':40,'controls/efis-l-mode':3,'controls/efis-r-mode':3,'controls/efis-l-traf':1,'controls/efis-r-traf':1,'controls/baro-std':0,'b/efis/l/mins-ref':0,'b/efis/r/mins-ref':0,'b/clock/l/et':1,'b/clock/r/et':1,'b/com/1/sel':0,'b/com/2/sel':1,'b/com/3/sel':2}
if not Z7: D['b/hyd/c1-air']=1
LG=[]
for q in shell757.lights(L): q=dict(q); q['pos']=H(q['pos']); LG.append(q)
deck.finish(OWN,'b757',views,LG,D,dict(captain=E0,first_officer=EF))
