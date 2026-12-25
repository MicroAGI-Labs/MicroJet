"""Offscreen PBR preview of exterior.glb (moderngl): sun+shadow map, analytic sky, SSAO, MSAA, animations from exterior.json.
usage: preview.py out.png --eye x y z --at x y z [--fov 35] [--size 1920 1080] [--set prop=value ...] [--glb f] [--mode shaded|normal|back|wire] [--flex m]"""
import sys,os,json,struct,argparse,numpy as np,moderngl
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
HERE=os.path.dirname(os.path.abspath(__file__)); MODEL=os.path.dirname(HERE)
VS='''#version 410
in vec3 p;in vec3 n;in vec2 u;in vec2 f;in vec4 t;uniform mat4 VP;uniform mat4 M;uniform float flex;out vec3 W;out vec3 N;out vec2 U;out vec4 T;
void main(){vec4 w=M*vec4(p,1);w.z+=flex*f.x;N=mat3(M)*n;T=vec4(mat3(M)*t.xyz,t.w);U=u;W=w.xyz;gl_Position=VP*w;}'''
SKY='''
uniform vec3 sun;uniform float gz;
vec3 sky(vec3 d,float r){float h=d.z;vec3 z=vec3(.16,.32,.68)*1.05,hz=vec3(.72,.80,.90)*1.15;vec3 s=mix(hz,z,pow(clamp(h,0.,1.),.45));
 vec3 g=vec3(.27,.26,.245)*1.1;float k=mix(.015,.5,r);vec3 c=mix(g,s,smoothstep(-k,k,h));
 float cl=.5+.5*sin(d.x*5.+sin(d.y*7.)*1.3+d.z*9.);c+=vec3(.16)*smoothstep(.55,.95,cl)*smoothstep(.02,.25,h)*(1.-r);
 float a=max(dot(d,sun),0.);c+=vec3(1.,.9,.75)*pow(a,mix(900.,6.,sqrt(r)))*mix(14.,.35,sqrt(r));return c;}'''
FS='''#version 410
in vec3 W;in vec3 N;in vec2 U;in vec4 T;out vec4 o;uniform vec3 eye;uniform mat4 SM;uniform sampler2DShadow shm;uniform sampler2D tb,tm,tn,te;uniform ivec4 has;
uniform vec4 bc;uniform vec2 mr;uniform vec3 em;uniform float nscale;uniform int mode;uniform float acut;uniform float coat;uniform int unlitground;'''+SKY+'''
float sh(vec3 w,vec3 n){vec4 q=SM*vec4(w+n*.03+sun*.02,1);vec3 c=q.xyz/q.w*.5+.5;if(any(lessThan(c,vec3(0)))||any(greaterThan(c,vec3(1))))return 1.;float s=0.;vec2 px=1./vec2(textureSize(shm,0));
 for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++)s+=texture(shm,vec3(c.xy+vec2(i,j)*px*1.1,c.z-.00006));return s/25.;}
vec3 spec(vec3 n,vec3 v,vec3 F0,float r,float s){vec3 l=sun,h=normalize(l+v);float a=r*r,a2=a*a,nh=max(dot(n,h),0.),nv=max(dot(n,v),1e-3),nl=max(dot(n,l),0.),d=nh*nh*(a2-1.)+1.;float D=a2/(3.14159*d*d);
 float k=a*.5;float G=1./((nv*(1.-k)+k)*(nl*(1.-k)+k)*4.);vec3 F=F0+(1.-F0)*pow(1.-max(dot(v,h),0.),5.);vec3 c=vec3(3.3,3.1,2.85)*min(D*G,40.)*F*nl*s;
 vec3 R=reflect(-v,n);vec3 Fe=F0+(max(vec3(1.-r),F0)-F0)*pow(1.-nv,5.);return c+sky(R,r)*Fe;}
void main(){vec4 a=bc;if(has.x==1)a*=texture(tb,U)*vec4(1,1,1,1);if(acut>0.&&a.a<acut)discard;vec3 c=a.rgb;if(has.x==1){vec4 q=texture(tb,U);c=bc.rgb*pow(q.rgb,vec3(2.2));}
 vec3 n=normalize(N),v=normalize(eye-W);if(mode==2){o=vec4(gl_FrontFacing?vec3(.35+.6*max(dot(n,v),0.)):vec3(1,0,0),1);if(dot(n,v)<-.15)o=vec4(1,0,1,1);return;}
 if(mode==1){o=vec4(n*.5+.5,1);return;}
 if(mode==3){o=vec4(fract(U*32.),0,1);return;}
 if(!gl_FrontFacing)n=-n;
 float m=mr.x,r=mr.y;if(has.y==1){vec4 q=texture(tm,U);r*=q.g;m*=q.b;}
 if(has.z==1&&dot(T.xyz,T.xyz)>.1){vec3 t=normalize(T.xyz-n*dot(T.xyz,n)),b=cross(n,t)*T.w;vec3 q=texture(tn,U).xyz*2.-1.;q.xy*=nscale;n=normalize(mat3(t,b,n)*q);}
 r=clamp(r,.03,1.);vec3 F0=mix(vec3(.04),c,m),df=c*(1.-m);float s=sh(W,normalize(N)*sign(dot(N,v)));
 if(mode==4){o=vec4(sky(reflect(-v,n),0.),1);return;}
 vec3 amb=mix(vec3(.33,.32,.30),vec3(.46,.53,.64),.5+.5*n.z)*1.05;vec3 L=df*(amb+vec3(3.3,3.1,2.85)*max(dot(n,sun),0.)*s/1.2)+spec(n,v,F0,r,s);
 if(coat>0.){float f=.04+.96*pow(1.-max(dot(n,v),0.),5.);L=L*(1.-f*coat)+coat*spec(n,v,vec3(.04),.06,s);}
 vec3 e=em;if(has.w==1)e*=pow(texture(te,U).rgb,vec3(2.2));L+=e;o=vec4(L,a.a);}'''
