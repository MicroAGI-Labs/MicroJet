"""Reads the downloaded vehicle models (data/raw/models/*.glb, all CC-BY, authors in SOURCES), turns them into the game's frame (metres, x forward, y left, z up, on the ground)
and sorts their materials: paint (coloured per vehicle), window, flat colours, textured.   Used by props.py (parked vehicles) and service.py (vehicles that work at the aircraft)."""
import os,json,struct,io,numpy as np; from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(H+'/../../..'); RAW=ROOT+'/data/raw/models'; OUT=H+'/props'
SOURCES={ # file: (title, author, link)
 '7fd6e157':('Generic sedan 2010','Daniel Zhabotinsky'),'055ff8a2':('Modern Hatchback','Daniel Zhabotinsky'),'2866efdf':('Generic SUV','Daniel Zhabotinsky'),'22abe528':("'07 Generic Coupe",'Daniel Zhabotinsky'),'25c6874d':('Smart ForTwo w451','Daniel Zhabotinsky'),'f57b9138':('Fiat Punto mk2','Daniel Zhabotinsky'),
 '122a22d2':("City Compact '95",'Daniel Zhabotinsky'),'1b3c8d3f':('Cadillac CTS 2003','Daniel Zhabotinsky'),'3be03b6a':("Light Commercial Truck '07",'Daniel Zhabotinsky'),'8a651ad1':('2014 Fiat Ducato','razor24'),'f69de131':('Mercedes Benz Sprinter 2006','Max'),'14fe03d7':('Generic Town Bus','own.guest'),
 '289f4e2c':('Airport Catering Truck','spot1studios'),'2e9a078c':('Aircraft tractor lowpoly model','propmaker1'),'7ae8444b':('Airport baggage equipment (cart) lowpoly','propmaker1'),'a8f78d2c':('AIRPORT GROUND LEVEL SUPPORT DOLLIES','killer456'),'243b9d40':('Aircraft Towbar for B737','Astrocyclone71')}
FLAT=dict(void=((.004,.004,.004),.9,0),plastic=((.018,.018,.019),.55,0),grey=((.13,.13,.135),.5,0),silver=((.45,.46,.47),.35,.6),white=((.70,.70,.69),.4,0),red=((.42,.018,.015),.25,0),orange=((.75,.22,.02),.3,0),lamp=((.62,.64,.66),.12,.3),rubber=((.022,.022,.023),.9,0),yellow=((.72,.42,.02),.45,0),blue=((.03,.08,.24),.4,0),brown=((.16,.10,.06),.7,0))
def mat(name): c,r,m=FLAT[name]; return dict(pbrMetallicRoughness=dict(baseColorFactor=[*c,1],roughnessFactor=r,metallicFactor=m))
WINDOW=dict(pbrMetallicRoughness=dict(baseColorFactor=[.010,.013,.015,1],roughnessFactor=.05,metallicFactor=0)); PAINT=dict(pbrMetallicRoughness=dict(baseColorFactor=[1,1,1,1],roughnessFactor=.20,metallicFactor=0))
def nearest(c,skip=('rubber','void')):
    c=np.asarray(c,float)[:3]; return min((k for k in FLAT if k not in skip),key=lambda k:float(np.sum((np.sqrt(np.array(FLAT[k][0]))-np.sqrt(np.clip(c,0,1)))**2)))
