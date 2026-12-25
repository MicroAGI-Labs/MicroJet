"""Parked vehicles for the whole world:  props.py  -> props/props.glb, props/props.json (kinds with their levels of detail).  Sources: models.py; service vehicles come from an aircraft's model/service.glb.
Level 0 is the full model, 1 a quarter of it, 2 about 400 and 3 about 90 triangles without textures. The paint gets its colour per vehicle from the aerial photo (pipeline/place_props.py)."""
import sys,os,json; R=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[R,os.path.join(R,'../../a350-900/model/src')]; from geom import *; from models import *; from shell import seen,shell; import numpy as np, meshoptimizer as mo
import ctypes as ct, meshoptimizer.simplifier as _ms
_z,_u,_f=ct.c_size_t,ct.POINTER(ct.c_uint),ct.POINTER(ct.c_float); _ms.lib.meshopt_simplifyWithAttributes.argtypes=[_u,_u,_z,_f,_z,_z,_f,_z,_f,_z,ct.POINTER(ct.c_ubyte),_z,ct.c_float,ct.c_uint,_f]; _ms.lib.meshopt_simplifyWithAttributes.restype=_z   # the wrapper forgets these
S=Scene(); MATS={}; KIND=[]
def weld(P,A,mid):
    """same place, same attributes, same material -> one vertex"""
    k=np.concatenate([np.round(P*2000),np.round(A*400),mid[:,None]],1).astype(np.int64); _,f,i=np.unique(k,axis=0,return_index=True,return_inverse=True); return f,i.ravel()
def simplify(P,N,U,M,I,target,err,normals=True):
    f,i=weld(P,np.concatenate([N,U],1) if normals else np.zeros((len(P),0)),M); P,N,U,M=P[f],N[f],U[f],M[f]; I=i[I]; I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])]; J=I.astype(np.uint32).ravel()
    if len(I)>target:
        d=np.zeros_like(J); p=P.astype(np.float32).copy(order='C'); a=np.concatenate([N,U*.5],1).astype(np.float32).copy(order='C') if normals else N.astype(np.float32).copy(order='C'); w=np.array([.35]*3+[.3]*2 if normals else [.12]*3,np.float32)
        best=None
        for q in((1,) if normals else (1,2,4,8,16)):                                    # looser limits until the size fits; 8: small separate parts may vanish
            d=np.zeros_like(J); n=mo.simplify_with_attributes(d,J,p,a,w/q,target_index_count=target*3,target_error=min(.5,err*q),options=8 if q<4 else 0); z=abs(np.log(max(n,1)/3/target))
            if best is None or z<best[0]: best=(z,d[:n].copy())
        J=best[1]
    I=J.reshape(-1,3).astype(int)
    if not normals:
        q=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); k=np.unique(np.round(P*1000).astype(np.int64),axis=0,return_inverse=True)[1].ravel(); A=np.zeros((k.max()+1,3)); [np.add.at(A,k[I[:,c]],q) for c in range(3)]; N2=A[k]; N2/=np.linalg.norm(N2,axis=1,keepdims=True)+1e-12; g=q/(np.linalg.norm(q,axis=1,keepdims=True)+1e-12)   # smooth where the surface is smooth, hard at edges
        P=P[I].reshape(-1,3); M=np.repeat(M[I[:,0]],3); U=U[I].reshape(-1,2); N=N2[I]; sm=np.einsum('ijk,ik->ij',N,g)>.72; N=np.where(sm[...,None],N,g[:,None]).reshape(-1,3); I=np.arange(len(P)).reshape(-1,3)
    return P,N,U,M,I
def put(node,P,N,U,M,I,names):
    m=M[I[:,0]]
    for k in np.unique(m): q=I[m==k]; v,i=np.unique(q,return_inverse=True); S.add(node,names[k],Mesh(P[v],N[v],i.reshape(-1,3),U[v]))
