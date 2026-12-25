"""Path-traced preview of cockpit.glb (+ exterior nose if present) with the real display PNGs.
usage: pv.py out.png [--view Captain | --eye x y z --yaw d --pitch d --fov d] [--size W H] [--spp n] [--set prop=v ...] [--night] [--displays dir/scenario] [--sun az el] [--exposure k]"""
import sys,os,json,struct,subprocess,argparse,numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
HERE=os.path.dirname(os.path.abspath(__file__)); AC=os.path.abspath(os.environ.get('PV_AC',HERE+'/../..')); ROOT=os.path.abspath(HERE+'/../../../..'); TMP=os.environ.get('PV_TMP',ROOT+'/logs/cockpit'); BIN=TMP+'/pt'; os.makedirs(TMP,exist_ok=True)
def compile_():
    s=HERE+'/pt/pt.mm'; dep=(s,ROOT+'/src/core/GpuGuard.h')                # the GPU safety header is part of the program: rebuild when it changes
    if not os.path.exists(BIN) or os.path.getmtime(BIN)<max(map(os.path.getmtime,dep)): subprocess.check_call(['clang++','-std=c++20','-O2','-fobjc-arc',s,'-o',BIN,'-framework','Metal','-framework','Foundation'])
class GLB:
    def __init__(s,path): d=open(path,'rb').read(); jl=struct.unpack('<I',d[12:16])[0]; s.j=json.loads(d[20:20+jl]); s.b=memoryview(d)[28+jl:]; s.dir=os.path.dirname(path)
    def acc(s,i): a=s.j['accessors'][i]; v=s.j['bufferViews'][a['bufferView']]; t={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; return np.frombuffer(s.b,t,a['count']*n,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
def prop(p,P): return sum(k*P.get(n,0.) for n,k in p['sum']) if isinstance(p,dict) else P.get(p,0.)
def anim_mats(anims,P):
    out={}; vis={}
    for a in anims:
        x=prop(a['prop'],P); n=a['node']
        if a['type']=='visible': vis[n]=vis.get(n,True) and a.get('min',-1e9)<=x<=a.get('max',1e9); continue
        y=np.interp(x,[t[0] for t in a['table']],[t[1] for t in a['table']]) if 'table' in a else x*a.get('factor',1.)+a.get('offset',0.); ax=np.asarray(a['axis'],float); M=np.eye(4)
        if a['type']=='translate': M[:3,3]=ax/np.linalg.norm(ax)*y
        else: ax=ax/np.linalg.norm(ax); t=np.radians(y); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); R=np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K; pv=np.asarray(a['pivot'],float); M[:3,:3]=R; M[:3,3]=pv-R@pv
        out[n]=out.get(n,np.eye(4))@M
    return out,vis
def srgb(x): return np.where(x<=.0031308,12.92*x,1.055*np.power(np.maximum(x,1e-9),1/2.4)-.055)
def aces(x):
    L=x.max(-1,keepdims=True); x=x*np.where(L>1.2,(1.2+np.log1p((L-1.2)*.55)/.9)/np.maximum(L,1e-6),1.); x=x*.6
    return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)
