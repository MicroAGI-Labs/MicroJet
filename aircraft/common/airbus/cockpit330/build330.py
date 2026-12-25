"""Builds model/cockpit.glb, cockpit/cockpit.json and cockpit/textures/* of aircraft/a330-300 or aircraft/a340-300.   usage: VARIANT=a330|a340 build330.py [--notex] [--tiles]
Pattern (materials, textures, export) of aircraft/a350-900/cockpit/src/build.py"""
import time; T0=time.time()
from lay330 import *
import json,main330,ped330,ovh330,shell330,furn330,tiles,skin
skin.CUT=skin.GAP+.0045                                                     # margin for the facets of the exterior mesh
from scipy.ndimage import gaussian_filter,zoom
from PIL import Image
OUT=os.environ.get('COCKPIT_OUT',os.path.join(ROOT,'aircraft',TYPE)); TEX=OUT+'/cockpit/textures'; REL='../cockpit/textures/'
ck.sc.node('Cockpit'); main330.build(); ped330.build(); ovh330.build(); ovh330.housing(); shell330.build(); furn330.build(); skin.clip(ck.sc); print('geometry %.1fs'%(time.time()-T0))
os.makedirs(TEX,exist_ok=True); os.makedirs(OUT+'/model',exist_ok=True)
if not os.path.exists(TEX+'/fabric_c.jpg') or '--tiles' in sys.argv: tiles.build(TEX)
# ------------------------------------------------------------------ materials
def m(h,rough,metal=0.,alpha=1.,**k):
    d=dict(pbrMetallicRoughness=dict(baseColorFactor=[round(float(q),5) for q in lin(h)]+[alpha],metallicFactor=metal,roughnessFactor=rough),**k)
    if alpha<1: d['alphaMode']='BLEND'
    return d
_tm={}
def tile_mean(name):
    """mean linear reflectance of a detail tile, so that the colour given to t() is the real average albedo of the finished surface"""
    if name not in _tm: a=np.asarray(Image.open(f'{TEX}/{name}_c.jpg').convert('RGB'))/255.; _tm[name]=float(np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).mean())
    return _tm[name]
def t(name,h,rough=1.,ns=1.,metal=0.): 
    T=lambda s,**k: dict(tex=REL+name+s,**k); k_=1/tile_mean(name); return dict(pbrMetallicRoughness=dict(baseColorTexture=T('_c.jpg'),baseColorFactor=[round(min(1.,float(q)*k_),5) for q in lin(h)]+[1.],metallicRoughnessTexture=T('_r.jpg'),metallicFactor=metal,roughnessFactor=rough),normalTexture=T('_n.png',scale=ns))
NIT=lambda cd: cd/69000.                                                    # renderer luminance unit: 1.0 = 69 000 cd/m2
def e(h,k,base=0x101010,rough=.3): return m(base,rough,emissiveFactor=[round(float(q),4) for q in lin(h)],extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=k)))
MT=dict(trim_frame=t('plastic',0x8C98A2,1.,.8),trim_grey=t('plastic',0x748593,1.,.8),trim_light=t('plastic',0xC6C8C4,1.05,.8),trim_side=t('plastic',0x93A0AA,1.,.8),glareshield=t('leather',0x1B1D20,1.15,.9),soft_black=t('plastic',0x17191B,1.05,1.),
 seat_shell=t('plastic',0xC3C6C7,.85,.5),leather_dark=t('leather',0x232629,.95,1.),grip_black=t('leather',0x17191B,.95,.8),fabric=t('fabric',0x34465E,1.,1.),sheepskin=t('sheep',0x54575B,1.,1.),belt=t('fabric',0x22262B,.9,.8),carpet=t('carpet',0x3A424C,1.,1.),floor_studs=t('studs',0x33373B,1.,1.),floor_metal=t('brushed',0x9A9DA0,1.1,1.,1.),pedal_pad=t('grille',0xA9ACAE,.9,1.,.0),grille=t('grille',0x4A525A,1.,1.),
 panel_plain=m(ck.PAN,.5),table_top=m(0x6C7680,.42),black_plastic=m(0x1A1C1E,.48),black_gloss=m(0x08090A,.10),du_frame=m(0x2C3136,.42),metal=m(0xBFC1C3,.28,1.),metal_dark=m(0x5E6266,.38,1.),knob_cream=m(0xD8D1C0,.42),knob_grey=m(0x9BA0A4,.45),knob_dark=m(0x202326,.5),white_paint=m(0xE4E2DA,.45),guard_red=m(0xA81410,.32),guard_black=m(0x111214,.32),guard_yellow=m(0xD9A412,.35),guard_clear=m(0xFFFFFF,.05,0.,.10),
 red_plastic=m(0xB4140F,.30),lever_black=m(0x1B1D1F,.40),lever_clear=m(0xD9DCDA,.18),brush_seal=m(0x0B0B0C,.95),rubber_black=m(0x101112,.72),needle_white=m(0xF4F2EA,.5),trackball=m(0x3A3E42,.16),ball_red=m(0xC0160F,.3),ball_white=m(0xF0EEE8,.3),paper=m(0xEDECE6,.8),lens_dark=m(0x0A0C12,.04),visor=m(0x14181C,.12),hud_edge=m(0x3A4642,.15),
 glass_instrument=m(0xFFFFFF,.03,0.,.05),hud_glass=m(0xBFE8D8,.02,0.,.07),led_green=e(0x30FF60,NIT(250)),dome_light=e(0xFFF1DC,NIT(3000),0xDADAD4,.4),flood_light=e(0xFFE9CC,NIT(700),0xC8C8C0,.4),lens_reading=e(0xFFEBD0,NIT(4000),0xC8C8C0,.2))