def flatten(T,M):
    """triangle soup -> normals smooth over gentle angles, hard at edges"""
    P=T.reshape(-1,3); I=np.arange(len(P)).reshape(-1,3); q=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); k=np.unique(np.round(P*500).astype(np.int64),axis=0,return_inverse=True)[1].ravel(); A=np.zeros((k.max()+1,3)); [np.add.at(A,k[I[:,c]],q) for c in range(3)]; N=A[k]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12; g=q/(np.linalg.norm(q,axis=1,keepdims=True)+1e-12); N=N.reshape(-1,3,3); N=np.where((np.einsum('ijk,ik->ij',N,g)>.72)[...,None],N,g[:,None]).reshape(-1,3); return P,N,np.zeros((len(P),2)),np.repeat(M,3),I
def add(name,parts,cls,paint=None,lods=(1,.4,420,90),sh=None,wr=.31,**k):   # k: vis = size used for choosing the level of detail
    """parts: [material name, P, N, UV, I, flat material per triangle or None]"""
    names=[]; far=[]; L=[]
    for m,*_ in parts:
        if m not in names: names.append(m)
    P=np.concatenate([p[1] for p in parts]); N=np.concatenate([p[2] for p in parts]); U=np.concatenate([p[3] for p in parts]); M=np.concatenate([np.full(len(p[1]),names.index(p[0])) for p in parts]); o=np.cumsum([0]+[len(p[1]) for p in parts]); I=np.concatenate([p[4]+a for p,a in zip(parts,o)])
    fn=list(FLAT)+['window','paint','gse_white']; FM=np.concatenate([[fn.index(x) for x in p[5]] for p in parts]); v=seen(P[I]); vb=len(v); I,FM=I[v],FM[v]; FP=P[I].reshape(-1,3); FN=N[I].reshape(-1,3); FI=np.arange(len(FP)).reshape(-1,3); FV=np.repeat(FM,3); cnt=[]
    for l,t in enumerate(lods):
        n=f'{name}_{l}'; S.node(n); L.append(n); a=f'prop_{n}'
        if isinstance(t,tuple): r=flatten(t[0],np.array([fn.index(x) for x in t[1]])); put(n,*r,fn); cnt.append(len(r[4])); continue
        if l>1 and sh:
            t=shell(P[I],FM,[fn.index('rubber')],*((18,sh,10) if l==2 else (9,sh[::2] if len(sh)>2 else sh,6)),[fn.index('void')],wr); r=flatten(np.array([x[1] for x in t],float),np.array([fn.index('silver') if x[0]==-2 else x[0] for x in t])); put(n,*r,fn); cnt.append(len(r[4])); continue
        if l<2: r=(P,N,U,M,I) if t==1 else simplify(P,N,U,M,I,int(len(I)*t),.0025 if cls=='plane' else .03); put(n,*r,names)
        else: r=simplify(FP,FN,np.zeros((len(FP),2)),FV,FI,t,.12 if l==2 else .3,False); put(n,*r,fn)
        cnt.append(len(r[4]))
    lo,hi=P.min(0),P.max(0); KIND.append(dict(name=name,cls=cls,lod=L,len=round(float(hi[0]-lo[0]),2),wid=round(float(np.percentile(np.abs(P[:,1]),97)*2),2),hgt=round(float(hi[2]),2),paint=paint or '',**k)); print(name,vb,'->',cnt,(hi-lo).round(2),flush=True)