class Scene:
    def __init__(s,props,displays,night=False,ext=True,light_panel=None):
        s.V=[];s.N=[];s.U=[];s.I=[];s.T=[];s.M=[];s.tex=[];s.tid={}; s.nv=0; s.P=props; cj=json.load(open(AC+'/cockpit/cockpit.json')); s.cj=cj; s.dis=displays; s.night=night; s.load(AC+'/model/cockpit.glb',cj['animations'],cj['materials'])
        e=AC+'/model/exterior.glb'
        if ext and os.path.exists(e):
            try: s.load(e,json.load(open(AC+'/model/exterior.json')).get('animations',[]) if os.path.exists(AC+'/model/exterior.json') else [],{},box=5.2)
            except Exception as x: print('exterior skipped',x)
    def tx(s,path,srgb,arr=None):
        k=(path,srgb)
        if k not in s.tid:
            im=arr if arr is not None else np.asarray(Image.open(path).convert('RGBA')); s.tid[k]=len(s.tex); s.tex.append((im.shape[1],im.shape[0],int(srgb),im.tobytes()))
        return s.tid[k]
    def load(s,path,anims,mj,box=None):
        g=GLB(path); j=g.j; A,vis=anim_mats(anims,s.P); par={c:i for i,n in enumerate(j['nodes']) for c in n.get('children',[])}; mm={}; wm={}
        def w(i):
            if i not in wm: n=j['nodes'][i].get('name',''); M=A.get(n,np.eye(4)); v=vis.get(n,True); p=par.get(i); wm[i]=(w(p)[0]@M,w(p)[1] and v) if p is not None else (M,v)
            return wm[i]
        def mat(i):
            if i in mm: return mm[i]
            m=j['materials'][i]; nm=m['name']; pb=m.get('pbrMetallicRoughness',{}); T=lambda d,sr: s.tx(os.path.join(g.dir,j['images'][j['textures'][d['index']]['source']]['uri']),sr) if d else -1; q=dict(base=pb.get('baseColorFactor',[1,1,1,1]),rough=pb.get('roughnessFactor',1.),metal=pb.get('metallicFactor',1.),ns=m.get('normalTexture',{}).get('scale',1.),alpha=1.,kind=0)
            if box and nm=='glass_cockpit': mm[i]=-1; return -1
            q['tb']=T(pb.get('baseColorTexture'),True); q['tr']=T(pb.get('metallicRoughnessTexture'),False); q['tn']=T(m.get('normalTexture'),False); q['te']=T(m.get('emissiveTexture'),True); es=m.get('extensions',{}).get('KHR_materials_emissive_strength',{}).get('emissiveStrength',1.); em=np.array(m.get('emissiveFactor',[0,0,0]),float)*es; kj=mj.get(nm,{})
            if 'adaptive' in kj: em=np.array(m.get('emissiveFactor',[0,0,0]),float)*kj['adaptive']/s.P.get('pv/expo',1.)
            if kj.get('emissive_prop'): em=em*s.P.get(kj['emissive_prop'],0.)*kj.get('emissive_scale',1.)
            if m.get('alphaMode')=='BLEND': q['alpha']=q['base'][3]
            if nm.startswith('display:'):
                k=nm[8:]; f=f'{s.dis}_{k}.png'; q['base']=[.004,.004,.005,1]; q['rough']=.09; q['metal']=0.
                if os.path.exists(f): a=np.asarray(Image.open(f).convert('RGBA')).copy(); hud=k.startswith('HUD'); a[...,:3]=(a[...,:3].astype(float)*(a[...,3:]/255.)).astype('u1') if not hud else a[...,:3]; q['te']=s.tx(f,True,a); em=np.array([1.,1,1])*(s.P.get('pv/hud',1.2)/s.P.get('pv/expo',1.) if hud else s.P.get('pv/disp',1.)/s.P.get('pv/expo',1.)); q['kind']=1 if hud else 0
                else: em=em*0; q['kind']=1 if k.startswith('HUD') else 0; print('no png',f)
            q['em']=em; s.M.append(q); mm[i]=len(s.M)-1; return mm[i]
        for i,n in enumerate(j['nodes']):
            if 'mesh' not in n: continue
            M,v=w(i)
            if not v: continue
            for p in j['meshes'][n['mesh']]['primitives']:
                k=mat(p['material']); 
                if k<0: continue
                a=p['attributes']; P=g.acc(a['POSITION']); I=g.acc(p['indices']).reshape(-1,3)
                if box: I=I[(P[I][:,:,0].min(1)<box)]; 
                if not len(I): continue
                P=P@M[:3,:3].T.astype('f4')+M[:3,3].astype('f4'); N=g.acc(a['NORMAL'])@M[:3,:3].T.astype('f4'); s.V.append(P); s.N.append(N); s.U.append(g.acc(a['TEXCOORD_0'])); s.I.append(I+s.nv); s.T.append(np.full(len(I),k,'<u2')); s.nv+=len(P)
    def render(s,out,eye,yaw,pitch,fov,size,spp,sun=(60,38),expo=1.,sky=1.,sunk=1.,bounces=6,lamps=(),raw=False,wb=(1.12,1.,.84)):
        compile_(); W,H=size; y,p=np.radians(yaw),np.radians(pitch); f=np.array([-np.cos(p)*np.cos(y),np.cos(p)*np.sin(y),np.sin(p)]); r=np.array([np.sin(y),np.cos(y),0]); u=np.cross(r,f); t=np.tan(np.radians(fov)/2); az,el=np.radians(sun[0]),np.radians(sun[1]); sd=np.array([-np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)]); v4=lambda a,w=0.: struct.pack('<4f',*map(float,a),float(w)); per=1; passes=max(1,spp)
        pad=lambda b: b+b'\0'*(-len(b)%16); lp=[v4([0,0,0])]*16; lc=[v4([0,0,0])]*16; ld=[v4([0,0,-1])]*16
        for i,l in enumerate(lamps[:16]): d=np.array(l['dir'],float); lp[i]=v4(l['pos']); lc[i]=v4(np.array(l['color'])*l['k']); ld[i]=v4(d/np.linalg.norm(d),np.cos(np.radians(min(l['cone'],178)/2)))
        PR=v4(eye)+v4(r*t*W/H)+v4(u*t)+v4(f)+v4(sd)+v4(np.array([1.,.93,.82])*7.*sunk)+struct.pack('<4i',W,H,per,bounces)+struct.pack('<f3i',sky*1.6,0,len(s.M),len(s.tex))+b''.join(lp)+b''.join(lc)+b''.join(ld)+struct.pack('<4i',len(lamps),0,0,0)
        ms=b''.join(struct.pack('<4f4f4f4i4i',*q['base'][:3],q['alpha'],*q['em'],0,q['rough'],q['metal'],q['ns'],q['alpha'],q['tb'],q['tr'],q['tn'],q['te'],q['kind'],0,0,0) for q in s.M); V,N,U,I,T=(np.concatenate(a) for a in(s.V,s.N,s.U,s.I,s.T))
        fn=TMP+f'/scene_{os.getpid()}.bin'
        with open(fn,'wb') as o:
            o.write(struct.pack('<8i',len(V),len(I),len(s.M),len(s.tex),passes,0,0,0)); o.write(PR)
            for a,ty in((V,'<f4'),(N,'<f4'),(U,'<f4'),(I,'<u4'),(T,'<u2')): o.write(pad(a.astype(ty).tobytes()))
            o.write(pad(ms))
            for w,h,sr,b in s.tex: o.write(struct.pack('<4i',w,h,sr,0)); o.write(b)
        subprocess.check_call([BIN,fn,fn+'.raw']); a=np.fromfile(fn+'.raw','<f4').reshape(H,W,4); a=a[...,:3]/a[...,3:]; os.remove(fn); os.remove(fn+'.raw')
        if raw: return a
        im=Image.fromarray(np.uint8(srgb(aces(a*expo*np.array(wb)))*255+.5)); im.save(out,quality=94) if out else None; return im