KIND={k:'metal' for k in('metal','metal_dark','floor_metal')}; KIND.update(rubber_black='rubber',glass_instrument='glass',hud_glass='glass',guard_clear='glass')
MATJ={k:dict(kind=v) for k,v in KIND.items()}; MATJ.update(dome_light=dict(kind='emissive',emissive_prop='cockpit/dome',emissive_scale=1.),flood_light=dict(kind='emissive',emissive_prop='cockpit/flood',emissive_scale=1.),lens_reading=dict(kind='emissive',emissive_prop='cockpit/map-l',emissive_scale=1.),led_green=dict(kind='emissive',emissive_prop='cockpit/lamp',emissive_scale=1.),legend_lit=dict(kind='emissive',emissive_prop='cockpit/lamp',emissive_scale=1.))
used={k for n in sc.nodes.values() for k in n}
for p in panels:
    T=lambda s: dict(tex=REL+p.name+s); MT[p.mat]=dict(pbrMetallicRoughness=dict(baseColorTexture=T('.png'),metallicRoughnessTexture=T('_r.jpg'),metallicFactor=0.,roughnessFactor=1.),emissiveTexture=T('_e.png'),emissiveFactor=[1,.93,.80],extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=NIT(30)))); MATJ[p.mat]=dict(kind='paint',emissive_prop='cockpit/integ-ovhd' if 'overhead' in p.mat else 'cockpit/integ',emissive_scale=1.)