def vehicle(name,f,fwd,length,cls,paint=(),drop=('interior','interrieur','seat','sits','dashboard','steering','panel','wood'),glass=(),size=512,mid=None,**k):   # mid: (rear, front, extra metres, height factor) longer load area for bigger trucks
    s=Src(f).frame(fwd,length,drop); parts=[]
    if mid:
        for g in s.G: x=g[2][:,0]; a,b,q,z=mid; g[2][:,0]=np.where(x>b,x,np.where(x<a,x-q,b-(b-x)*(b-a+q)/(b-a)))+q/2; g[2][:,2]=np.where(g[2][:,2]>.9,.9+(g[2][:,2]-.9)*z,g[2][:,2])
    for nm,m,P,N,U,I in s.G:
        inf,p=s.info(m); fl=s.mean(m,U,I); tx='baseColorTexture' in p
        if inf.get('alphaMode')=='BLEND' and p.get('baseColorFactor',[1]*4)[3]<.95 and not any(x in m.lower() for x in('light','lamp')) or m in glass: MATS['window']=WINDOW; parts.append(('window',P,N,U,I,['window']*len(I))); continue
        if m in paint and not any(x in nm.lower() for x in('wheel','headlight')):
            a='paint'
            if tx: a=f'paint_{f}'; MATS[a]=s.material(m,size); MATS[a]['pbrMetallicRoughness']['baseColorFactor']=[1.7,1.7,1.7,1]; MATS[a]['pbrMetallicRoughness'].update(roughnessFactor=.22 if 'metallicRoughnessTexture' not in MATS[a]['pbrMetallicRoughness'] else MATS[a]['pbrMetallicRoughness']['roughnessFactor'],metallicFactor=0)
            else: MATS['paint']=PAINT
            parts.append((a,P,N,U,I,['paint' if c.mean()>.2 or not tx else nearest(c) for c in fl])); continue
        if tx: a=f'tex_{f}_{[x["name"] for x in s.j["materials"]].index(m)}'; MATS[a]=s.material(m,size); parts.append((a,P,N,U,I,[nearest(c) for c in fl])); continue
        c=p.get('baseColorFactor',[1]*4); lw=m.lower(); a='rubber' if any(x in lw for x in('tire','tier','rubber','rezina')) else 'void' if 'void' in lw else 'lamp' if any(x in lw for x in('lamp','light')) and min(c[:3])>.3 else nearest(c); MATS[a]=mat(a); parts.append((a,P,N,U,I,[a]*len(I)))
    sh=k.pop('sh',{'car':(.16,.38,.60),'van':(.14,.36,.55),'truck':(.2,.5,.85),'bus':(.12,.38,.8)}.get(cls)); add(name,parts,cls,'photo' if paint else None,sh=sh,wr=dict(van=.34,truck=.40,bus=.48).get(cls,.31),**k); return s
def plane(name,T,M,vis=14,ty=(1,.5,1500,320),fr=True):
    P,N,U,_,I=flatten(T,np.zeros(len(T),int)); p=[]
    for m in dict.fromkeys(M): MATS.setdefault('paint_tail' if m=='paint' else m,PAINT if m=='paint' else WINDOW if m=='window' else mat(m)); i=I[M==m]; v,j=np.unique(i,return_inverse=True); f,w=weld(P[v],np.concatenate([N[v],U[v]],1),np.zeros(len(v),int)); p.append(('paint_tail' if m=='paint' else m,P[v][f],N[v][f],U[v][f],w[j].reshape(-1,3),[m]*len(i)))
    if fr:
        import planes as L; A,a=L.far(T,M,14); B,b=L.far(T,M,8,7,False); ty=(1,ty[1],(A,a),(B,b))
    add(name,p,'plane','tail',lods=ty,vis=vis)
