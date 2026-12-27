"""Writes a finished flight deck (glb, texture sheets, cockpit.json) of the later Boeing types: material table with the colours of the type, printed panel sheets, annunciator sheet, compass card, export, counts, check against the outside skin.
usage in build<type>.py:   import deck; deck.begin(); <build everything>; deck.finish(MT=<own materials>, suite=.., views=.., lights=.., defaults=..)      options: [--notex] [--tiles] [--loose]     COCKPIT_OUT = other folder"""
import time; T0=time.time()
from gkit import *
import json,tiles,skin
skin.CUT=skin.GAP+.0045; _sp=skin._split; skin._split=lambda T,e0: (lambda q: q[np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)>1e-9])(_sp(T,e0))       # (triangles without area in the outside mesh would count as distance 0)
def _pane(i,_p=skin.pane):
    """(the 787 has two panes on each side instead of three)"""
    try: return _p(i)
    except IndexError: return _p(1)
skin.pane=_pane
def more_panes(n):
    """tells the clipping about windows beyond the third one (727: eyebrow windows 4 and 5), where frames and seals may come up to the glass as well"""
    o=skin._skin
    def f():
        k=o()
        if 'more' not in k:
            k['more']=1; near=np.full(len(k['S']),9.)
            for sd in(1,-1):
                for i in range(4,n+1): q=skin.pane(i)*[1,sd]; q=np.concatenate([q+(np.roll(q,-1,0)-q)*j/8 for j in range(8)]); near=np.minimum(near,skin.cKDTree(skin.F(q[:,0],q[:,1])).query(k['S'],distance_upper_bound=.4)[0])
            k['L']=np.minimum(k['L'],skin.GLASS_GAP+(skin.CUT-skin.GLASS_GAP)*np.clip((near-skin.R0)/(skin.R1-skin.R0),0,1)); k['G']=np.maximum(k['G'],skin.CUT+skin.GLASS*(near<.02))
        return k
    skin._skin=f
from scipy.ndimage import gaussian_filter,zoom
from PIL import Image
OUT=os.environ.get('COCKPIT_OUT',os.path.join(ROOT,'aircraft',TYPE,'cockpit')); TEX=OUT+'/textures'; REL='textures/'
def m(h,rough,metal=0.,alpha=1.,**k):
    d=dict(pbrMetallicRoughness=dict(baseColorFactor=[round(float(q),5) for q in lin(h)]+[alpha],metallicFactor=metal,roughnessFactor=rough),**k)
    if alpha<1: d['alphaMode']='BLEND'
    return d
_tm={}
def tile_mean(name):
    """mean linear reflectance of a detail tile, so that the colour given to t() is the real average colour of the finished surface"""
    if name not in _tm: a=np.asarray(Image.open(f'{TEX}/{name}_c.jpg').convert('RGB'))/255.; _tm[name]=float(np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).mean())
    return _tm[name]
def t(name,h,rough=1.,ns=1.,metal=0.):
    T=lambda s,**k: dict(tex=REL+name+s,**k); k_=1/tile_mean(name); return dict(pbrMetallicRoughness=dict(baseColorTexture=T('_c.jpg'),baseColorFactor=[round(min(1.,float(q)*k_),5) for q in lin(h)]+[1.],metallicRoughnessTexture=T('_r.jpg'),metallicFactor=metal,roughnessFactor=rough),normalTexture=T('_n.png',scale=ns))
NIT=lambda cd: cd/69000.                                                     # luminance unit of the renderer: 1.0 = 69 000 cd/m2
def e(h,k,base=0x101010,rough=.3): return m(base,rough,emissiveFactor=[round(float(q),4) for q in lin(h)],extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=k)))
def V(n,eye,yaw,pitch,fov): return dict(name=n,type='cockpit',eye=[float(q) for q in eye],yaw=yaw,pitch=pitch,fov=fov)
def L(n,pos,dir,cone,i,prop,col=(1.,.90,.76)): return dict(name=n,type='interior',pos=[round(float(v),4) for v in pos],dir=[float(v) for v in dir],cone=cone,color=list(col),intensity=i,prop=prop,pattern='steady',where='interior')
def begin():
    sc.node('Cockpit'); os.makedirs(TEX,exist_ok=True)
    if not os.path.exists(TEX+'/fabric_c.jpg') or '--tiles' in sys.argv: tiles.build(TEX)
