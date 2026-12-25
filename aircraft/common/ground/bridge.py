"""Boarding bridge that fits an aircraft package:  bridge.py aircraft/<id>   -> model/bridge.glb and model/bridge.json (merged into aircraft.json by tools/merge_aircraft.py)
The floor is at the sill of the door given in package.json ("poses"."parked"."door"). The game places it (Taxi.mm): origin = rotunda on the ground, x along the tunnel to the cab, y left of that, z up.
ground/bridge-ext moves the tunnels out (0..20 m), ground/bridge-cab-deg turns the cab, ground/bridge-fix-deg keeps the walkway to the terminal still, ground/bridge-lit is the light inside at night."""
import sys,os,json; R=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(R,'../../a350-900/model/src')); from geom import *; import numpy as np
d=sys.argv[1]; p=json.load(open(f'{d}/package.json'))['poses']['parked']; F=p['height_m']+p['door']['sill_z']-.02
s=Scene(); s.node('Bridge'); s.node('BridgeFixed','Bridge'); s.node('BridgeB','Bridge'); s.node('BridgeC','Bridge'); s.node('BridgeCab','BridgeC')
box=lambda n,mat,x0,x1,y0,y1,z0,z1,bev=.02: s.add(n,mat,prism([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,bev=bev))
side=lambda n,mat,o,y0,y1,bev=.01: s.add(n,mat,prism(o,-y1,-y0,ex=(1,0,0),ey=(0,0,1),ez=(0,-1,0),bev=bev))          # outline in x and height
def tunnel(n,x0,x1,w,z0,z1):
    """box with corrugated sides, a band of windows, roof edge and a floor frame"""
    h=w/2; box(n,'bridge_wall',x0,x1,-h,h,z0,z1); box(n,'bridge_dark',x0+.02,x1-.02,-h+.12,h-.12,z0-.16,z0,.01); box(n,'bridge_trim',x0-.02,x1+.02,-h-.05,h+.05,z1-.14,z1+.05)
    box(n,'bridge_trim',x0-.02,x1+.02,-h-.05,h+.05,z0-.03,z0+.13)
    N=max(2,int(round((x1-x0-.5)/1.42))); L=(x1-x0-.5)/N
    for k in range(N):
        a=x0+.25+k*L
        for y in(-1,1):
            box(n,'bridge_win',a+.09,a+L-.09,min(y*(h-.02),y*(h+.012)),max(y*(h-.02),y*(h+.012)),z0+1.02,z0+1.98,.004)
            for i in range(5): u=a+.14+i*(L-.28)/4; box(n,'bridge_wall',u-.05,u+.05,min(y*h,y*(h+.03)),max(y*h,y*(h+.03)),z0+.16,z0+.94,.008)
            box(n,'bridge_trim',a-.045,a+.045,min(y*h,y*(h+.05)),max(y*h,y*(h+.05)),z0+.13,z1-.14,.008)
    for y in(-1,1): box(n,'bridge_trim',x1-.05,x1+.03,min(y*(h-.02),y*(h+.07)),max(y*(h-.02),y*(h+.07)),z0-.05,z1+.07)
# rotunda, its column and the walkway into the terminal
box('BridgeFixed','bridge_wall',-16,-1.0,-1.5,1.5,F-.12,F+2.78); box('BridgeFixed','bridge_trim',-16,-1.0,-1.56,1.56,F+2.66,F+2.85); box('BridgeFixed','bridge_trim',-16,-1.0,-1.56,1.56,F-.16,F+.05)
for k in range(9):
    for y in(-1,1): box('BridgeFixed','bridge_win',-15.6+k*1.6,-14.2+k*1.6,min(y*1.48,y*1.512),max(y*1.48,y*1.512),F+.95,F+2.0,.004)
C=lambda n,mat,x,y,z0,z1,r,r1=None,k=36: s.add(n,mat,cyl((x,y,z0),(x,y,z1),r,r1,k))
C('BridgeFixed','bridge_wall',0,0,F-.14,F+2.86,1.92,k=56); C('BridgeFixed','bridge_trim',0,0,F+2.86,F+3.0,2.0,1.9,56); C('BridgeFixed','bridge_trim',0,0,F-.34,F-.10,1.99,1.99,56)
C('BridgeFixed','bridge_dark',0,0,F-.75,F-.34,.75,1.5); C('BridgeFixed','bridge_steel',0,0,.2,F-.7,.46); C('BridgeFixed','bridge_concrete',0,0,-.5,.22,1.15,1.1)
# telescoping tunnels
tunnel('Bridge',1.2,13.2,2.44,F-.02,F+2.42); tunnel('BridgeB',2.0,14.0,2.72,F-.12,F+2.56); tunnel('BridgeC',2.8,14.8,3.0,F-.22,F+2.70)
# drive carriage below the outer tunnel
X=12.3
for y in(-1,1):
    box('BridgeC','bridge_steel',X-.24,X+.24,min(y*1.62,y*2.06),max(y*1.62,y*2.06),.95,F+.75); box('BridgeC','bridge_yellow',X-.17,X+.17,min(y*1.69,y*1.99),max(y*1.69,y*1.99),.80,1.6)
    for q in(-1,1):
        yc=y*1.05+q*.27; s.add('BridgeC','bridge_tyre',lathe((X,yc-.2,.52),(X,yc+.2,.52),[(0,.30),(0,.45),(.05,.51),(.11,.52),(.29,.52),(.35,.51),(.40,.45),(.40,.30)],32)); s.add('BridgeC','bridge_steel',lathe((X,yc-.17,.52),(X,yc+.17,.52),[(0,.0),(0,.31),(.34,.31),(.34,.0)],24))
box('BridgeC','bridge_steel',X-.22,X+.22,-2.1,2.1,F-.72,F-.38); box('BridgeC','bridge_yellow',X-.30,X+.30,-2.1,2.1,.86,1.16); box('BridgeC','bridge_dark',X-.45,X+.45,-.5,.5,.45,1.0); box('BridgeC','bridge_trim',5.2,7.4,-.75,.75,F-1.05,F-.38,.05)
# service stairs on the far side of the aircraft (right of the direction to the cab)
box('BridgeC','bridge_steel',12.7,13.9,-2.65,-1.5,F-.10,F-.02); n=int(round(F/.19)); r=F/n; g=.235
for k in range(1,n): box('BridgeC','bridge_steel',12.7-k*g,12.7-(k-1)*g+.02,-2.6,-1.85,F-k*r-.05,F-k*r-.012,.004)
for y in(-2.63,-1.84): side('BridgeC','bridge_yellow',[(12.72,F-.02),(12.72,F-.26),(12.72-n*g,.04-.1),(12.72-n*g,.16)],y-.02,y+.02); side('BridgeC','bridge_steel',[(12.72,F+.98),(12.72,F+.93),(12.72-(n-1)*g,1.03),(12.72-(n-1)*g,1.08)],y-.018,y+.018,.004)
for y in(-2.63,-1.84):
    for k in range(0,n,4): x=12.7-k*g; box('BridgeC','bridge_steel',x-.02,x+.02,y-.02,y+.02,F-k*r-.05,F-k*r+.95,.003)
box('BridgeC','bridge_steel',13.86,13.9,-2.65,-1.5,F+.9,F+.95,.004); box('BridgeC','bridge_steel',12.7,13.9,-2.65,-2.61,F+.9,F+.95,.004)
# cab: round body, front with folding canopy (local +x of the cab after its rotation)
Q=16.2; E=2.95; C('BridgeCab','bridge_wall',Q,0,F-.24,F+2.78,1.95,k=56); C('BridgeCab','bridge_trim',Q,0,F+2.78,F+2.92,2.02,1.92,56); C('BridgeCab','bridge_trim',Q,0,F-.44,F-.2,2.0,2.0,56)
box('BridgeCab','bridge_wall',Q+.2,Q+2.1,-1.85,1.85,F-.22,F+2.80); box('BridgeCab','bridge_trim',Q+.2,Q+2.14,-1.90,1.90,F+2.74,F+2.90); box('BridgeCab','bridge_dark',Q+.2,Q+2.55,-1.3,1.3,F-.30,F-.06)
for y in(-1,1): box('BridgeCab','bridge_win',Q+.7,Q+1.85,min(y*1.83,y*1.862),max(y*1.83,y*1.862),F+.9,F+2.2,.004)
for k in range(5):   # bellows
    a=Q+2.1+k*(E-2.1)/5; b=a+(E-2.1)/5-.03; o=.05*(k%2)
    for y in(-1,1): box('BridgeCab','bridge_canopy',a,b,min(y*(1.42-o),y*(1.72+o)),max(y*(1.42-o),y*(1.72+o)),F-.1,F+2.72,.03)
    box('BridgeCab','bridge_canopy',a,b,-1.72-o,1.72+o,F+2.46,F+2.78+o,.03)
box('BridgeCab','bridge_lit',Q+1.6,Q+1.95,-1.0,1.0,F+2.40,F+2.46,.004); box('BridgeCab','bridge_yellow',Q+2.5,Q+2.62,-1.25,1.25,F-.14,F-.04,.01)
C('BridgeCab','bridge_dark',Q-.2,1.2,F+2.92,F+3.02,.12); C('BridgeCab','bridge_beacon',Q-.2,1.2,F+3.02,F+3.18,.09,.07)
m=lambda c,r,k=0.,**o:dict(pbrMetallicRoughness=dict(baseColorFactor=[*c,1],roughnessFactor=r,metallicFactor=k),**o); em=lambda c,k:dict(emissiveFactor=list(c),extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=k)))
M=dict(bridge_wall=m((.62,.64,.65),.45),bridge_trim=m((.30,.32,.34),.5),bridge_dark=m((.05,.053,.057),.7),bridge_steel=m((.42,.44,.46),.45,.3),bridge_yellow=m((.80,.45,.02),.5),bridge_concrete=m((.40,.39,.37),.9),bridge_tyre=m((.03,.03,.032),.88),
 bridge_canopy=m((.035,.037,.04),.92),bridge_win=m((.02,.026,.03),.08,**em((1,.86,.66),1)),bridge_lit=m((.8,.8,.78),.4,**em((1,.93,.82),3)),bridge_beacon=m((.9,.35,.02),.2))
write_glb(s,f'{d}/model/bridge.glb',M,None); A=lambda node,t,prop,**k:dict(node=node,type=t,prop=prop,**k)
json.dump(dict(models=[dict(file='model/bridge.glb',where='exterior')],animations=[A('Bridge','visible','ground/bridge',min=.5,max=2),A('BridgeFixed','rotate','ground/bridge-fix-deg',axis=[0,0,1],pivot=[0,0,0],factor=1.0),
  A('BridgeB','translate','ground/bridge-ext',axis=[1,0,0],factor=.5),A('BridgeC','translate','ground/bridge-ext',axis=[1,0,0],factor=1.0),A('BridgeCab','rotate','ground/bridge-cab-deg',axis=[0,0,1],pivot=[Q,0,0],factor=1.0)],
  materials={k:dict(kind='emissive',emissive_prop='ground/bridge-lit',emissive_scale=1.0) if k in('bridge_win','bridge_lit') else dict(kind='rubber' if k in('bridge_tyre','bridge_canopy') else 'paint') for k in M}),open(f'{d}/model/bridge.json','w'))
print(sum(s.tris().values()),'triangles')