def planes():
    import planes as L; Y=lambda T,sx,s:T*np.array([sx,s,s]); X=lambda T:T[...,0].max()
    def cl(T,M,a,b,ra,rb,w,zw): n=X(T); return L.new_fin(*L.smooth_skin(T,M,n-b,n-a,(n-rb,n-ra),w,zw))
    s,T,M=L.soup('82e03e41','pz',44.51); T,M=L.patch(T,M,s.brand); M=L.panes(T,M); T,M=cl(T,M,5.2,20,29.5,32,1.98,4.92); T,M=L.fin_foot(*L.mirror(T,M,1.75)); T,M=L.cabin(T,M,37.85,5.6,3.95,(29.5,31.5),2.6,4.42,.24,.34,(4.7,12.05,25.6,37.2),3.42,31.8); M=L.details(T,M,.58,.38); plane('a321',T,M); nose=X(T); T,M=L.cut(T,M,nose-12.67,nose-8.4); nose=X(T); T,M=L.cut(T,M,nose-28.0,nose-25.33); T[...,0]-=(X(T)+T[...,0].min())/2; plane('a320',T,M); plane('a220',Y(T,38.7/37.57,.955),M); plane('e190',Y(T,36.24/37.57,.82),M)
    for n,f,d,l,c in(('b738','44892d37','pz',39.47,(4.6,22,25,28,1.88,4.26)),('a333','1e0c6c5c','pz',63.67,(6,24,42,46,2.82,6.55)),('b789','c9a83c76','pz',62.81,(6.5,24,42,46,2.9,7.38)),('a343','cf63ac12','pz',63.69,None)):
        s,T,M=L.soup(f,d,l,('Material_4',) if n=='a343' else ()); T,M=L.patch(T,M,s.brand) if c else (T,M); M=L.panes(T,M) if n in('b738','a333') else M; T,M=cl(T,M,*c) if c else L.add_windows(T,M,[x for x in np.arange(-19.5,25.5,.533) if not any(abs(x-d)<.9 for d in(24.6,13.5,-6.5,-18.6))],6.35,.24,.34); T,M=(T,M) if c else L.add_doors(T,M,(24.6,13.5,-6.5,-18.6),4.75,wmax=3.2); T,M=L.mirror(T,M,2.3) if n=='a333' else L.cut(T,M,X(T)-48.75,X(T)-48.5) if n=='b789' else (T,M); T,M=L.fin_foot(T,M) if n in('a333','b789') else (T,M); T,M=L.cabin(T,M,*dict(a333=(53.9,8.4,5.5,(42,45.5),3.4,6.26,.26,.38,(7.02,18.5,37.4,52.8),4.85,46.4),b789=(53,8.9,6.0,(43,47),3.5,6.62,.29,.47,(7.9,16.8,40.9,52.2),5.75,48.2,1.65),b738=(28.6,7.7,3.5,(21,25),2.4,3.92,.25,.36,(6.75,27.05),2.72,29,1.75))[n]) if n in('a333','b789','b738') else (T,M); M=L.details(T,M,*((.56,.35) if n=='b738' else ())); plane(n,T,M)
    s,T,M=L.soup('17050ee3','pz',73.86,(),('Color_0091','Star_','777_vert')); n=X(T); G=T.mean(1); M=M.copy(); M[(G[:,0]>n-6)&(G[:,2]>6)&np.isin(M,['grey','silver','plastic'])]='window'; T,M=L.reskin(T,M,n-55.5,n-9.6,6.3,(n-50,n-46),3.8); D=[n-x for x in(7.6,18.6,31,45.6,57.9)]; T,M=L.add_windows(T,M,[x for x in np.arange(n-56,n-9.5,.533) if not any(abs(x-d)<.95 for d in D)],6.98,.27,.38,3.8); T,M=L.add_doors(T,M,D,5.35); T,M=L.new_fin(T,M); plane('b77w',T,M); s,T,M=L.soup('c3be63d0','px',27.17,('seat','interior','cockpit','screen'),('white','wing')); plane('atr',T,M,12,fr=False)
    s,T,M=L.soup('c199ee83','px',30.3); M=L.glaze(T,M); T=T+[0,0,.95]; T,M=L.add_windows(T,M,np.arange(-3.2,10.6,.98),3.2,.42,.56); T,M=L.add_gear(T,M,((11.2,0,.30,2,1.9),(-1.9,2.05,.48,2,1.9),(-1.9,-2.05,.48,2,1.9))); plane('global',T,M,11,(1,.35,1500,320),False)
    s,T,M=L.soup('ee63b26a','pz',16.8); G=T.mean(1); M=M.copy(); fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-9; M[(G[:,0]>4.75)&(G[:,0]<6.25)&(G[:,2]>1.93)&(G[:,2]<2.42-.0*G[:,0])&(np.abs(fn[:,2])<.93)&(np.abs(G[:,1])<.9)&(np.abs(np.abs(G[:,1])-.04)>.035)]='window'; M[(G[:,2]<.56)]='rubber'; T,M=L.add_windows(T,M,np.arange(.7,4.3,.72),1.76,.34,.40); plane('learjet',T,M,9,(.35,.12,1500,320),False)
    for n,f,d,l,v in(('falcon','zl1ZHdqC','nx',18.52,9),('sr22','f0f1089f','nx',7.92,6),('pc12','796b6de2','nx',14.4,7),('c172','dea10ede','pz',8.28,6)): vehicle(n,f,d,l,'plane',drop=('seat','interior','cockpit','panel','stair','porte'),size=1024,lods=(1,.3,1200,260),vis=v)