POST='''#version 410
in vec2 q;out vec4 o;uniform sampler2D c,d;uniform vec2 px;uniform float nr,fr,ao;uniform vec2 th;
float lz(vec2 u){float z=texture(d,u).r*2.-1.;return 2.*nr*fr/(fr+nr-z*(fr-nr));}vec3 vp(vec2 u){float z=lz(u);return vec3((u*2.-1.)*th*z,-z);}
void main(){vec3 col=texture(c,q).rgb;float z=lz(q);if(ao>0.&&z<fr*.5){vec3 P=vp(q);vec3 a=vp(q+vec2(px.x,0))-P,a2=P-vp(q-vec2(px.x,0)),b=vp(q+vec2(0,px.y))-P,b2=P-vp(q-vec2(0,px.y));if(abs(a2.z)<abs(a.z))a=a2;if(abs(b2.z)<abs(b.z))b=b2;vec3 n=normalize(cross(a,b));
 float oc=0.,rot=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)*6.28;for(int k=0;k<2;k++){float R=k==0?.25:1.1;float s=0.;for(int i=0;i<20;i++){float an=rot+float(i)*2.39996,rr=R*sqrt((float(i)+.5)/20.);vec2 u=q+vec2(cos(an),sin(an))*rr/(2.*th*z);vec3 D=vp(u)-P;float l=length(D);s+=max(dot(n,D)/(l+1e-4)-.08,0.)*step(l,R*1.6);}oc+=s/20.;}
 col*=clamp(1.-oc*ao,0.,1.);}
 col*=.66;col=(col*(2.51*col+.03))/(col*(2.43*col+.59)+.14);o=vec4(pow(clamp(col,0.,1.),vec3(1./2.2)),1);}'''
