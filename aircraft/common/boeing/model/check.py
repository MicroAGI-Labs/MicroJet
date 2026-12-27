"""Checks of a finished exterior:   python check.py b737-800 [out folder for the pictures]
1. published dimensions, measured in exterior.glb   2. outline of the model against Boeing's three-view drawing, with pictures (grey = model, red = drawing)
3. every animated node exists, every property is one the program knows or INTERFACES.md lists   4. mesh faults: degenerate triangles, texture coordinates, normals   5. node names for damage.json"""
import json, os, re, struct, sys, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.normpath(os.path.join(HERE,'../../../..')); T=sys.argv[1] if len(sys.argv)>1 else 'b737-800'; os.environ['AC_TYPE']=T; OUT=sys.argv[2] if len(sys.argv)>2 else os.path.join(ROOT,'shots/bo/ext'); sys.path[:0]=[HERE,os.path.dirname(HERE)]
from softview import Model; MODEL=os.path.join(ROOT,'aircraft',T,'model'); J=json.load(open(MODEL+'/exterior.json')); bad=0
#           length, span, height, wheelbase, track, tailplane span, body width: published (airport planning documents)
PUB={'b737-800':dict(length=39.47,span=35.79,height=12.55,base=15.60,track=5.72,hspan=14.35,width=3.76),'b777-300er':dict(length=73.86,span=64.80,height=18.545,base=31.22,track=10.97,hspan=21.53,width=6.20),
     'b787-9':dict(length=62.81,span=60.12,height=16.95,base=25.83,track=9.80,hspan=19.81,width=5.75),'b747-400':dict(length=70.67,span=64.92,height=19.41,base=24.07,track=11.0,hspan=22.17,width=6.50),
     'b757-200':dict(length=47.32,span=38.05,height=13.56,base=18.29,track=7.32,hspan=15.21,width=3.76),'b767-300er':dict(length=54.94,span=47.57,height=15.85,base=22.76,track=9.30,hspan=18.62,width=5.03),'b727-200':dict(length=46.69,span=32.92,height=10.36,base=19.28,track=5.72,hspan=10.90,width=3.76)}[T]
DZ={'b737-800':(3.509,3.37,.061),'b777-300er':(6.6161,10.179,0.),'b787-9':(5.4718,5.111,0.),'b747-400':(6.314,5.72,0.),'b757-200':(4.187,4.357,0.),'b767-300er':(4.808,4.52,0.),'b727-200':(3.454,3.454,0.)}[T]                       # offsets of the drawing: z of side view, z of front view, y of plan view
XL=max(40.5,PUB['length']+1.5); HB=max(18.5,PUB['span']/2+.8); Z1=max(9.8,PUB['height']-3.); Z0=-4. if XL<41 else -7.; HT={'b777-300er':.31,'b787-9':.14,'b747-400':.15}.get(T,.10)                      # 777, 787: the manual gives a range over the loading (18.24 to 18.85, 16.81 to 17.09 m): its middle, tolerance half the range
class Glb:
    def __init__(s,f):
        b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; s.j=json.loads(b[20:20+n]); s.b=np.frombuffer(b,np.uint8,-1,28+n)
    def acc(s,i):
        a=s.j['accessors'][i]; w=s.j['bufferViews'][a['bufferView']]; t=np.dtype({5126:'f4',5122:'i2',5123:'u2',5125:'u4',5120:'i1',5121:'u1'}[a['componentType']]); k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; st=w.get('byteStride',0) or t.itemsize*k; o=w.get('byteOffset',0)+a.get('byteOffset',0)
        i=np.arange(a['count'])[:,None]*st+np.arange(t.itemsize*k)+o; v=s.b[i].reshape(-1).view(t).reshape(-1,k).astype(np.float64); return v/np.iinfo(t).max if a.get('normalized') else v
G=Glb(MODEL+'/exterior.glb'); nodes={}; tri=0; faults=dict(degenerate=0,nan=0,uv=0,normal=0); big=[]
for nd in G.j['nodes']:
    if 'mesh' not in nd: continue
    q=[]
    for p in G.j['meshes'][nd['mesh']]['primitives']:
        P=G.acc(p['attributes']['POSITION'])*nd.get('scale',[1]*3)+nd.get('translation',[0]*3); I=G.acc(p['indices']).astype(int).reshape(-1,3); a=np.linalg.norm(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]),axis=1)/2; tri+=len(I); faults['degenerate']+=int((a<1e-11).sum()); faults['nan']+=int((~np.isfinite(P)).sum())
        N=G.acc(p['attributes']['NORMAL']); l=np.linalg.norm(N,axis=1); faults['normal']+=int((np.abs(l-1)>.05).sum()); fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); w=(fn*(N[I].sum(1))).sum(1); big.append((nd['name'],G.j['materials'][p['material']]['name'],float(a[(w<0)&(a>1e-8)].sum()),float(a.sum())))
        if 'TEXCOORD_0' in p['attributes']: U=G.acc(p['attributes']['TEXCOORD_0']); faults['uv']+=int((~np.isfinite(U)).sum())
        if 'wick' not in G.j['materials'][p['material']]['name']: q.append((P,I))
    nodes[nd['name']]=q