JET=(17.0,20.0,23.6,27.8,32.6)   # lengths rotunda - cab of the boarding bridges
def bridges():
    """boarding bridges for the gates: jetfix (rotunda with the link to the terminal behind it), jet<n>h/l (tunnels, floor at wide-body / narrow-body doors), jetcab_h/l (cab, origin at its hinge)"""
    b=open(ROOT+'/aircraft/a350-900/model/bridge.glb','rb').read(); n,=struct.unpack('<I',b[12:16]); j=json.loads(b[20:20+n]); Z=Src.__new__(Src); Z.j=j; Z.B=b[28+n:]; Z.G=[]; Z.rec(j['scenes'][0]['nodes'][0],np.eye(4),''); own={x['name']:x['mesh'] for x in j['nodes']}; G={}
    for g in Z.G: G.setdefault(g[0],[]).append(g)
    for x in j['materials']: q={k:v for k,v in x.items() if k!='name'}; q.pop('emissiveFactor',None); q.pop('extensions',None); MATS[x['name']]=WINDOW if x['name'] in('bridge_win','bridge_lit') else q
    col=lambda m:next(x for x in j['materials'] if x['name']==m)['pbrMetallicRoughness'].get('baseColorFactor',[1]*4); near=lambda m:'window' if m in('bridge_win','bridge_lit') else 'white' if m=='bridge_wall' else 'rubber' if m=='bridge_tyre' else nearest(col(m),('rubber',))
    def low(P,L,dz):                                                                             # the tunnel slopes down to a lower door; legs and wheels follow
        if not dz: return P
        P=P.copy(); t=np.clip((P[:,0]-1)/(L-2),0,1); P[:,2]-=np.where(P[:,2]>4.4,dz*t,dz*t*np.maximum(P[:,2]-1.0,0)/3.4); return P
    def put_(name,sel,L,dz,lods):
        p=[]
        for nd,dx in sel:
            for nm,m,P,N,U,I in G[nd]: p.append((m,low(P+[dx,0,0],L,dz),N,U,I,[near(m)]*len(I)))
        add(name,p,'gse',lods=lods)
    put_('jetfix',(('BridgeFixed',0),),20,0,(1,.45,420,90))
    for i,L in enumerate(JET):
        for t,dz in(('h',0),('l',1.55)): put_(f'jet{i}{t}',(('Bridge',0),('BridgeB',(L-16.2)/2),('BridgeC',L-16.2)),L,dz,(1,.35,700,140))
    for t,dz in(('h',0),('l',1.55)):
        p=[(m,P-[16.2,0,dz],N,U,I,[near(m)]*len(I)) for nm,m,P,N,U,I in G['BridgeCab']]; add('jetcab_'+t,p,'gse',lods=(1,.4,420,90))