DAY={'controls/light-panel':.25,'controls/light-landing':0,'ap/ap1':1,'ap/athr':1,'controls/efis-cstr':1,'sys/elec/gen-1':1,'sys/elec/gen-2':1,'controls/gear':0,'controls/engine-master-1':1,'controls/engine-master-2':1,'controls/tla-1':.7,'controls/tla-2':.7,'controls/light-beacon':1,'controls/light-nav':1,'controls/light-strobe':1,'controls/efis-l-mode':3,'controls/efis-r-mode':2,'controls/efis-l-range':40,'controls/efis-r-range':80,'controls/ir-1':1,'controls/ir-2':1,'controls/ir-3':1,'air/qnh-hpa':1013.25,'controls/ovhd/air-flow':2,'controls/ovhd/xbleed':1,'controls/air-data-sw':1,'controls/fms-sw':1,'sys/brakes/accu-psi':3000,'controls/tcas-mode':3}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--view'); ap.add_argument('--eye',nargs=3,type=float); ap.add_argument('--yaw',type=float); ap.add_argument('--pitch',type=float); ap.add_argument('--fov',type=float); ap.add_argument('--size',nargs=2,type=int,default=[1440,900]); ap.add_argument('--spp',type=int,default=64); ap.add_argument('--set',nargs='*',default=[]); ap.add_argument('--night',action='store_true'); ap.add_argument('--displays',default=TMP+'/out/cruise'); ap.add_argument('--sun',nargs=2,type=float,default=[70,40]); ap.add_argument('--exposure',type=float,default=4.); ap.add_argument('--noext',action='store_true'); ap.add_argument('--sky',type=float,default=1.); ap.add_argument('--sunk',type=float,default=1.)
    a=ap.parse_args(); P=dict(DAY); 
    if a.night: P.update({'controls/light-panel':1.,'controls/light-flood':.25,'pv/disp':.35,'pv/hud':.5})
    P['pv/expo']=a.exposure; P.update({k:float(v) for k,v in(q.split('=') for q in a.set)}); s=Scene(P,a.displays,a.night,not a.noext); v=next((v for v in s.cj['views'] if v['name']==(a.view or 'Captain'))); eye=a.eye or v['eye']; yaw=v['yaw'] if a.yaw is None else a.yaw; pit=v['pitch'] if a.pitch is None else a.pitch; fov=a.fov or v['fov']
    L=[dict(l,k=l['intensity']*P.get(l['prop'],0.)*(.4 if l['name'].startswith('flood-main') else .05)) for l in s.cj['lights'] if P.get(l['prop'],0.)>0]
    s.render(a.out,eye,yaw,pit,fov,a.size,a.spp,a.sun,a.exposure,(.004 if a.night else 1.)*a.sky,(0. if a.night else 1.)*a.sunk,lamps=L)