pts=lambda *k: np.concatenate([P for n,q in nodes.items() if any(re.fullmatch(x,n) for x in k) for P,_ in q])
def row(t,v,p,tol):
    global bad; ok=abs(v-p)<=tol; bad+=not ok; print(f'  {t:34s} {v:8.3f}  published {p:7.2f}  difference {1000*(v-p):6.0f} mm  {"" if ok else "<-- OUTSIDE"}')
print(T,tri,'triangles',len(nodes),'nodes'); g=J['gear']; A=pts('(?!.*(Mast|Wick)).*'); big_=pts('Fuselage','Fin','Rudder','Stab.*','Elevator.*'); zg=pts('MainWheel.*')[:,2].min(); n_=np.array(g['nose']['axle_extended']); m_=np.array(g['main']['axle_extended'])
row('length, nose to rearmost surface',big_[:,0].max()-big_[:,0].min(),PUB['length'],.06); row('span',np.ptp(pts('WingR','WingL')[:,1]),PUB['span'],.05); row('wheelbase',m_[0]-n_[0],PUB['base'],.03); row('track',2*m_[1],PUB['track'],.03); row('span of the tailplane',np.ptp(pts('Stab.*','Elevator.*')[:,1]),PUB['hspan'],.06); F=pts('Fuselage'); i=(F[:,0]>.18*PUB['length'])&(F[:,0]<.23*PUB['length']); row('width of the body',np.ptp(F[i,1]),PUB['width'],.03)
import shape; S=shape.Shape(T); xt=pts('Fin','Rudder'); top=xt[np.argmax(xt[:,2])]; row('height of the fin over the ground',top[2]-S.ground(top[0]),PUB['height'],HT)
for nm,k in (('nose','NoseWheel[LR]'),('main','MainWheel.*'),*([('body','BodyWheel.*')] if 'body' in g else [])): w=pts(k); print(f'  {nm} tyres: lowest point z {w[:,2].min():.3f}, diameter {np.ptp(w[:,2]):.3f} m')
f=f'{ROOT}/aircraft/{T}/fdm/fdm.json'
if os.path.exists(f):
    fg=json.load(open(f))['gear']
    for k in [k for k in ('nose','main','body') if k in g]: d=np.abs(np.array(fg[k]['axle_extended'])-g[k]['axle_extended']).max(); print(f'  {k} axle, struts extended: model {g[k]["axle_extended"]}, flight model {fg[k]["axle_extended"]}', '' if d<.003 else '<-- DIFFERENT'); bad+=d>=.003
# ---- outline against the drawing
from PIL import Image, ImageDraw; from scipy.ndimage import distance_transform_edt as edt
V=json.load(open(os.path.join(os.path.dirname(HERE),'trace',T+'.json'))); os.makedirs(OUT,exist_ok=True); PX=100 if XL<41 else 60
skip='.*Blur.*|.*Glass.*|CabinWindows|Wick.*'; gear='.*(Gear|Wheel|Torque|Drag|Lock|Stay|Retract).*'
def drawn(n):
    """how far wheels and pistons stand higher in the drawing (round tyres on the ground) than with the struts extended"""
    if not re.fullmatch('.*(Wheel|Piston|TorqueLower|Brake|Bogie|PitchTrim).*',n): return 0.
    k='nose' if n.startswith('Nose') else 'body' if n.startswith('Body') else 'main'; return WH.get(k,float(S.ground(g[k]['axle_extended'][0])))+g[k]['tyre_radius']-g[k]['axle_extended'][2]
WH={'b787-9':dict(nose=-4.760,main=-5.141),'b747-400':dict(nose=-5.757,main=-5.760,body=-5.760)}.get(T,{})                                   # lowest points of the wheels as drawn (787: measured on its side view)
def mask(ax,keep,b):
    w,h=int((b[2]-b[0])*PX),int((b[3]-b[1])*PX); im=Image.new('L',(w,h)); d=ImageDraw.Draw(im)
    for n,q in nodes.items():
        if not keep(n): continue
        for P,I in q:
            u=((P+[0,0,drawn(n)])[:,ax]-b[:2])*PX; u[:,1]=h-u[:,1]; t=u[I]; ar=np.abs((t[:,1,0]-t[:,0,0])*(t[:,2,1]-t[:,0,1])-(t[:,2,0]-t[:,0,0])*(t[:,1,1]-t[:,0,1])); [d.polygon([tuple(p) for p in c],fill=255) for c in t[ar>.05]]
    return np.asarray(im)>0