def finish(own,suite,views,lights,defaults,eye):
    skin.clip(sc); print('geometry %.1fs'%(time.time()-T0))
    gone=[(n,k) for n,d in sc.nodes.items() for k,l in d.items() if not any(len(q.F) for q,_ in l)]
    if gone: print('outside the skin, nothing left of:',gone); assert '--loose' in sys.argv,'parts lie completely outside the skin'; [sc.nodes[n].pop(k) for n,k in gone]
    MT=dict(trim_side=t('plastic',0xA9A79E,1.,.8),trim_light=t('plastic',0xC2C0B6,1.05,.8),trim_grey=t('plastic',0x6E7274,1.,.8),trim_frame=t('plastic',0x85888A,1.,.8),glareshield=t('leather',0x1C1D1F,1.15,.9),soft_black=t('plastic',0x17191B,1.05,1.),
     seat_shell=t('plastic',0x8A8C8A,.85,.5),leather_dark=t('leather',0x24272A,.95,1.),grip_black=t('leather',0x17191B,.95,.8),fabric=t('fabric',0x4A5B70,1.,1.),sheepskin=t('sheep',0x6A6660,1.,1.),belt=t('fabric',0x22262B,.9,.8),carpet=t('carpet',0x3C3F44,1.,1.),floor_studs=t('studs',0x33373B,1.,1.),floor_metal=t('brushed',0x9A9DA0,1.1,1.,1.),pedal_pad=t('grille',0xA9ACAE,.9,1.,.0),grille=t('grille',0x4A525A,1.,1.),
     panel_plain=m(ck.PAN,.5),black_plastic=m(0x1A1C1E,.48),black_gloss=m(0x08090A,.10),du_frame=m(0x3A3F43,.45),metal=m(0xBFC1C3,.28,1.),metal_dark=m(0x5E6266,.38,1.),knob_ivory=m(0xCBC6B8,.42),knob_grey=m(0x9BA0A4,.45),knob_dark=m(0x202326,.5),switch_white=m(0xE6E3DA,.35),lever_ivory=m(0xD5D1C5,.38),cap_dark=m(0x16181A,.4),white_paint=m(0xE4E2DA,.45),guard_red=m(0xA81410,.32),guard_black=m(0x111214,.32),guard_clear=m(0xFFFFFF,.05,0.,.10),
     red_plastic=m(0xB4140F,.30),handle_red=m(0xA3120E,.34),handle_dark=m(0x1C0A09,.4),lever_black=m(0x1B1D1F,.40),brush_seal=m(0x0B0B0C,.95),rubber_black=m(0x101112,.72),needle_white=m(0xF4F2EA,.5),needle_amber=m(0xF0A020,.5),paper=m(0xE6E4DC,.8),lens_dark=m(0x0A0C12,.04),visor=m(0x14181C,.12),
     glass_instrument=m(0xFFFFFF,.03,0.,.05),dome_light=e(0xFFF1DC,NIT(3000),0xDADAD4,.4),flood_light=e(0xFFE9CC,NIT(700),0xC8C8C0,.4),lens_reading=e(0xFFEBD0,NIT(4000),0xC8C8C0,.2))
    MT.update(own())
    KIND={k:'metal' for k in('metal','metal_dark','floor_metal')}; KIND.update(rubber_black='rubber',glass_instrument='glass',guard_clear='glass')
    MATJ={k:dict(kind=v) for k,v in KIND.items()}; MATJ.update(dome_light=dict(kind='emissive',emissive_prop='cockpit/dome',emissive_scale=1.),flood_light=dict(kind='emissive',emissive_prop='cockpit/flood',emissive_scale=1.),lens_reading=dict(kind='emissive',emissive_prop='cockpit/map-l',emissive_scale=1.),legend_lit=dict(kind='emissive',emissive_prop='cockpit/lamp',emissive_scale=1.))
    used={k for n in sc.nodes.values() for k in n}
    for p in panels:
        T=lambda s: dict(tex=REL+p.name+s); MT[p.mat]=dict(pbrMetallicRoughness=dict(baseColorTexture=T('.png'),metallicRoughnessTexture=T('_r.jpg'),metallicFactor=0.,roughnessFactor=1.),emissiveTexture=T('_e.png'),emissiveFactor=[1,.93,.80],extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=NIT(30)))); MATJ[p.mat]=dict(kind='paint',emissive_prop='cockpit/integ-ovhd' if p.name in('overhead','ovhd_aft') else 'cockpit/integ',emissive_scale=1.)
    MT['legend_lit']=dict(pbrMetallicRoughness=dict(baseColorFactor=[.01,.01,.01,1],metallicFactor=0.,roughnessFactor=.35),emissiveTexture=dict(tex=REL+'annunciators.png'),emissiveFactor=[1,1,1],extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=NIT(300))))
    MT['legend_print']=dict(pbrMetallicRoughness=dict(baseColorTexture=dict(tex=REL+'annunciators.png'),metallicFactor=0.,roughnessFactor=.45))
    MT['compass_card']=dict(pbrMetallicRoughness=dict(baseColorTexture=dict(tex=REL+'compass.png'),metallicFactor=0.,roughnessFactor=.6),emissiveTexture=dict(tex=REL+'compass.png'),emissiveFactor=[1,.9,.75],extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=NIT(6)))); MATJ['compass_card']=dict(kind='paint',emissive_prop='cockpit/stby-compass',emissive_scale=1.)
    for d in displays: MT['screen_'+d['id']]=m(0x050506,.09,emissiveFactor=[1,1,1]); MATJ['screen_'+d['id']]=dict(kind='display:'+d['id'])
    # brightness relative to the current eye adaptation (like the displays): luminance = adaptive * prop * k / exposure
    for k,v in dict(legend_lit=.62,dome_light=1.6,flood_light=.8,lens_reading=1.6,compass_card=.16).items(): MATJ[k]['adaptive']=v
    for p in panels: MATJ[p.mat]['adaptive']=.34
    miss=used-set(MT); assert not miss,miss
    # ------------------------------------------------------------------ textures
    if '--notex' not in sys.argv:
        r=np.random.default_rng(5)
        for p in panels:
            a=np.asarray(p.S.makeImageSnapshot().convert(colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kUnpremul_AlphaType))[...,:3].astype(np.float32); H,W=a.shape[:2]; lo=gaussian_filter(r.standard_normal((H//16+2,W//16+2)),6); lo/=lo.std(); lo=zoom(lo,16,order=1)[:H,:W]; g=r.standard_normal((H,W)).astype(np.float32); g=gaussian_filter(g,.7); g/=g.std()
            lum=a.mean(2,keepdims=True); a*=(1+.012*lo[...,None]+.018*g[...,None]*(lum<150)); Image.fromarray(np.uint8(np.clip(a,0,255))).save(f'{TEX}/{p.name}.png',compress_level=6)
            b=np.asarray(p.E.makeImageSnapshot().convert(colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kUnpremul_AlphaType))[...,:3]; Image.fromarray(b).save(f'{TEX}/{p.name}_e.png',compress_level=6)
            h,w=H//2,W//2; sm=gaussian_filter(r.standard_normal((h//8+2,w//8+2)),3); sm/=sm.std(); sm=zoom(sm,8,order=1)[:h,:w]; f=gaussian_filter(r.standard_normal((h,w)).astype(np.float32),.8); f/=f.std(); R=np.clip(p.rough+.011*sm+.028*f,0.05,1); Image.fromarray(np.uint8(np.dstack([np.ones_like(R),R,0*R])*255)).save(f'{TEX}/{p.name}_r.jpg',quality=88)
        LIT.S.makeImageSnapshot().save(TEX+'/annunciators.png',skia.kPNG)
        SK=skia.Surface(2048,192); c=SK.getCanvas(); c.clear(skia.Color(14,15,16)); f=skia.Font(FONT,92); q=skia.Paint(Color=skia.Color(238,236,226),AntiAlias=True)
        for d in range(0,360,5): x=d/360*2048; c.drawRect(skia.Rect.MakeXYWH(x-2.5,192-(46 if d%10==0 else 28),5,46),q)
        for d in range(0,361,30): s='N' if d%360==0 else 'E' if d==90 else 'S' if d==180 else 'W' if d==270 else str(d//10); x=d/360*2048; c.drawString(s,x-f.measureText(s)/2,104,f,q)
        SK.makeImageSnapshot().save(TEX+'/compass.png',skia.kPNG); print('textures %.1fs'%(time.time()-T0))
    # ------------------------------------------------------------------ export
    NM={k for k,v in MT.items() if 'normalTexture' in v}
    write_glb(sc,OUT+'/cockpit.glb',{k:v for k,v in MT.items() if k in used},None,extras=dict(part=TYPE+' cockpit'),tan_mats=NM)
    nodes=set(sc.order); bad=[a['node'] for a in anims if a['node'] not in nodes]+[c['node'] for c in controls if c['node'] not in nodes]; assert not bad,bad[:20]
    json.dump(dict(eye=eye,animations=anims,materials={k:v for k,v in MATJ.items() if k in used},displays=dict(suite=suite,screens=displays),views=views,lights=lights,controls=controls,property_defaults=defaults),open(OUT+'/cockpit.json','w'),separators=(',',':'))
    tr=sc.tris(); print('%d nodes %d tris, %d anims, %d controls, %d panels, %d materials, %.1f MB glb, %.1fs'%(len(tr),sum(tr.values()),len(anims),len(controls),len(panels),len(used),os.path.getsize(OUT+'/cockpit.glb')/1e6,time.time()-T0)); print(sorted(((v,k) for k,v in tr.items()),reverse=True)[:14])
    by={}
    for n in sc.nodes.values():
        for k,l in n.items(): by[k]=by.get(k,0)+sum(len(q.F) for q,_ in l)
    print(sorted(((v,k) for k,v in by.items()),reverse=True)[:24]); print('annunciator sheet used to line',LIT.y+LIT.row,'of',LIT.H,'| texture pixels %.1f million'%(sum(p.W*p.H for p in panels)/1e6))
    ext=ROOT+f'/aircraft/{TYPE}/model/exterior.glb'
    if os.path.exists(ext): skin.check(OUT+'/cockpit.glb',ext,strict='--loose' not in sys.argv)                           # worst penetration through the real outside mesh, stops with an error
