"""Builds aircraft/a380-800/model/cockpit.glb, cockpit/cockpit.json and cockpit/textures/*.   usage: build.py [--notex] [--tiles]   (tools/a380_cockpit.sh)"""
import time; T0=time.time()
from kit import *
import json,front,pedestal,overhead,deck
from scipy.ndimage import gaussian_filter,zoom
from PIL import Image
TEX=OUT+'/cockpit/textures'; REL='../cockpit/textures/'; ck.sc.node('Cockpit')
for f in(front,pedestal,overhead,deck): f.build()
skin.clip(ck.sc); print('geometry %.1fs'%(time.time()-T0)); os.makedirs(TEX,exist_ok=True); os.makedirs(OUT+'/model',exist_ok=True)
def stripe_tile():
    """seat cloth of 120 mm: dense blue weave with fine light stripes, every 15 mm, running along v"""
    n=1024; r=np.random.default_rng(38); y,x=np.mgrid[0:n,0:n]/n; k=80; w=np.sin(x*k*2*np.pi)*np.sin(y*k*2*np.pi); h=.5+.5*w+.08*r.standard_normal((n,n)); s=np.exp(-(((x*8)%1-.5)/.045)**2); g=gaussian_filter(r.standard_normal((n,n)),1.2,mode='wrap'); v=(.50+.10*h+.025*g/g.std())*(1-s)+(.98-.10*(1-h))*s; tiles.save(TEX,'stripe',np.dstack([v*(1-.10*(1-s)),v*(1-.03*(1-s)),v]),h+s*.4,1.8,.88)
if '--tiles' in sys.argv or not os.path.exists(TEX+'/stripe_c.jpg'): tiles.build(TEX); stripe_tile()
# ------------------------------------------------------------------ materials
def m(h,rough,metal=0.,alpha=1.,**k):
    d=dict(pbrMetallicRoughness=dict(baseColorFactor=[round(float(q),5) for q in lin(h)]+[alpha],metallicFactor=metal,roughnessFactor=rough),**k)
    if alpha<1: d['alphaMode']='BLEND'
    return d
_tm={}
def mean(name):
    if name not in _tm: a=np.asarray(Image.open(f'{TEX}/{name}_c.jpg').convert('RGB'))/255.; _tm[name]=float(np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).mean())
    return _tm[name]