def compare(nm,ax,shift,b,keep=lambda n: not re.fullmatch(skip,n)):
    """distance from the outer line of the drawing to the edge of the model's silhouette"""
    m=mask(ax,keep,b); h,w=m.shape; d=np.where(m,edt(m),edt(~m))/PX; im=Image.fromarray(np.where(m,205,255).astype(np.uint8)).convert('RGB'); g=ImageDraw.Draw(im); dm=Image.new('L',(w,h)); gd=ImageDraw.Draw(dm)
    for q in [q for q in V[nm] if not (nm=='front' and min(p_[1] for p_ in q)>10.5 and T=='b727-200') and not (len(q)==2 and abs(q[1][0]-q[0][0])>(8 if nm=='side' else 1.5) and nm!='plan' and abs(q[1][1]-q[0][1])<.03*abs(q[1][0]-q[0][0]) and min(q[0][1],q[1][1])<.65)]: p=[((x-shift[0]-b[0])*PX,h-(y-shift[1]-b[1])*PX) for x,y in q]; g.line(p,fill=(205,20,30),width=2); gd.line(p,fill=255,width=1)
    im.save(f'{OUT}/chk_{T}_{nm}.png'); L=np.asarray(dm)>0; e=[]
    for M_ in (L,L[::-1]):                                                    # first and last drawn point of every column = outline of the drawing
        c=np.where(M_.any(0))[0]; r=M_.argmax(0)[c]; D_=d if M_ is L else d[::-1]; e.append(D_[r,c]); k=int(e[-1].argmax()); wo=[] if M_ is L else wo; wo.append((e[-1][k],b[0]+c[k]/PX,b[1]+((h-r[k]) if M_ is L else r[k])/PX))
    e=np.concatenate(e); print(f'  {nm:6s} outline: median {1000*np.median(e):4.0f} mm, 90 % within {1000*np.percentile(e,90):4.0f} mm, 98 % within {1000*np.percentile(e,98):4.0f} mm, largest {1000*e.max():4.0f} mm at',tuple(round(float(v),2) for v in max(wo)[1:])); return d,L
print(' outline of the drawing against the silhouette of the model (gear down, wheels at the drawn height, 1 pixel = %d mm)'%(1000/PX)); compare('side',[0,2],(0,DZ[0]),(-.5,Z0,XL,Z1)); compare('front',[1,2],(0,DZ[1]),(-HB,Z0,HB,Z1)); compare('plan',[0,1],(0,-DZ[2]),(-.5,-HB,XL,HB))
# ---- names and properties
miss=[a['node'] for a in J['animations'] if a['node'] not in nodes and a['node'] not in {n['name'] for n in G.j['nodes']}]; bad+=len(miss); print('  animations',len(J['animations']),'nodes missing',miss); ref=set()
for t in ('a330-300','a350-900','a380-800'):
    f=f'{ROOT}/aircraft/{t}/model/exterior.json'
    if os.path.exists(f): R=json.load(open(f)); ref|={a['prop'] for a in R['animations']}|{l['prop'] for l in R['lights']}|{v['emissive_prop'] for v in R['materials'].values() if 'emissive_prop' in v}
mine={a['prop'] for a in J['animations']}|{l['prop'] for l in J['lights']}|{v['emissive_prop'] for v in J['materials'].values() if 'emissive_prop' in v}; print('  properties the Airbus types do not have:',sorted(p for p in mine-ref if not re.match(r'eng/\d/',p)))
# ---- turning parts: the middle of fans, spinners and wheels lies on the axis they turn about
off={}
for q in J['animations']:
    if q['type']!='spin' or q['node'] not in nodes: continue
    P=np.vstack([p[0] for p in nodes[q['node']]]); ax=np.array(q['axis'],float); ax/=np.linalg.norm(ax); r=P-np.array(q['pivot'],float); r=r-np.outer(r@ax,ax); b=np.cross(ax,[.31,.77,.55]); b/=np.linalg.norm(b); c=np.cross(ax,b); u=r@b; v=r@c; off[q['node']]=float(np.hypot(u.max()+u.min(),v.max()+v.min())/2)
w={k:round(1000*v) for k,v in off.items() if v>(.04 if 'Fan' in k else .012)}; bad+=len(w); print(f"  turning parts: {len(off)}, largest distance of the middle from the axis {1000*max(off.values()):.0f} mm",f'<-- {w}' if w else '')
print('  mesh faults',faults); w=[(n,m,round(a,4),round(100*a/t,2)) for n,m,a,t in big if a>.002 and a/t>.002]; print('  faces against their normals:',w or 'none'); print('  names for damage:',[k for k in ('Fuselage','CockpitGlass','CabinWindows','Fin','Rudder','WingL','WingR','StabL','StabR','ElevatorL','ElevatorR','Nacelle1','Pylon1','Fan1','FanBlur1','Spinner1','TRSleeve1','MainGearLegL','MainGearPistonL','MainWheelL1','MainWheelL2','NoseGearLeg','NoseGearSteer','NoseGearPiston','NoseWheelL',*(('NoseGearDoorL','MainGearHingedDoorL') if 'NoseGearDoorAftL' not in nodes else ('NoseGearDoorAftL','NoseGearDoorFwdL','MainGearHingedDoorL','MainGearDoorL','MainGearDoorLegL',*(('MainGearBogieL',) if 'bogie_axle' in g['main'] else ()))),'FlapInbdL','FlapOutbdL','AileronOutbdL','Slat1L','Spoiler1L','Wiper_l','WiperBlade_l') if k not in nodes] or 'all there'); print('RESULT','OK' if not bad else f'{bad} outside')