class Src:
    def __init__(s,f):
        b=open(f'{RAW}/{f}.glb','rb').read(); n,=struct.unpack('<I',b[12:16]); s.j=json.loads(b[20:20+n]); s.B=b[28+n:]; s.id=f; s.G=[]; s.names=[]
        for r in s.j['scenes'][s.j.get('scene',0)]['nodes']: s.rec(r,np.eye(4),'')
    def acc(s,i):
        a=s.j['accessors'][i]; v=s.j['bufferViews'][a['bufferView']]; t={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}[a['componentType']]; c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0); z=c*np.dtype(t).itemsize
        if st and st!=z: return np.stack([np.frombuffer(s.B,t,c,o+st*k) for k in range(a['count'])])
        return np.frombuffer(s.B,t,a['count']*c,o).reshape(-1,c)
    def rec(s,i,M,nm):
        nd=s.j['nodes'][i]
        if 'matrix' in nd: L=np.array(nd['matrix'],float).reshape(4,4).T
        else:
            L=np.eye(4); x,y,z,w=nd.get('rotation',[0,0,0,1]); L[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*np.array(nd.get('scale',[1,1,1])); L[:3,3]=nd.get('translation',[0,0,0])
        M=M@L; nm=nd.get('name',nm)
        if 'mesh' in nd:
            for p in s.j['meshes'][nd['mesh']]['primitives']:
                if p.get('mode',4)!=4: continue
                a=p['attributes']; P=s.acc(a['POSITION']).astype(float)@M[:3,:3].T+M[:3,3]; I=s.acc(p['indices']).reshape(-1,3).astype(int); N=s.acc(a['NORMAL']).astype(float)@np.linalg.inv(M[:3,:3]) if 'NORMAL' in a else None
                if np.linalg.det(M[:3,:3])<0: I=I[:,::-1]
                if N is None:
                    q=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); N=np.zeros_like(P); [np.add.at(N,I[:,k],q) for k in range(3)]
                N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12); U=s.acc(a['TEXCOORD_0']).astype(float) if 'TEXCOORD_0' in a else np.zeros((len(P),2)); s.G.append([nm,s.j['materials'][p['material']]['name'] if 'material' in p else '',P,N,U,I])
        for c in nd.get('children',[]): s.rec(c,M,nm)
    def image(s,i): v=s.j['bufferViews'][s.j['images'][i]['bufferView']]; o=v.get('byteOffset',0); return Image.open(io.BytesIO(s.B[o:o+v['byteLength']]))
    def frame(s,fwd,length,drop=()):
        """to x forward, y left, z up; scaled to the length; wheels on z=0, middle at x=0"""
        s.G=[g for g in s.G if not any(d.lower() in (g[0]+'|'+g[1]).lower() for d in drop)]; R=dict(nx=[[-1,0,0],[0,0,1],[0,1,0]],px=[[1,0,0],[0,0,-1],[0,1,0]],pz=[[0,0,1],[1,0,0],[0,1,0]],nz=[[0,0,-1],[-1,0,0],[0,1,0]])[fwd]; R=np.array(R,float)
        for g in s.G: g[2]=g[2]@R.T; g[3]=g[3]@R.T
        A=np.concatenate([g[2][np.unique(g[5])] for g in s.G]); lo,hi=A.min(0),A.max(0); k=length/(hi[0]-lo[0]) if length else 1; o=np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]])
        for g in s.G: g[2]=(g[2]-o)*k
        s.size=(hi-lo)*k; return s
    def info(s,name):
        m=next(m for m in s.j['materials'] if m['name']==name); p=dict(m.get('pbrMetallicRoughness',{})); g=m.get('extensions',{}).get('KHR_materials_pbrSpecularGlossiness')
        if g: p=dict(baseColorFactor=g.get('diffuseFactor',[1]*4),metallicFactor=0,roughnessFactor=.55); p.update(baseColorTexture=g['diffuseTexture']) if 'diffuseTexture' in g else None
        return m,p
    def tex(s,t,size,q=90,gray=False):
        """texture written once as jpg/png next to the props; returns the file name"""
        i=s.j['textures'][t['index']]['source']; f=f'{s.id}_{i}.jpg'; p=f'{OUT}/{f}'
        if not os.path.exists(p):
            im=s.image(i).convert('RGB'); k=min(1,size/max(im.size)); im=im.resize((max(4,round(im.size[0]*k)),max(4,round(im.size[1]*k))),Image.LANCZOS) if k<1 else im; im.save(p,quality=q)
        return f
    def material(s,name,size=1024,rough=None,normal=.7):
        m,p=s.info(name); b=dict(baseColorFactor=[*[float(x) for x in p.get('baseColorFactor',[1]*4)[:3]],1],roughnessFactor=float(p.get('roughnessFactor',1) if rough is None else rough),metallicFactor=float(p.get('metallicFactor',1)))
        if 'baseColorTexture' in p: b['baseColorTexture']=dict(tex=s.tex(p['baseColorTexture'],size))
        if 'metallicRoughnessTexture' in p and rough is None: b['metallicRoughnessTexture']=dict(tex=s.tex(p['metallicRoughnessTexture'],size))
        else: b['metallicFactor']=min(b['metallicFactor'],.2)
        o=dict(pbrMetallicRoughness=b)
        if 'normalTexture' in m: o['normalTexture']=dict(tex=s.tex(m['normalTexture'],size,93),scale=normal)
        return o
    def mean(s,name,U,I):
        """flat colour of every triangle from its texture (linear)"""
        m,p=s.info(name); c=np.array(p.get('baseColorFactor',[1]*4)[:3],float)
        if 'baseColorTexture' not in p: return np.tile(c,(len(I),1))
        i=s.j['textures'][p['baseColorTexture']['index']]['source']; s.ca=getattr(s,'ca',{})
        if i not in s.ca: s.ca[i]=np.asarray(s.image(i).convert('RGB').resize((256,256),Image.BOX)).astype(float)/255
        u=(U[I].mean(1)%1*256).astype(int).clip(0,255); return c*s.ca[i][u[:,1],u[:,0]]**2.2