if __name__=='__main__':
    only=os.environ.get('ONLY')
    for x in FLAT: MATS[x]=mat(x)
    MATS['window']=WINDOW; MATS['paint']=PAINT
    if only=='bridge': bridges(); write_glb(S,f'{OUT}/test.glb',{k:v for k,v in MATS.items() if any(k in S.nodes[n] for n in S.order)},None); sys.exit()
    if only: planes(); mats={k:v for k,v in MATS.items() if any(k in S.nodes[n] for n in S.order)}; write_glb(S,f'{OUT}/test.glb',mats,None); sys.exit()
    for x in FLAT: MATS[x]=mat(x)
    MATS['window']=WINDOW; MATS['paint']=PAINT; MATS['gse_white']=dict(pbrMetallicRoughness=dict(baseColorFactor=[.72,.74,.75,1],roughnessFactor=.38,metallicFactor=0))
    vehicle('sedan','7fd6e157','nx',4.58,'car',('solar_body',)); vehicle('hatch','055ff8a2','nx',4.02,'car',('MODERNHATCH_body',)); vehicle('suv','2866efdf','nx',4.36,'car',('dust_body',)); vehicle('coupe','22abe528','pz',4.42,'car',('body',)); vehicle('smart','25c6874d','nx',2.70,'car',('w451_body',)); vehicle('small','f57b9138','nx',3.86,'car',('T188S_body',))
    vehicle('city','122a22d2','nx',3.90,'car',('body',)); vehicle('limo','1b3c8d3f','pz',4.86,'car',('body',)); vehicle('van','8a651ad1','pz',5.41,'van',('varnish',)); vehicle('van2','f69de131','pz',5.92,'van',('Carrosserie','Carrosserie_5')); vehicle('truck','3be03b6a','nx',6.3,'truck',('BODY',)); vehicle('truck9','3be03b6a','nx',6.3,'truck',('BODY',),mid=(-1.2,1.2,3.2,1.25)); vehicle('semi','3be03b6a','nx',6.3,'truck',('BODY',),mid=(-1.2,1.2,9.8,1.5)); vehicle('bus','14fe03d7','px',11.6,'bus',lods=(1,.2,520,100),size=1024)
    vehicle('tractor','2e9a078c','nz',3.05,'gse',size=1024); vehicle('cart','7ae8444b','pz',2.95,'gse',size=1024); d=vehicle('dolly','a8f78d2c','nz',3.55,'gse'); vehicle('towbar','243b9d40','pz',4.9,'gse',lods=(.06,.03,420,90)); vehicle('catering','289f4e2c','nz',0,'gse',size=2048,lods=(1,.2,700,120))
    planes()
    # service vehicles of an aircraft package, lowered, without people and hoses
    d=ROOT+'/aircraft/a350-900/model/service.glb'; b=open(d,'rb').read(); n,=struct.unpack('<I',b[12:16]); j=json.loads(b[20:20+n]); ND={x['name']:i for i,x in enumerate(j['nodes'])}; Z=Src.__new__(Src); Z.j=j; Z.B=b[28+n:]; SK=('crew','hose','cable','gsefuellift_x')
    for g in('loader','belt','stairs','fuel','lavatory','gpu'):
        Z.G=[]; Z.rec(ND['Gse_'+g],np.eye(4),''); parts=[]
        for nm,m,P,N,U,I in Z.G:
            if not m.startswith('gse_') or any(x in nm.lower() for x in SK): continue
            q=next(x for x in j['materials'] if x['name']==m); q={k:v for k,v in q.items() if k!='name'}; em=m in('gse_lamp','gse_beacon'); MATS[m]={k:v for k,v in q.items() if not(em and k in('emissiveFactor','extensions'))}; c=q['pbrMetallicRoughness'].get('baseColorFactor',[1]*4); parts.append((m,P,N,U,I,['gse_white' if m=='gse_white' else 'window' if m=='gse_glass' else nearest(c,('rubber',))]*len(I)))
        add(g,parts,'gse',lods=(1,.35,500,110))
    bridges()
    mats={k:v for k,v in MATS.items() if any(k in S.nodes[n] for n in S.order)}
    UID=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'uids.json'))); write_glb(S,f'{OUT}/props.glb',mats,None); json.dump(dict(kinds=KIND,materials={k:dict(kind='rubber' if k in('rubber','gse_tyre') else 'paint') for k in mats},sources={k:dict(title=v[0],author=v[1],licence='CC BY 4.0',url='https://sketchfab.com/3d-models/'+UID.get(k,k)) for k,v in SOURCES.items()}),open(f'{OUT}/props.json','w'),indent=0); print(os.path.getsize(f'{OUT}/props.glb')>>20,'MB')