def t(name,h,rough=1.,ns=1.,metal=0.): T=lambda s,**k: dict(tex=REL+name+s,**k); q=1/mean(name); return dict(pbrMetallicRoughness=dict(baseColorTexture=T('_c.jpg'),baseColorFactor=[round(float(v)*q/max(1.,max(lin(h))*q),5) for v in lin(h)]+[1.],metallicRoughnessTexture=T('_r.jpg'),metallicFactor=metal,roughnessFactor=rough),normalTexture=T('_n.png',scale=ns))      # h = mean colour of the finished surface
NIT=lambda cd: cd/69000.                                                                          # renderer luminance unit: 1.0 = 69 000 cd/m2
def e(h,k,base=0x101010,rough=.3): return m(base,rough,emissiveFactor=[round(float(q),4) for q in lin(h)],extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=k)))
MT=dict(trim_frame=t('plastic',0xC6C8C6,1.,.7),trim_grey=t('plastic',0x9BA1A4,1.,.8),trim_light=t('plastic',0xD0D2D0,1.05,.8),trim_side=t('plastic',0xBEC1C0,1.,.8),glareshield=t('leather',0x1B1D20,1.15,.9),soft_black=t('plastic',0x17191B,1.05,1.),navy=t('leather',0x545B62,1.,.7),bellows=m(0x8A9EB1,.55),
 seat_shell=t('plastic',0xA9B0B5,.85,.5),leather_dark=t('leather',0x6E7B88,.95,1.),grip_black=m(0x0E0F11,.16),stripe=t('stripe',0x7E8790,1.,.8),belt=t('fabric',0x22262B,.9,.8),belt_plain=m(0x22262B,.8),carpet=t('carpet',0x3D444D,1.,1.),floor_studs=t('studs',0x2D3033,1.,1.),floor_metal=t('brushed',0x9A9DA0,1.1,1.,1.),pedal_pad=t('grille',0xA9ACAE,.9,1.,.0),grille=t('grille',0x4E545A,1.,1.),
 panel_plain=m(PAN,.5),navy_plain=m(0x545B62,.5),du_light=m(0x98A7B5,.45),black_plastic=m(0x1A1C1E,.48),black_gloss=m(0x08090A,.10),du_frame=m(0x2E3133,.42),metal=m(0xBFC1C3,.28,1.),metal_dark=m(0x5E6266,.38,1.),knob_cream=m(0xE0DDD2,.42),knob_grey=m(0x9BA0A4,.45),knob_dark=m(0x202326,.5),white_paint=m(0xE4E2DA,.45),guard_red=m(0xB01812,.32),guard_black=m(0x111214,.32),guard_yellow=m(0xD9A412,.35),
 hand_rest=m(0x8899AA,.34),red_plastic=m(0xB4140F,.30),lever_black=m(0x15171A,.24),lever_satin=m(0x16181B,.42),brush_seal=m(0x0B0B0C,.95),rubber_black=m(0x101112,.72),needle_white=m(0xF4F2EA,.5),trackball=m(0x23262A,.16),ball_red=m(0xC0160F,.3),ball_white=m(0xF0EEE8,.3),paper=m(0xEDECE6,.8),visor=m(0x3E2A1C,.14),
 glass_instrument=m(0xFFFFFF,.03,0.,.05),guard_clear=m(0x505254,.05,0.,.04),dome_light=e(0xFFF1DC,NIT(3000),0xDADAD4,.4),flood_light=e(0xFFE9CC,NIT(700),0xC8C8C0,.4),lens_reading=e(0xFFEBD0,NIT(4000),0xC8C8C0,.2))
