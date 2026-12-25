"""Towbarless pushback tug, placed at the nose gear of an aircraft package:  tug.py aircraft/<id>   -> model/tug.glb and model/tug.json (merged into aircraft.json by tools/merge_aircraft.py)
Its cradle holds the nose wheels; it turns with the nose gear (ground/tug-steer-deg) and is shown while ground/tug is on."""
import sys,os,json; R=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(R,'../../a350-900/model/src')); from geom import *; import numpy as np
d=sys.argv[1]; f=json.load(open(f'{d}/fdm/fdm.json')); g=(f.get('fdm') or f)['gear']['nose']; X,_,Z=g['axle_extended']; G=Z-g['tyre_radius']                   # nose gear position, ground height at zero strut travel
s=Scene(); s.node('Tug'); add=lambda mat,m:s.add('Tug',mat,m)
# local axes: u ahead of the nose gear (towards the aircraft's nose and beyond), v right, h above the ground
plan=lambda o,h0,h1,bev=.04:prism([(X-u,v) for u,v in o][::-1],G+h0,G+h1,bev=bev)
side=lambda o,v0,v1,bev=.03:prism([(X-u,G+h) for u,h in o],-v1,-v0,ex=(1,0,0),ey=(0,0,1),ez=(0,-1,0),bev=bev)
def both(mat,fn):
    for k in(-1,1): add(mat,fn(k))
rr=lambda u0,u1,v0,v1,r:[(p[0],p[1]) for p in rrect((u0+u1)/2,(v0+v1)/2,u1-u0,v1-v0,r)]
add('tug_white',plan(rr(1.35,8.9,-1.62,1.62,.35),.36,1.02)); add('tug_yellow',plan(rr(1.30,8.95,-1.66,1.66,.36),.50,.66)); add('tug_dark',plan(rr(1.6,8.6,-1.3,1.3,.2),.24,.40))
add('tug_white',side([(1.5,1.0),(5.6,1.0),(5.6,1.22),(5.2,1.34),(1.9,1.30),(1.5,1.12)],-1.35,1.35)); add('tug_dark',plan(rr(2.2,4.9,-.9,.9,.08),1.30,1.345,.01))
for u in np.arange(2.45,4.8,.24): add('tug_white',plan([(u,-.8),(u+.1,-.8),(u+.1,.8),(u,.8)],1.34,1.36,.004))                                                       # grille
both('tug_white',lambda k:plan(rr(-1.75,1.6,min(.80*k,1.55*k),max(.80*k,1.55*k),.12),.30,.86)); both('tug_yellow',lambda k:plan(rr(-1.78,1.4,min(1.52*k,1.575*k),max(1.52*k,1.575*k),.02),.50,.66,.008))
add('tug_dark',plan([(-1.35,-.95),(-.98,-.95),(-.98,.95),(-1.35,.95)],.16,.52)); add('tug_dark',plan([(.62,-.95),(1.0,-.95),(1.0,.95),(.62,.95)],.16,.62)); add('tug_dark',plan([(-1.0,-.85),(.7,-.85),(.7,.85),(-1.0,.85)],.03,.07,.01))      # cradle
cab=[(5.75,1.0),(8.35,1.0),(8.45,1.35),(8.0,2.10),(7.75,2.18),(6.0,2.18),(5.8,2.05)]; add('tug_white',side(cab,-1.38,1.38,.05))
for k in(-1,1): add('tug_glass',side([(6.05,1.42),(8.18,1.42),(7.88,2.0),(6.05,2.0)],min(1.372*k,1.392*k),max(1.372*k,1.392*k),.004)); add('tug_white',side([(6.95,1.35),(7.05,1.35),(7.05,2.05),(6.95,2.05)],min(1.38*k,1.40*k),max(1.38*k,1.40*k),.004))
W=lambda a,b,w,m:add(m,beam(((X-a[0]),0,G+a[1]),((X-b[0]),0,G+b[1]),w,.03,up=(np.array([-(b[1]-a[1]),0,-(b[0]-a[0])])/np.hypot(b[0]-a[0],b[1]-a[1]))))
W((8.415,1.43),(8.035,2.06),2.45,'tug_glass'); W((5.755,1.42),(5.785,2.0),2.45,'tug_glass')
for u in(2.55,7.35):
    for k in(-1,1):
        v=1.51*k; add('tug_tyre',lathe((X-u,v-.24*k,G+.58),(X-u,v+.24*k,G+.58),[(0,.34),(0,.50),(.05,.57),(.12,.58),(.36,.58),(.43,.57),(.48,.50),(.48,.34)],36)); add('tug_rim',lathe((X-u,v-.2*k,G+.58),(X-u,v+.22*k,G+.58),[(0,.0),(0,.33),(.40,.33),(.42,.31),(.34,.28),(.30,.12),(.36,.10),(.36,.0)],28))
        add('tug_dark',side([(u-.72,.42),(u+.72,.42),(u+.66,.98),(u+.40,1.24),(u-.40,1.24),(u-.66,.98)],min(1.19*k,1.23*k),max(1.19*k,1.23*k),.01))
for k in(-1,1):
    add('tug_lamp',plan(rr(8.93,8.975,min(1.05*k,1.35*k),max(1.05*k,1.35*k),.015),.74,.90,.008)); add('tug_red',plan(rr(-1.79,-1.755,min(1.0*k,1.3*k),max(1.0*k,1.3*k),.012),.66,.76,.006))
    add('tug_dark',tube([(X-5.9,1.30*k,G+1.05),(X-5.65,1.45*k,G+1.5),(X-5.65,1.45*k,G+1.95)],.018,8))
add('tug_dark',cyl((X-6.4,0,G+2.17),(X-6.4,0,G+2.22),.11)); add('tug_beacon',cyl((X-6.4,0,G+2.22),(X-6.4,0,G+2.37),.085,.07)); add('tug_dark',plan(rr(6.15,7.7,-1.0,1.0,.1),2.17,2.20,.008))
m=lambda c,r,k=0.,**o:dict(pbrMetallicRoughness=dict(baseColorFactor=[*c,1],roughnessFactor=r,metallicFactor=k),**o); em=lambda c,k:dict(emissiveFactor=list(c),extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=k)))
M=dict(tug_white=m((.74,.76,.77),.36),tug_yellow=m((.80,.42,.02),.40),tug_dark=m((.045,.048,.052),.6),tug_glass=m((.012,.016,.02),.05),tug_tyre=m((.03,.03,.032),.85),tug_rim=m((.62,.64,.66),.4),tug_lamp=m((.9,.92,.95),.1,**em((1,.95,.85),6)),tug_red=m((.5,.02,.02),.3),tug_beacon=m((.9,.35,.02),.2,**em((1,.45,.05),14)))
write_glb(s,f'{d}/model/tug.glb',M,None)
json.dump(dict(models=[dict(file='model/tug.glb',where='exterior')],
  animations=[dict(node='Tug',type='visible',prop='ground/tug',min=.5,max=2),dict(node='Tug',type='rotate',axis=[0,0,-1],pivot=[X,0,0],prop='ground/tug-steer-deg',factor=1.0),dict(node='Tug',type='translate',axis=[0,0,1],prop='gear/nose/compression-m',factor=1.0)],
  materials={k:dict(kind='emissive',emissive_prop='ground/tug',emissive_scale=1.0) if k in('tug_beacon','tug_lamp') else dict(kind='rubber' if k=='tug_tyre' else 'paint') for k in M}),open(f'{d}/model/tug.json','w'))
print(s.tris())