MT['legend_lit']=dict(pbrMetallicRoughness=dict(baseColorFactor=[.01,.01,.01,1],metallicFactor=0.,roughnessFactor=.35),emissiveTexture=dict(tex=REL+'annunciators.png'),emissiveFactor=[1,1,1],extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=NIT(300))))
MT['compass_card']=dict(pbrMetallicRoughness=dict(baseColorTexture=dict(tex=REL+'compass.png'),metallicFactor=0.,roughnessFactor=.6),emissiveTexture=dict(tex=REL+'compass.png'),emissiveFactor=[1,.9,.75],extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=NIT(6)))); MATJ['compass_card']=dict(kind='paint',emissive_prop='cockpit/stby-compass',emissive_scale=1.)
for d in displays: MT['display:'+d['id']]=m(0x050506,.09,emissiveFactor=[1,1,1]); MATJ['display:'+d['id']]=dict(kind='display:'+d['id'])
# brightness relative to the current eye adaptation (like the displays): luminance = adaptive * prop * k / exposure
for k,v in dict(led_green=.55,legend_lit=.62,dome_light=1.6,flood_light=.8,lens_reading=1.6,compass_card=.16).items(): MATJ[k]['adaptive']=v
for p in panels: MATJ[p.mat]['adaptive']=.34
miss=used-set(MT); assert not miss,miss
# ------------------------------------------------------------------ textures
if '--notex' not in sys.argv:
    r=np.random.default_rng(5)
    for p in panels:
        a=np.asarray(p.S.makeImageSnapshot().convert(colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kUnpremul_AlphaType))[...,:3].astype(np.float32); H,W=a.shape[:2]; lo=gaussian_filter(r.standard_normal((H//16+2,W//16+2)),6); lo/=lo.std(); lo=zoom(lo,16,order=1)[:H,:W]; g=r.standard_normal((H,W)).astype(np.float32); g=gaussian_filter(g,.7); g/=g.std()
        lum=a.mean(2,keepdims=True); a*=(1+.012*lo[...,None]+.022*g[...,None]*(lum<150)); Image.fromarray(np.uint8(np.clip(a,0,255))).save(f'{TEX}/{p.name}.png',compress_level=6)
        b=np.asarray(p.E.makeImageSnapshot().convert(colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kUnpremul_AlphaType))[...,:3]; Image.fromarray(b).save(f'{TEX}/{p.name}_e.png',compress_level=6)
        h,w=H//2,W//2; sm=gaussian_filter(r.standard_normal((h//8+2,w//8+2)),3); sm/=sm.std(); sm=zoom(sm,8,order=1)[:h,:w]; f=gaussian_filter(r.standard_normal((h,w)).astype(np.float32),.8); f/=f.std(); R=np.clip(p.rough+.011*sm+.028*f,0.05,1); Image.fromarray(np.uint8(np.dstack([np.ones_like(R),R,0*R])*255)).save(f'{TEX}/{p.name}_r.jpg',quality=88)
    LIT.S.makeImageSnapshot().save(TEX+'/annunciators.png',skia.kPNG)
    S=skia.Surface(2048,192); c=S.getCanvas(); c.clear(skia.Color(14,15,16)); f=skia.Font(FONT,92); P=skia.Paint(Color=skia.Color(238,236,226),AntiAlias=True)
    for d in range(0,360,5): x=d/360*2048; c.drawRect(skia.Rect.MakeXYWH(x-2.5,192-(46 if d%10==0 else 28),5,46),P)
    for d in range(0,361,30): s='N' if d%360==0 else 'E' if d==90 else 'S' if d==180 else 'W' if d==270 else str(d//10); x=d/360*2048; c.drawString(s,x-f.measureText(s)/2,104,f,P)
    S.makeImageSnapshot().save(TEX+'/compass.png',skia.kPNG); print('textures %.1fs'%(time.time()-T0))
# ------------------------------------------------------------------ export
NM={k for k,v in MT.items() if 'normalTexture' in v}
write_glb(ck.sc,OUT+'/model/cockpit.glb',{k:MT[k] for k in MT},None,extras=dict(part=TYPE+' cockpit'),tan_mats=NM)
E0=[float(x) for x in EYE]; EF=[E0[0],-E0[1],E0[2]]
views=[dict(name='Captain',type='cockpit',eye=E0,yaw=0,pitch=-10,fov=62),dict(name='First Officer',type='cockpit',eye=EF,yaw=0,pitch=-10,fov=62),dict(name='Centre',type='cockpit',eye=[2.88,0.,1.16],yaw=0,pitch=-14,fov=66),dict(name='Overhead',type='cockpit',eye=[2.80,0.,.92],yaw=0,pitch=64,fov=62),dict(name='Pedestal',type='cockpit',eye=[2.30,-.20,1.02],yaw=12,pitch=-64,fov=62),dict(name='FCU',type='cockpit',eye=[2.22,-.26,1.0],yaw=24,pitch=-22,fov=42),dict(name='Captain displays',type='cockpit',eye=[2.22,-.50,.90],yaw=4,pitch=-26,fov=52),dict(name='Jump seat',type='cockpit',eye=[3.20,.045,1.08],yaw=0,pitch=-10,fov=62)]
L=lambda n,pos,dir,cone,col,i,prop: dict(name=n,type='interior',pos=[round(float(v),4) for v in pos],dir=dir,cone=cone,color=col,intensity=i,prop=prop,pattern='steady',where='interior')
W_=[1.,.90,.76]; ins=lambda x,y,d: shell330.ins(x,y=y,d=d)[0]
lights=[L('dome-'+s,ins(3.02,k*.545,.135),[0,-k*.15,-1],150,W_,6.,'cockpit/dome') for k,s in((-1,'l'),(1,'r'))]+[L('flood-main-'+s,[1.70,y,.716],[-.45,0,-1],140,W_,.16,'cockpit/flood') for y,s in((-.45,'l'),(0.,'c'),(.45,'r'))]+[L('flood-pedestal',[2.16,0.,1.318],[-.02,0,-1],46,W_,1.6,'cockpit/flood-ped')]+[L('map-'+s,ins(2.44,k*.52,.165),[-.35,0,-1],36,W_,3.,'cockpit/map-'+s) for k,s in((-1,'l'),(1,'r'))]+[L('console-'+s,[2.02,k*1.02,.56],[.2,-k*.15,-1],120,W_,.12,'cockpit/console-'+s) for k,s in((-1,'l'),(1,'r'))]+[L('floor-'+s,[1.80,k*.60,.33],[.10,0,-1],130,W_,.35,'cockpit/console-'+s) for k,s in((-1,'l'),(1,'r'))]
nodes=set(ck.sc.order); bad=[a['node'] for a in anims if a['node'] not in nodes]+[c['node'] for c in controls if c['node'] not in nodes]; assert not bad,bad[:20]
defaults={**{f'controls/rmp{n}-vol-{k}':.6 for n in(1,2) for k in('vhf1','vhf2','vhf3','hf1','hf2','int','cab','pa','vor1','vor2','adf1','adf2','ils','mkr')},**{f'controls/rmp{n}-rx-{k}':1 for n in(1,2) for k in('vhf1','vhf2','int','cab')},**{f'mcdu/{n}/bright':.8 for n in(1,2,3)},**{f'controls/{d}-brightness-{s}':.85 for d in('pfd','nd') for s in 'lr'},'cfg/rmp-classic':1,'controls/wxr-mode':1,'controls/xpdr-sys':1,'cockpit/lamp':1,'cockpit/integ':.35,'cockpit/integ-ovhd':.35,'controls/light-cabin':1,'controls/air-data-sw':1,'controls/att-hdg-sw':1,'controls/audio-sw':1,'controls/fms-sw':1,'controls/ir-1':1,'controls/ir-2':1,'controls/ir-3':1,'controls/ovhd/air-flow':2,'controls/ovhd/xbleed':1,'controls/ovhd/cargo-cooling':1,'controls/xpdr-sys':1,'controls/light-strobe':.5,'controls/seat-belts':1,'controls/no-mobile':1,'controls/tcas-mode':3,'controls/sd-brightness':.8,'controls/ewd-brightness':.8,'controls/light-fcu':.8,'sys/brakes/accu-psi':3000,'controls/light-ovhd':.35,'controls/efis-l-range':20,'controls/efis-r-range':40,'controls/efis-l-mode':3,'controls/efis-r-mode':3,'controls/light-panel':.35,'controls/baro-std':0}
json.dump(dict(eye=dict(captain=E0,first_officer=EF),animations=anims,materials=MATJ,displays=dict(suite='a330',screens=displays),views=views,lights=lights,controls=controls,property_defaults=defaults),open(OUT+'/cockpit/cockpit.json','w'),separators=(',',':'))
tr=ck.sc.tris(); print('%d nodes %d tris, %d anims, %d controls, %d panels, %.1f MB glb, %.1fs'%(len(tr),sum(tr.values()),len(anims),len(controls),len(panels),os.path.getsize(OUT+'/model/cockpit.glb')/1e6,time.time()-T0)); print(sorted(((v,k) for k,v in tr.items()),reverse=True)[:14])
by={}
for n in ck.sc.nodes.values():
    for k,l in n.items(): by[k]=by.get(k,0)+sum(len(q.F) for q,_ in l)
print(sorted(((v,k) for k,v in by.items()),reverse=True)[:24])
ext=next((p for p in(OUT+'/model/exterior.glb',ROOT+'/aircraft/a340-300/model/exterior.glb',ROOT+'/aircraft/a330-300/model/exterior.glb') if os.path.exists(p)),None)
print('skin check against',os.path.relpath(ext,ROOT) if ext else 'nothing: no exterior model yet'); skin.check(OUT+'/model/cockpit.glb',ext) if ext else None      # both types have the same nose; worst penetration through the real exterior mesh, stops with an error
