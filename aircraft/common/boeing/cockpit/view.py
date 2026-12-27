"""Pictures of the finished flight deck without the graphics chip.   view.py <out.png> <columns> "view name or eye x y z|at x y z|fov|prop=value ... +l (all lamps lit) -Node|WxH" ...
Uses ../model/softview.py with the animations of cockpit.json; lit legends and screens are drawn bright (the screens as grey test cards with their names), daylight comes from the left ahead."""
import json,os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(HERE+'/../../../..'); sys.dont_write_bytecode=True
sys.path[:0]=[HERE+'/../model',ROOT+'/aircraft/a350-900/model/src']
import numpy as np,softview as sv
from PIL import Image,ImageDraw,ImageFont
D=os.environ.get('COCKPIT',ROOT+'/aircraft/b737-800/cockpit'); J=json.load(open(D+'/cockpit.json')); os.environ.setdefault('MAXTEX','4096')
md=sv.Model(D,'cockpit'); md.js=J; mats=md.g.j['materials']; sizes={d['id']:d['size'] for d in J['displays']['screens']}
def card(id):
    w,h=sizes[id]; k=min(1.,512/max(w,h)); im=Image.new('RGBA',(int(w*k),int(h*k)),(10,14,20,255)); d=ImageDraw.Draw(im); W,H=im.size; f=ImageFont.truetype(ROOT+'/data/fonts/'+sorted(q for q in os.listdir(ROOT+'/data/fonts') if q.endswith(('.ttf','.otf')))[0],max(10,int(H*.16))) if os.path.isdir(ROOT+'/data/fonts') else None
    d.rectangle([2,2,W-3,H-3],outline=(90,200,120,255),width=2); d.line([0,0,W,H],fill=(40,70,60,255)); d.line([0,H,W,0],fill=(40,70,60,255)); d.text((W/2,H/2),id,fill=(240,240,240,255),anchor='mm',font=f); a=np.ascontiguousarray(np.asarray(im)); md.keep.append(a); md.T.append((a.ctypes.data,a.shape[1],a.shape[0])); return len(md.T)-1
def tex(uri):
    a=np.ascontiguousarray(np.asarray(Image.open(D+'/'+uri).convert('RGBA'))); md.keep.append(a); md.T.append((a.ctypes.data,a.shape[1],a.shape[0])); return len(md.T)-1
em=md.g.j
for i,m in enumerate(mats):
    n=m['name']; q=list(md.M[i])
    if n.startswith('screen_'): q[0]=(1.6,1.6,1.6,1.); q[3]=card(n[7:])
    if n=='legend_lit': q[0]=(2.2,2.2,2.2,1.); q[3]=tex(em['images'][em['textures'][m['emissiveTexture']['index']]['source']]['uri'])
    md.M[i]=tuple(q)
DEF=dict(J['property_defaults']); V={v['name'].lower():v for v in J['views']}
def one(a,size,aa):
    q=a.split('|'); w=q[3].split() if len(q)>3 else []; pr={**DEF,**{k:float(v) for k,v in (x.split('=') for x in w if '=' in x)}}; hide=[x[1:] for x in w if x[0]=='-']; f=lambda s:[float(v) for v in s.split()]
    if len(q)>4: size=tuple(int(v) for v in q[4].split('x'))
    if q[0].lower() in V: v=V[q[0].lower()]; y,p=np.radians(v['yaw']),np.radians(v['pitch']); e=v['eye']; at=np.array(e)+[-np.cos(p)*np.cos(y),np.cos(p)*np.sin(y),np.sin(p)]; fov=float(q[2]) if len(q)>2 and q[2] else v['fov']
    else: e,at,fov=f(q[0]),f(q[1]),float(q[2])
    A=J['animations'] if '+l' not in w else [x for x in J['animations'] if not (x['type']=='visible' and x['node'].startswith('Lit_') and not x['node'].endswith('_dim'))]; md.js={**J,'animations':A}
    return sv.picture(md,md.pose(pr,hide),e,at,fov,size,ground=False,sun=tuple(float(v) for v in os.environ.get('SUN','-.45 -.62 .64').split()),aa=aa)
if __name__=='__main__':
    size=tuple(int(v) for v in os.environ.get('SIZE','1280x800').split('x')); aa=int(os.environ.get('AA','2')); ims=[one(a,size,aa) for a in sys.argv[3:]]; c=int(sys.argv[2]); W,H=max(i.width for i in ims),max(i.height for i in ims); r=-(-len(ims)//c); o=Image.new('RGB',(W*c,H*r)); [o.paste(m,((i%c)*W,(i//c)*H)) for i,m in enumerate(ims)]; o.save(sys.argv[1])