KIND=dict(metal='metal',metal_dark='metal',floor_metal='metal',rubber_black='rubber',glass_instrument='glass',guard_clear='glass'); MATJ={k:dict(kind=v) for k,v in KIND.items()}; em=lambda p,k: dict(kind='emissive',emissive_prop='cockpit/'+p,emissive_scale=1.,adaptive=k)
MATJ.update(dome_light=em('dome',1.6),flood_light=em('flood',.8),lens_reading=em('map-l',1.6),legend_lit=em('lamp',.62)); used={k for n in sc.nodes.values() for k in n}                      # adaptive: brightness relative to the current eye adaptation, like the displays
for p in panels: T=lambda s: dict(tex=REL+p.name+s); MT[p.mat]=dict(pbrMetallicRoughness=dict(baseColorTexture=T('.png'),metallicRoughnessTexture=T('_r.jpg'),metallicFactor=0.,roughnessFactor=1.),emissiveTexture=T('_e.png'),emissiveFactor=[1,.93,.80],extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=NIT(30)))); MATJ[p.mat]=dict(kind='paint',emissive_prop='cockpit/integ-ovhd' if 'overhead' in p.mat else 'cockpit/integ',emissive_scale=1.,adaptive=.34)
MT['legend_lit']=dict(pbrMetallicRoughness=dict(baseColorFactor=[.01,.01,.01,1],metallicFactor=0.,roughnessFactor=.35),emissiveTexture=dict(tex=REL+'annunciators.png'),emissiveFactor=[1,1,1],extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=NIT(300))))
MT['compass_card']=dict(pbrMetallicRoughness=dict(baseColorTexture=dict(tex=REL+'compass.png'),metallicFactor=0.,roughnessFactor=.6),emissiveTexture=dict(tex=REL+'compass.png'),emissiveFactor=[1,.9,.75],extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=NIT(6)))); MATJ['compass_card']=dict(kind='paint',emissive_prop='cockpit/stby-compass',emissive_scale=1.,adaptive=.16)
for d in displays: MT['display:'+d['id']]=m(0x050506,.09,emissiveFactor=[1,1,1]); MATJ['display:'+d['id']]=dict(kind='display:'+d['id'])
miss=used-set(MT); assert not miss,miss
# ------------------------------------------------------------------ textures
if '--notex' not in sys.argv:
    r=np.random.default_rng(5); A=lambda s: np.asarray(s.makeImageSnapshot().convert(colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kUnpremul_AlphaType))[...,:3]
    for p in panels:
        a=A(p.S).astype(np.float32); H,W=a.shape[:2]; lo=gaussian_filter(r.standard_normal((H//16+2,W//16+2)),6); lo/=lo.std(); lo=zoom(lo,16,order=1)[:H,:W]; g=gaussian_filter(r.standard_normal((H,W)).astype(np.float32),.7); g/=g.std(); lum=a.mean(2,keepdims=True); a*=(1+.012*lo[...,None]+.022*g[...,None]*(lum<150)); Image.fromarray(np.uint8(np.clip(a,0,255))).save(f'{TEX}/{p.name}.png',compress_level=6); Image.fromarray(A(p.E)).save(f'{TEX}/{p.name}_e.png',compress_level=6)
        h,w=H//2,W//2; sm=gaussian_filter(r.standard_normal((h//8+2,w//8+2)),3); sm/=sm.std(); sm=zoom(sm,8,order=1)[:h,:w]; f=gaussian_filter(r.standard_normal((h,w)).astype(np.float32),.8); f/=f.std(); R=np.clip(p.rough+.011*sm+.028*f,0.05,1); Image.fromarray(np.uint8(np.dstack([np.ones_like(R),R,0*R])*255)).save(f'{TEX}/{p.name}_r.jpg',quality=88)
    LIT.S.makeImageSnapshot().save(TEX+'/annunciators.png',skia.kPNG); S_=skia.Surface(2048,192); c=S_.getCanvas(); c.clear(skia.Color(14,15,16)); f=skia.Font(FONT,92); P=skia.Paint(Color=skia.Color(238,236,226),AntiAlias=True)
    for d in range(0,360,5): c.drawRect(skia.Rect.MakeXYWH(d/360*2048-2.5,192-(46 if d%10==0 else 28),5,46),P)
    for d in range(0,361,30): s={0:'N',90:'E',180:'S',270:'W'}.get(d%360,str(d//10)); c.drawString(s,d/360*2048-f.measureText(s)/2,104,f,P)
    S_.makeImageSnapshot().save(TEX+'/compass.png',skia.kPNG); print('textures %.1fs'%(time.time()-T0))
# ------------------------------------------------------------------ export
MT={k:v for k,v in MT.items() if k in used}; MATJ={k:v for k,v in MATJ.items() if k in used}; write_glb(ck.sc,OUT+'/model/cockpit.glb',MT,None,extras=dict(part='a380-800 cockpit'),tan_mats={k for k,v in MT.items() if 'normalTexture' in v})
E0=[float(x) for x in EYE]; EF=[E0[0],-E0[1],E0[2]]; V=lambda n,eye,yaw,pitch,fov: dict(name=n,type='cockpit',eye=[round(float(q),3) for q in eye],yaw=yaw,pitch=pitch,fov=fov)
views=[V('Captain',E0,0,-10,62),V('First Officer',EF,0,-10,62),V('Centre',[3.46,0.,.86],0,-16,66),V('Overhead',[3.42,0.,.62],0,73,66),V('Pedestal',[2.86,-.20,.72],16,-60,60),V('AFS panel',[2.80,-.28,.68],26,-20,40),V('Captain displays',[2.82,-.50,.60],-3,-29,50),V('Jump seat',[3.80,.05,.78],0,-11,60)]
W_=[1.,.90,.76]; L=lambda n,pos,dir,cone,i,prop: dict(name=n,type='interior',pos=pos,dir=dir,cone=cone,color=W_,intensity=i,prop='cockpit/'+prop,pattern='steady',where='interior'); lights=[]
for s,q in(('l',-1),('r',1)): lights+=[L('dome-'+s,[4.00,q*.62,1.52],[0,-q*.15,-1],150,6.,'dome'),L('flood-main-'+s,[2.232,q*.45,.408],[-.55,0,-1],140,.16,'flood'),L('map-'+s,[3.02,q*.58,1.12],[-.25,-q*.02,-1],36,3.,'map-'+s),L('console-'+s,[2.66,q*1.25,.33],[.2,-q*.2,-1],120,.12,'console-'+s),L('floor-'+s,[2.40,q*.60,-.10],[.10,0,-1],130,.35,'floor-'+s),L('ois-'+s,[2.50,q*.98,.62],[-.55,q*.35,-1],80,.30,'ois-'+s)]
lights+=[L('flood-main-c',[2.232,0.,.400],[-.55,0,-1],140,.16,'flood'),L('flood-pedestal',[2.80,0.,1.10],[-.02,0,-1],46,1.6,'flood-ped')]
nodes=set(ck.sc.order); bad=[a['node'] for a in anims if a['node'] not in nodes]+[c['node'] for c in controls if c['node'] not in nodes]+[n for n in UNBOUND if n not in nodes]; assert not bad,bad[:20]
c=lambda **k: {'controls/'+a.replace('__','/').replace('_','-'):v for a,v in k.items()}; vol=('vhf1','vhf2','vhf3','hf1','hf2','int','cab','pa'); defaults={**{f'controls/rmp{n}-vol-{k}':.6 for n in(1,2) for k in vol},**{f'controls/rmp{n}-rx-{k}':1 for n in(1,2) for k in('vhf1','vhf2','int','cab')},**{f'controls/{d}-brightness':.8 for d in('pfd-l','pfd-r','nd-l','nd-r','mfd-l','mfd-r','ois-l','ois-r','ewd','sd','video')},'cockpit/lamp':1,'cockpit/integ':.35,'cockpit/integ-ovhd':.35,'sys/brakes/accu-psi':5000,
 **c(ois_ots_l=1,ois_ots_r=1,ois_laptop_l=1,ois_laptop_r=1,light_cabin=1,air_data_sw=1,fms_sw=1,att_hdg_sw=1,ir_1=1,ir_2=1,ir_3=1,ovhd__air_flow=2,ovhd__xbleed=1,ovhd__trim_feed=0,light_strobe=.5,seat_belts=1,no_mobile=1,tcas_mode=3,light_fcu=.8,light_ovhd=.35,light_panel=.35,efis_l_range=20,efis_r_range=40,efis_l_mode=3,efis_r_mode=3,baro_std=0,loudspeaker_l=.5,loudspeaker_r=.5)}
json.dump(dict(eye=dict(captain=E0,first_officer=EF),animations=anims,materials=MATJ,displays=dict(suite='a380',screens=displays),views=views,lights=lights,controls=controls,property_defaults=defaults),open(OUT+'/cockpit/cockpit.json','w'),separators=(',',':'))
tr=ck.sc.tris(); print('%d nodes %d tris, %d anims, %d controls, %d panels, %d displays, %.1f MB glb, %.1fs'%(len(tr),sum(tr.values()),len(anims),len(controls),len(panels),len(displays),os.path.getsize(OUT+'/model/cockpit.glb')/1e6,time.time()-T0)); print('no effect in the simulation:',len(UNBOUND),' '.join(UNBOUND))
ext=next((p for p in(OUT+'/model/exterior.glb',ck.ROOT+'/logs/mdl/e_a380-800.glb') if os.path.exists(p)),None); print('skin check against',ext and os.path.basename(ext)); ext and skin.check(OUT+'/model/cockpit.glb',ext)