class GLB:
    def __init__(s,path):
        d=open(path,'rb').read(); jl=struct.unpack('<I',d[12:16])[0]; s.j=json.loads(d[20:20+jl]); s.b=memoryview(d)[28+jl:]; s.dir=os.path.dirname(path)
    def acc(s,i):
        a=s.j['accessors'][i]; v=s.j['bufferViews'][a['bufferView']]; t={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        return np.frombuffer(s.b,t,a['count']*n,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
def prop(p,P):
    if isinstance(p,dict): return sum(k*P.get(n,0.) for n,k in p['sum'])
    return P.get(p,0.)
def anim_mats(anims,P):
    out={}; vis={}
    for a in anims:
        x=prop(a['prop'],P); 
        if a['type']=='visible': vis[a['node']]=vis.get(a['node'],True) and a['min']<=x<=a['max']; continue
        y=np.interp(x,[t[0] for t in a['table']],[t[1] for t in a['table']]) if 'table' in a else x*a.get('factor',1.)+a.get('offset',0.)
        ax=np.asarray(a['axis'],float); M=np.eye(4)
        if a['type']=='translate': M[:3,3]=ax*y
        else:
            ax=ax/np.linalg.norm(ax); t=np.radians(y); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); R=np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K; pv=np.asarray(a['pivot'],float); M[:3,:3]=R; M[:3,3]=pv-R@pv
        out[a['node']]=M@out.get(a['node'],np.eye(4))            # later entries are applied after earlier ones
    return out,vis
def look(e,t,up=(0,0,1)):
    e=np.asarray(e,float); f=np.asarray(t,float)-e; f/=np.linalg.norm(f); s=np.cross(f,up); s/=np.linalg.norm(s); u=np.cross(s,f); V=np.eye(4); V[0,:3]=s;V[1,:3]=u;V[2,:3]=-f; V[:3,3]=-V[:3,:3]@e; return V
class Viewer:
    def __init__(s,glb=None,js=None,maxtex=8192,livery=None):
        s.c=moderngl.create_standalone_context(require=410); s.g=GLB(glb or MODEL+'/exterior.glb'); s.pr=s.c.program(vertex_shader=VS,fragment_shader=FS); s.sp=s.c.program(vertex_shader=VS,fragment_shader='#version 410\nvoid main(){}')
        s.post=s.c.program(vertex_shader='#version 410\nin vec2 p;out vec2 q;void main(){q=p*.5+.5;gl_Position=vec4(p,0,1);}',fragment_shader=POST)
        s.skyp=s.c.program(vertex_shader='#version 410\nin vec2 p;out vec2 q;void main(){q=p;gl_Position=vec4(p,.999999,1);}',fragment_shader='#version 410\nin vec2 q;out vec4 o;uniform mat4 iv;'+SKY+'void main(){vec4 a=iv*vec4(q,1,1);o=vec4(sky(normalize(a.xyz/a.w),0.),1);}')
        s.tri=s.c.buffer(np.array([-1,-1,3,-1,-1,3],'f4').tobytes()); s.js=js if js is not None else (json.load(open(MODEL+'/exterior.json')) if os.path.exists(MODEL+'/exterior.json') else {}); s.maxtex=maxtex; s.tx={}; s.livery=livery
        s.items=[]; j=s.g.j; par={}
        for i,n in enumerate(j['nodes']):
            for c in n.get('children',[]): par[c]=i
        s.par=par
        for i,n in enumerate(j['nodes']):
            if 'mesh' not in n: continue
            for p in j['meshes'][n['mesh']]['primitives']:
                A=p['attributes']; P=s.g.acc(A['POSITION']); k=len(P); T=s.g.acc(A['TANGENT']) if 'TANGENT' in A else np.zeros((k,4),'f4')
                vb=s.c.buffer(np.hstack([P,s.g.acc(A['NORMAL']),s.g.acc(A['TEXCOORD_0']),s.g.acc(A['TEXCOORD_1']),T]).astype('f4').tobytes()); ib=s.c.buffer(s.g.acc(p['indices']).tobytes()); L=[(vb,'3f 3f 2f 2f 4f','p','n','u','f','t')]
                L2=[(vb,'3f 12x 8x 2f 16x','p','f')]
                s.items.append((i,j['materials'][p['material']],s.c.vertex_array(s.pr,L,ib,skip_errors=True),s.c.vertex_array(s.sp,L2,ib,skip_errors=True),P.mean(0)))
        gp=np.array([[-400,-400,0],[500,-400,0],[500,400,0],[-400,400,0]],'f4'); gv=np.hstack([gp,np.repeat([[0,0,1.]],4,0),gp[:,:2]/10,np.zeros((4,6))]).astype('f4'); s.gb=s.c.vertex_array(s.pr,[(s.c.buffer(gv.tobytes()),'3f 3f 2f 2f 4f','p','n','u','f','t')],s.c.buffer(np.array([0,1,2,0,2,3],'u4').tobytes()),skip_errors=True)
        s.white=s.c.texture((1,1),4,b'\xff'*4)
    def tex(s,i):
        im=s.g.j['images'][s.g.j['textures'][i]['source']]['uri']
        if im not in s.tx:
            f=os.path.join(s.g.dir,im)
            if s.livery and 'liveries/' in im: f=os.path.join(s.g.dir,'liveries',s.livery,os.path.basename(im))
            if not os.path.exists(f): print('missing',f); s.tx[im]=s.white; return s.white
            I=Image.open(f).convert('RGBA')
            if max(I.size)>s.maxtex: I=I.resize([max(1,int(q*s.maxtex/max(I.size))) for q in I.size],Image.BOX)
            t=s.c.texture(I.size,4,I.tobytes()); t.build_mipmaps(); t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR); t.anisotropy=16; s.tx[im]=t
        return s.tx[im]
    def render(s,out,eye,at,fov=35,size=(1920,1080),props={},mode='shaded',flex=0.,gz=-5.55,sun=(-.45,-.62,.64),up=(0,0,1),ao=.9,ground=True,hide=(),only=None,near=None,ortho=None):
        c=s.c; W,H=size; md={'shaded':0,'normal':1,'back':2,'uv':3,'zebra':4,'wire':0}[mode]; sun=np.asarray(sun,float); sun/=np.linalg.norm(sun); names=[n.get('name','') for n in s.g.j['nodes']]
        A,vis=anim_mats(s.js.get('animations',[]),props); wm={}; wv={}
        def world(i):
            if i not in wm: M=A.get(names[i],np.eye(4)); v=vis.get(names[i],True) and names[i] not in hide; p=s.par.get(i); wm[i]=(world(p)[0]@M) if p is not None else M; wv[i]=v and (world(p)[1] if p is not None else True)
            return wm[i],wv[i]
        V=look(eye,at,up); d=np.linalg.norm(np.asarray(eye,float)-at); n_=near or max(.03,min(d*.05,1.)); fr=700.; h=1/np.tan(np.radians(fov)/2); a=W/H; Pm=np.zeros((4,4))
        Pm[0,0]=h/a;Pm[1,1]=h;Pm[2,2]=(fr+n_)/(n_-fr);Pm[2,3]=2*fr*n_/(n_-fr);Pm[3,2]=-1
        if ortho: Pm=np.diag([2/(ortho*a),2/ortho,-2/(fr-n_),1.]); Pm[2,3]=-(fr+n_)/(fr-n_); ao=0
        cen=np.array([33.,0,0]); rad=42.; LV=look(cen+sun*120,cen,(0,0,1)); LP=np.diag([1/rad,1/rad,-1/110.,1]); LP[2,3]=-120/110.; SM=LP@LV
        if not hasattr(s,'st'): s.st=c.depth_texture((8192,8192)); s.st.compare_func='<='; s.st.filter=(moderngl.LINEAR,moderngl.LINEAR); s.sf=c.framebuffer([],s.st)
        s.sf.use(); s.sf.clear(depth=1.); c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.CULL_FACE); s.sp['VP'].write(SM.T.astype('f4').tobytes()); s.sp['flex'].value=flex
        for i,m,va,sv,_ in s.items:
            M,ok=world(i)
            if ok and m.get('alphaMode','OPAQUE')!='BLEND' and (only is None or names[i] in only): s.sp['M'].write(M.T.astype('f4').tobytes()); sv.render()
        ms=c.framebuffer([c.renderbuffer(size,4,samples=4,dtype='f2')],c.depth_renderbuffer(size,samples=4)); ms.use(); ms.clear(.6,.7,.85,1,1.)
        VP=Pm@V; pr=s.pr
        def setu(k,v):
            if k in pr: pr[k].value=v
        if mode in('shaded','wire') and not ortho: c.disable(moderngl.DEPTH_TEST); s.skyp['iv'].write(np.linalg.inv(Pm@np.block([[V[:3,:3],np.zeros((3,1))],[np.zeros((1,3)),np.ones((1,1))]])).T.astype('f4').tobytes()); s.skyp['sun'].value=tuple(sun); c.vertex_array(s.skyp,[(s.tri,'2f','p')]).render(); c.enable(moderngl.DEPTH_TEST)
        elif ortho: ms.clear(1,1,1,1,1.)
        pr['VP'].write(VP.T.astype('f4').tobytes()); setu('eye',tuple(map(float,eye))); setu('sun',tuple(sun)); setu('mode',md); setu('flex',flex); pr['SM'].write(SM.T.astype('f4').tobytes()); s.st.use(0); setu('shm',0)
        for k,u in zip(('tb','tm','tn','te'),(1,2,3,4)): setu(k,u)
        if ground and md==0 and not ortho:
            M=np.eye(4); M[2,3]=gz; pr['M'].write(M.T.astype('f4').tobytes()); setu('has',(0,0,0,0)); setu('bc',(.16,.16,.155,1)); setu('mr',(0.,.85)); setu('em',(0,0,0)); setu('acut',0.); setu('coat',0.); s.gb.render()
        def draw(it):
            i,m,va,_,_c=it; M,ok=world(i)
            if not ok or (only is not None and names[i] not in only): return
            pb=m.get('pbrMetallicRoughness',{}); t=[pb.get('baseColorTexture'),pb.get('metallicRoughnessTexture'),m.get('normalTexture'),m.get('emissiveTexture')]
            for k,x in enumerate(t):
                if x: s.tex(x['index']).use(k+1)
            setu('has',tuple(int(x is not None) for x in t)); setu('bc',tuple(pb.get('baseColorFactor',(1,1,1,1)))); setu('mr',(pb.get('metallicFactor',1.),pb.get('roughnessFactor',1.))); e=m.get('extensions',{}).get('KHR_materials_emissive_strength',{}).get('emissiveStrength',1.) if props.get('night',0) else 0.
            setu('em',tuple(q*e for q in m.get('emissiveFactor',(0,0,0)))); setu('nscale',(t[2] or {}).get('scale',1.)); am=m.get('alphaMode','OPAQUE'); setu('acut',m.get('alphaCutoff',.5) if am=='MASK' else 0.); setu('coat',m.get('extensions',{}).get('KHR_materials_clearcoat',{}).get('clearcoatFactor',0.))
            pr['M'].write(M.T.astype('f4').tobytes()); va.render()
        c.wireframe=(mode=='wire')
        for it in s.items:
            if it[1].get('alphaMode','OPAQUE')!='BLEND': draw(it)
        c.wireframe=False; c.enable(moderngl.BLEND); c.blend_func=moderngl.SRC_ALPHA,moderngl.ONE_MINUS_SRC_ALPHA
        bl=[it for it in s.items if it[1].get('alphaMode')=='BLEND']; bl.sort(key=lambda it:-np.linalg.norm(it[4]-np.asarray(eye)))
        for it in bl:
            if 'glass_cockpit'==it[1]['name'] : c.blend_func=moderngl.SRC_ALPHA,moderngl.ONE_MINUS_SRC_ALPHA
            draw(it)
        c.disable(moderngl.BLEND); rt=c.texture(size,4,dtype='f2'); dt=c.depth_texture(size); dt.compare_func=''; dt.filter=(moderngl.NEAREST,moderngl.NEAREST); rf=c.framebuffer([rt],dt); c.copy_framebuffer(rf,ms)
        ff=c.framebuffer([c.renderbuffer(size,4)]); ff.use(); c.disable(moderngl.DEPTH_TEST); rt.use(0); dt.use(1); po=s.post
        for k,v in dict(c=0,d=1,px=(1/W,1/H),nr=n_,fr=fr,ao=ao if md==0 else 0.,th=(a/h,1/h)).items():
            if k in po: po[k].value=v
        if md in(1,2,3) or ortho: 
            im=Image.frombytes('RGB',size,ff.read(components=3)) ; rf2=np.frombuffer(rt.read(),'f2').reshape(H,W,4)[...,:3]; im=Image.fromarray((np.clip(rf2,0,1)**(1/2.2 if md==0 else 1)*255).astype('u1'))
        else: c.vertex_array(po,[(s.tri,'2f','p')]).render(); im=Image.frombytes('RGB',size,ff.read(components=3))
        im=im.transpose(Image.FLIP_TOP_BOTTOM); 
        if out: im.save(out)
        for x in (ms,rt,dt,rf,ff): x.release()
        c.enable(moderngl.DEPTH_TEST); return im
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--eye',nargs=3,type=float,default=[-30,-45,8]); ap.add_argument('--at',nargs=3,type=float,default=[33,0,0]); ap.add_argument('--fov',type=float,default=35)
    ap.add_argument('--size',nargs=2,type=int,default=[1920,1080]); ap.add_argument('--set',nargs='*',default=[]); ap.add_argument('--glb'); ap.add_argument('--mode',default='shaded'); ap.add_argument('--flex',type=float,default=0); ap.add_argument('--gz',type=float,default=-5.55); ap.add_argument('--livery'); ap.add_argument('--noground',action='store_true'); ap.add_argument('--sun',nargs=3,type=float,default=[-.45,-.62,.64])
    a=ap.parse_args(); Viewer(a.glb,livery=a.livery).render(a.out,a.eye,a.at,a.fov,tuple(a.size),{k:float(v) for k,v in (x.split('=') for x in a.set)},a.mode,a.flex,a.gz,tuple(a.sun),ground=not a.noground)
