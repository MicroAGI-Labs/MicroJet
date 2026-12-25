"""GPU (OpenGL 4.1 via moderngl) orthographic tree G-buffer baker.
World frame: metres, z up, trunk base at origin. A species is a list of Part (source mesh + affine transform + recolour)."""
import json,os,math
import numpy as np,moderngl
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
FW,FH,NF=256,512,16
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def s2l(c):c=np.asarray(c,np.float32);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def l2s(c):c=np.clip(np.asarray(c,np.float32),0,1);return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)

def is_trunkname(n):return 'trunk' in n
class Asset:
    """one glTF file, memory-mapped; meshes are uploaded lazily"""
    def __init__(s,root,name):
        s.dir=os.path.join(root,name);s.name=name;s.g=json.load(open(os.path.join(s.dir,name+'.gltf')))
        u=s.g['buffers'][0]['uri'];assert os.path.basename(u)==u;s.buf=np.memmap(os.path.join(s.dir,u),np.uint8,'r')
        s.alpha=next((os.path.join(s.dir,'textures',f) for f in sorted(os.listdir(os.path.join(s.dir,'textures'))) if f.endswith('alpha.png')),None)
    def acc(s,i):
        a=s.g['accessors'][i];v=s.g['bufferViews'][a['bufferView']];t=CT[a['componentType']];n=NC[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0)
        st=v.get('byteStride',0);sz=np.dtype(t).itemsize*n
        if st and st!=sz:return np.lib.stride_tricks.as_strided(np.frombuffer(s.buf,t,1,o),(a['count'],n),(st,np.dtype(t).itemsize)).copy()
        return np.frombuffer(s.buf,t,a['count']*n,o).reshape(a['count'],n)
    def prims(s,node):
        n=next(x for x in s.g['nodes'] if x['name'].startswith(s.name+node) or x['name']==node);out=[]
        for p in s.g['meshes'][n['mesh']]['primitives']:
            m=s.g['materials'][p['material']];t=m['pbrMetallicRoughness']['baseColorTexture'];x=t.get('extensions',{}).get('KHR_texture_transform',{});tc=x.get('texCoord',t.get('texCoord',0))
            img=s.g['images'][s.g['textures'][t['index']]['source']]['uri'];nm=m['name'][len(s.name):].strip('_') or 'trunk'
            if s.name=='searsia_burchellii':kind='leaf' if 'leaves' in nm else 'bark'
            else:kind='leaf' if ('leaves' in nm or 'twig' in nm) else 'bark'
            P=s.acc(p['attributes']['POSITION']);N=s.acc(p['attributes']['NORMAL']);k='TEXCOORD_%d'%tc
            UV=s.acc(p['attributes'][k]) if k in p['attributes'] else np.stack([np.arctan2(P[:,0],P[:,2])*.8,P[:,1]*.4],1).astype(np.float32)
            UV=UV*np.float32(x.get('scale',[1,1]))+np.float32(x.get('offset',[0,0]))
            V=np.concatenate([P[:,:1],-P[:,2:],P[:,1:2],N[:,:1],-N[:,2:],N[:,1:2],UV],1).astype(np.float32)
            alpha=s.alpha if (kind=='leaf' or s.name=='searsia_burchellii') else None
            out.append(dict(name=nm,kind=kind,V=V,I=s.acc(p['indices']).astype(np.uint32),diff=os.path.join(s.dir,img),alpha=alpha))
        return out

VS='''#version 410
in vec3 p;in vec3 n;in vec2 t;uniform mat4 M;uniform mat3 Nm;uniform mat4 VP;uniform float prof[17];uniform vec2 pz;uniform vec3 clampR;uniform vec2 zr;uniform vec3 droop;uniform vec2 tier;
out vec3 P;out vec3 N;out vec2 T;out float srcZ;
void main(){vec3 q=(M*vec4(p,1)).xyz;vec3 m=normalize(Nm*n);
 if(droop.z>0.){float d=mix(droop.x,droop.y,clamp(q.z/droop.z,0.,1.));q.z-=d*length(q.xy);m=normalize(m+vec3(q.xy/max(length(q.xy),1e-3),0.)*d*m.z);}
 if(pz.y>pz.x){float h=clamp((q.z-pz.x)/(pz.y-pz.x),0.,1.)*16.;int i=int(min(h,15.));float s=mix(prof[i],prof[i+1],h-float(i));q.xy*=s;m=normalize(vec3(m.xy/max(s,.05),m.z));}
 if(tier.x>0.){float h=q.z/pz.y,f=fract(h*tier.y*(1.+.35*h)+.28*sin(atan(q.y,q.x)*2.+h*17.)+.17*sin(atan(q.y,q.x)*5.+h*31.));f=f<.6?f/.6:(1.-f)/.4;f=f*f*(3.-2.*f);q.xy*=1.+tier.x*(.5-f)*smoothstep(1.,.8,h);}
 if(clampR.y>0.){float r=length(q.xy),a=clampR.x,b=clampR.y-clampR.x;if(r>a)q.xy*=(a+b*(1.-exp(-(r-a)/b)))/r;}
 P=q;N=m;T=t;srcZ=p.z;gl_Position=VP*vec4(q,1);}'''
HASH='''float h13(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);float a=mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z);return a;}
'''
CUT='''uniform sampler2D A;uniform float useA;uniform float aGain;uniform vec3 zr2;
bool cut(){float zz=srcZ+(vn(P*1.1)*.55+h13(P*911.)*.45-.5)*zr2.z;if(P.z<0.||zz<zr2.x||zz>zr2.y)return true;if(useA<.5)return false;float a=texture(A,T).r;float r=h13(P*7919.+gl_FragCoord.xyx*.37);return a*aGain<mix(.35,.65,r)*(1.)&&a*aGain<r*.9+.05;}
'''
FS='''#version 410
in vec3 P;in vec3 N;in vec2 T;in float srcZ;uniform sampler2D C;uniform vec3 viewDir;uniform vec3 mean;uniform vec3 target;uniform float leaf;uniform vec4 var;uniform vec3 cc;uniform vec3 cr;uniform vec4 cl;uniform sampler2D K;uniform vec3 wood;
layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;layout(location=2) out vec4 o2;
'''+HASH+CUT+'''
void main(){if(cut())discard;vec3 c=texture(C,T).rgb;vec3 n=normalize(N);if(dot(n,viewDir)>0.)n=-n;
 float lf=leaf>.5?texture(K,T).r:0.;vec3 cw=c*wood;
 if(leaf>.5){vec3 L=vec3(.2126,.7152,.0722);float l=dot(c,L)/dot(mean,L);vec3 q=mix(vec3(l),c/mean,var.x);q=pow(clamp(q,vec3(.05),vec3(4.)),vec3(var.y));
   float g=vn(P*var.w)*.6+vn(P*var.w*2.7+7.)*.4;float g2=vn(P*var.w*6.+31.);vec3 f=target*q*(1.+var.z*((g-.5)*vec3(1.9,1.15,.5)+(g2-.5)*vec3(.8,.8,.7)));
   vec3 e=normalize((P-cc)/(cr*cr));if(cl.w>0.)e=normalize(e+1.1*normalize(P-cl.xyz));n=normalize(n*.5+e*.5+vec3(0,0,.06));c=mix(cw,f,lf);}
 else c*=target;
 o0=vec4(max(c,vec3(.002)),1);o1=vec4(n,lf);o2=vec4(P,1);}'''
FSD='''#version 410
in vec3 P;in vec3 N;in vec2 T;in float srcZ;
'''+HASH+CUT+'void main(){if(cut())discard;}'
QV='#version 410\nin vec2 p;void main(){gl_Position=vec4(p,0,1);}'
ND=96
RES='''#version 410
uniform sampler2D g0,g1,g2;uniform sampler2DArray D;uniform mat4 LV[%d];uniform float LW[%d];uniform int SS;uniform float bias;uniform float leafOnly;
layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;layout(location=2) out vec4 o2;
float vis(vec3 P){float s=0.,w=0.;for(int i=0;i<%d;i++){vec3 q=(LV[i]*vec4(P,1)).xyz*.5+.5;float z=q.z-bias;vec4 d=textureGather(D,vec3(q.xy,i),0);vec4 b=smoothstep(vec4(-bias*.5),vec4(bias*.5),d-z);s+=LW[i]*dot(b,vec4(.25));w+=LW[i];}return s/w;}
void main(){ivec2 b=ivec2(gl_FragCoord.xy)*SS;vec4 c=vec4(0);vec3 n=vec3(0);float ao=0.,lf=0.,ds=0.;vec3 pm=vec3(0);
 for(int y=0;y<SS;y++)for(int x=0;x<SS;x++){ivec2 u=b+ivec2(x,y);vec4 a=texelFetch(g0,u,0);if(a.a<.5)continue;vec4 m=texelFetch(g1,u,0);c+=a;n+=m.xyz;lf+=m.w;if(((x+y)&1)==0){ao+=vis(texelFetch(g2,u,0).xyz);ds+=1.;}}
 float k=c.a;if(k<.5){o0=vec4(0);o1=vec4(0);o2=vec4(0);return;}if(ds<.5){ao=vis(texelFetch(g2,b+ivec2(SS/2),0).xyz);ds=1.;}
 o0=vec4(c.rgb/k,k/float(SS*SS));o1=vec4(normalize(n+1e-5),ao/ds);o2=vec4(lf/k,0,0,1);}'''%(ND,ND,ND)

def look(right,up,fwd,sx,y0,y1,zR):
    """ortho VP: x in [-sx,sx] along right, y in [y0,y1] along up, depth increasing along fwd (view direction)"""
    m=np.zeros((4,4),np.float32);m[0,:3]=np.array(right)/sx;m[1,:3]=np.array(up)*2/(y1-y0);m[1,3]=-(y1+y0)/(y1-y0);m[2,:3]=np.array(fwd)/zR;m[3,3]=1;return m
def rotz(a):c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0,0],[s,c,0,0],[0,0,1,0],[0,0,0,1]],np.float64)
def tr(x=0,y=0,z=0):m=np.eye(4);m[:3,3]=x,y,z;return m
def sc(x,y=None,z=None):y=x if y is None else y;z=x if z is None else z;return np.diag([x,y,z,1.]).astype(np.float64)
def tilt(a,az):
    c,s=math.cos(a),math.sin(a);r=np.array([[c,0,s,0],[0,1,0,0],[-s,0,c,0],[0,0,0,1]]);return rotz(az)@r@rotz(-az)

class Part:
    def __init__(s,prim,M,target=None,var=(.6,1,.35,1.2),zr=(-1e9,1e9),prof=None,pz=(0,0),clamp=(0,0),aGain=1.,cl=(0,0,0,0),wood=(1,1,1),droop=(0,0,0),zn=0.,tier=(0.,0.)):
        s.prim,s.M,s.target,s.var,s.zr,s.prof,s.pz,s.clamp,s.aGain,s.cl,s.wood,s.droop,s.zn,s.tier=prim,np.asarray(M,np.float64),target,var,zr,prof,pz,clamp,aGain,cl,wood,droop,zn,tier
class GPU:
    def __init__(s,root,ss=8):
        s.ctx=moderngl.create_standalone_context(require=410);c=s.ctx;s.root=root;s.SS=ss
        s.pg=c.program(vertex_shader=VS,fragment_shader=FS);s.pd=c.program(vertex_shader=VS,fragment_shader=FSD);s.pr=c.program(vertex_shader=QV,fragment_shader=RES)
        W,H=FW*ss,FH*ss;s.g=[c.texture((W,H),4,dtype='f2'),c.texture((W,H),4,dtype='f2'),c.texture((W,H),4,dtype='f4')]
        for t in s.g:t.filter=(moderngl.NEAREST,moderngl.NEAREST)
        s.fg=c.framebuffer(s.g,c.depth_texture((W,H)));s.o=[c.texture((FW,FH),4,dtype='f4') for _ in range(3)];s.fo=c.framebuffer(s.o)
        s.DR=1024;s.D=c.texture_array((s.DR,s.DR,ND),1,dtype='f4');s.D.filter=(moderngl.NEAREST,moderngl.NEAREST);s.D.repeat_x=s.D.repeat_y=False
        # depth is rendered to a colour layer through a small copy pass (moderngl cannot attach array layers of depth textures)
        s.dt=c.depth_texture((s.DR,s.DR));s.dt.compare_func='';s.dt.filter=(moderngl.NEAREST,moderngl.NEAREST);s.fd=c.framebuffer(depth_attachment=s.dt)
        s.pc=c.program(vertex_shader=QV,fragment_shader='#version 410\nuniform sampler2D d;layout(location=0) out float o;void main(){o=texelFetch(d,ivec2(gl_FragCoord.xy),0).r;}')
        s.ct=c.texture((s.DR,s.DR),1,dtype='f4');s.fc=c.framebuffer([s.ct]);q=c.buffer(np.float32([-1,-1,3,-1,-1,3]).tobytes())
        s.qr=c.simple_vertex_array(s.pr,q,'p');s.qc=c.simple_vertex_array(s.pc,q,'p');s.tex={};s.mesh={};s.assets={}
    def texture(s,path,srgb):
        k=(path,srgb)
        if k not in s.tex:
            im=Image.open(path)
            if srgb:a=s2l(np.asarray(im.convert('RGB'),np.float32)/255)
            else:a=np.asarray(im.convert('L') if im.mode not in('I;16','I') else im,np.float32);a=(a/(65535. if a.max()>255 else 255.))[...,None]
            t=s.ctx.texture((a.shape[1],a.shape[0]),a.shape[2],a.astype(np.float16).tobytes(),dtype='f2',alignment=1);t.build_mipmaps();t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR);t.anisotropy=16;s.tex[k]=(t,a)
        return s.tex[k][0]
    def mask(s,p):
        """1 where the twig atlas shows needles/leaves, 0 where it shows wood"""
        k=('mask',p['diff'])
        if k not in s.tex:
            C=s.tex[(p['diff'],True)][1] if (p['diff'],True) in s.tex else (s.texture(p['diff'],True),s.tex[(p['diff'],True)][1])[1];n=os.path.basename(p['diff']);h,w=C.shape[:2];y,x=np.mgrid[0:h,0:w];u=(x+.5)/w;v=(y+.5)/h
            if n.startswith('fir'):
                import cv2;b=cv2.GaussianBlur(np.ascontiguousarray(C),(0,0),5);m=np.clip((b[...,1]/(b[...,0]+1e-4)-1.0)/.12,0,1)
            elif n.startswith('pine'):m=np.where((u<.245)&(v<.45)|(u>.62)&(v>.31)&(v<.56)|(u>.58)&(v>.54),1.,np.where((v>.35)&(v+u*.25>.44),.45,0.)).astype(np.float32)
            else:m=np.ones((h,w),np.float32)
            m=np.asarray(m,np.float32)[...,None];t=s.ctx.texture((w,h),1,m.astype(np.float16).tobytes(),dtype='f2',alignment=1);t.build_mipmaps();t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR);s.tex[k]=(t,m)
        return s.tex[k][0]
    def prims(s,asset,node):
        if (asset,node) not in s.mesh:
            if asset not in s.assets:s.assets[asset]=Asset(s.root,asset)
            L=s.assets[asset].prims(node)
            if asset.startswith(('fir','pine')):
                B=next((p for p in L if is_trunkname(p['name'])),None) or next(p for p in L if p['kind']!='leaf' and 'dead' not in p['name']);V=B['V'];z1=V[:,2].max();zs=np.linspace(0,z1,25);c=np.zeros(2);C=[]
                for z in zs:
                    m=np.abs(V[:,2]-z)<z1/40;q=V[m,:2]-c;q=q[np.hypot(q[:,0],q[:,1])<.42]
                    if len(q)>8:c=c+(q.max(0)+q.min(0))/2 if is_trunkname(B['name']) else c+np.median(q,0)
                    C.append(c.copy())
                C=np.array(C)
                for i in (0,1):
                    d=np.convolve(np.pad(C[:,i],2,'edge'),np.ones(5)/5,'valid')
                    for p in L:p['V'][:,i]-=np.interp(p['V'][:,2],zs,d).astype(np.float32)
            for p in L:
                vb=s.ctx.buffer(p['V'].tobytes());ib=s.ctx.buffer(p['I'].tobytes());p['vg']=s.ctx.vertex_array(s.pg,[(vb,'3f 3f 2f','p','n','t')],ib);p['vd']=s.ctx.vertex_array(s.pd,[(vb,'3f 12x 2f','p','t')],ib)
                s.texture(p['diff'],True)
                if p['alpha']:s.texture(p['alpha'],False)
                if p['kind']=='leaf': # mean colour over random points of the triangles, weighted by alpha and leaf mask
                    s.mask(p);rg=np.random.default_rng(1);ti=p['I'].reshape(-1,3);ti=ti[rg.integers(0,len(ti),200000)];r=rg.random((len(ti),2),np.float32);f=r.sum(1)>1;r[f]=1-r[f]
                    U=p['V'][:,6:8];uv=(U[ti[:,0]]+(U[ti[:,1]]-U[ti[:,0]])*r[:,:1]+(U[ti[:,2]]-U[ti[:,0]])*r[:,1:])%1;f=lambda T:T[(uv[:,1]*(T.shape[0]-1)).astype(int),(uv[:,0]*(T.shape[1]-1)).astype(int)]
                    w=f(s.tex[('mask',p['diff'])][1])*(f(s.tex[(p['alpha'],False)][1]) if p['alpha'] else 1.);p['mean']=(f(s.tex[(p['diff'],True)][1])*w).sum(0)/w.sum();p['leafShare']=float(w.mean())
            s.mesh[(asset,node)]=L
        return s.mesh[(asset,node)]
    def draw(s,prog,parts,VP):
        key='vg' if prog is s.pg else 'vd'
        for q in parts:
            p=q.prim;u=lambda n,v:prog[n].__setattr__('value',v) if n in prog else None
            if 'M' in prog:prog['M'].write(q.M.T.astype(np.float32).tobytes())
            if 'Nm' in prog:prog['Nm'].write(np.linalg.inv(q.M[:3,:3]).astype(np.float32).tobytes()) # transpose(inverse) column-major
            prog['VP'].write(VP.T.astype(np.float32).tobytes());u('prof',list(map(float,q.prof if q.prof is not None else [1]*17)));u('pz',tuple(q.pz));u('clampR',(q.clamp[0],q.clamp[1],0.));u('zr2',(*map(float,q.zr),float(q.zn)));u('droop',tuple(map(float,q.droop)));u('tier',tuple(map(float,q.tier)));u('aGain',q.aGain)
            u('useA',1. if p['alpha'] else 0.);u('A',1)
            if p['alpha']:s.texture(p['alpha'],False).use(1)
            if prog is s.pg:
                u('C',0);s.texture(p['diff'],True).use(0);lf=p['kind']=='leaf';u('leaf',1. if lf else 0.);u('mean',tuple(map(float,p['mean'])) if lf else (1,1,1));u('target',tuple(map(float,q.target if q.target is not None else (1,1,1))));u('var',tuple(map(float,q.var)));u('cl',tuple(map(float,q.cl)));u('wood',tuple(map(float,q.wood)));u('K',2)
                if lf:s.mask(p).use(2)
            p[key].render()
    def points(s,parts,step=23,leafAlpha=.3):
        """sampled world positions of (opaque) vertices, for extents"""
        out=[]
        for q in parts:
            V=q.prim['V'][::step if len(q.prim['V'])>50000 else 1];z=V[:,2];m=(z>=q.zr[0])&(z<=q.zr[1])
            if q.prim['alpha'] and len(V)>50000:
                A=s.tex[(q.prim['alpha'],False)][1];uv=V[:,6:8]%1;m&=A[(uv[:,1]*(A.shape[0]-1)).astype(int),(uv[:,0]*(A.shape[1]-1)).astype(int),0]>=0
            P=V[m,:3]@q.M[:3,:3].T+q.M[:3,3]
            if q.droop[2]>0:P=P.copy();P[:,2]-=np.hypot(P[:,0],P[:,1])*(q.droop[0]+(q.droop[1]-q.droop[0])*np.clip(P[:,2]/q.droop[2],0,1))
            if q.pz[1]>q.pz[0]:P=P.copy();P[:,:2]*=np.interp(np.clip((P[:,2]-q.pz[0])/(q.pz[1]-q.pz[0]),0,1),np.linspace(0,1,17),q.prof)[:,None]
            if q.tier[0]>0:h=P[:,2]/q.pz[1];an=np.arctan2(P[:,1],P[:,0]);f=(h*q.tier[1]*(1+.35*h)+.28*np.sin(an*2+h*17)+.17*np.sin(an*5+h*31))%1;f=np.where(f<.6,f/.6,(1-f)/.4);f=f*f*(3-2*f);t=np.clip((1-h)/.2,0,1);P[:,:2]*=(1+q.tier[0]*(.5-f)*t*t*(3-2*t))[:,None]
            if q.clamp[1]>0:
                r=np.hypot(P[:,0],P[:,1])+1e-9;a,b=q.clamp[0],q.clamp[1]-q.clamp[0];f=np.where(r>a,(a+b*(1-np.exp(-(r-a)/b)))/r,1);P=P.copy();P[:,:2]*=f[:,None]
            out.append((P,q.prim['kind']))
        return out
    def ao_maps(s,parts,R,cz):
        c=s.ctx;i=np.arange(ND)+.5;z=1-2*i/ND;ph=i*math.pi*(3-math.sqrt(5));d=np.stack([np.sqrt(1-z*z)*np.cos(ph),np.sqrt(1-z*z)*np.sin(ph),z],1);LV=[];LW=[]
        for k in range(ND):
            f=-d[k];r=np.cross(f,[0,0,1.]);r/=np.linalg.norm(r)+1e-9;u=np.cross(r,f);m=look(r,u,f,R,-R,R,R);m[:,3]-=m[:,:3]@np.array([0,0,cz],np.float32);LV.append(m);LW.append(1.0 if d[k][2]>0 else .45)
            s.fd.use();s.fd.clear(depth=1.);c.enable(moderngl.DEPTH_TEST);c.disable(moderngl.CULL_FACE);s.draw(s.pd,parts,m)
            s.fc.use();c.disable(moderngl.DEPTH_TEST);s.dt.use(0);s.pc['d'].value=0;s.qc.render(moderngl.TRIANGLES);s.D.write(s.ct.read(),viewport=(0,0,k,s.DR,s.DR,1))
        s.pr['LV'].write(np.stack([m.T for m in LV]).astype(np.float32).tobytes());s.pr['LW'].value=LW
    def frame(s,parts,k,row,W,y0,y1,cc,cr,R,bias):
        c=s.ctx;th=2*math.pi*k/NF;vh=np.array([math.cos(th),math.sin(th),0]);r=np.array([vh[1],-vh[0],0]);el=math.radians(40) if row else 0.;v=vh*math.cos(el)-np.array([0,0,1])*math.sin(el);u=vh*math.sin(el)+np.array([0,0,1])*math.cos(el)
        VP=look(r,u,v,W,y0,y1,R*1.5+abs(y1)+1);s.fg.use();s.fg.clear(0,0,0,0,depth=1.);c.enable(moderngl.DEPTH_TEST);c.disable(moderngl.CULL_FACE)
        s.pg['viewDir'].value=tuple(map(float,v));s.pg['cc'].value=tuple(map(float,cc));s.pg['cr'].value=tuple(map(float,cr));s.draw(s.pg,parts,VP)
        s.fo.use();s.fo.clear();c.disable(moderngl.DEPTH_TEST);p=s.pr
        for i,n in enumerate(('g0','g1','g2')):s.g[i].use(i);p[n].value=i
        s.D.use(3);p['D'].value=3;p['SS'].value=s.SS;p['bias'].value=bias;s.qr.render(moderngl.TRIANGLES)
        a,b,l=[np.frombuffer(t.read(),np.float32).reshape(FH,FW,4)[::-1].copy() for t in s.o] # GL bottom-up -> image top-down
        n=b[...,:3];b[...,:3]=np.stack([n@r.astype(np.float32),n[...,2],-(n@vh.astype(np.float32))],-1) # frame space: right, world up, toward viewer (horizontal)
        return a,b,l[...,0]

def light(alb,nrm,ao,sun=(-.55,.62,.56),bg=None):
    """simple sun+sky preview; inputs linear albedo (rgba), normal frame (xyz), ao"""
    s=np.array(sun,np.float32);s/=np.linalg.norm(s);n=nrm/np.maximum(np.linalg.norm(nrm,axis=-1,keepdims=True),1e-4);d=n@s;dif=np.clip(d*.85+.15,0,1);tr=np.clip(-d,0,1)*.25
    sky=.5+.5*n[...,1];E=(dif*np.clip(ao*1.5-.35,0,1))[...,None]*np.float32([3.3,3.0,2.6])+(tr*ao)[...,None]*np.float32([2.2,2.4,.9])+(ao*sky)[...,None]*np.float32([.62,.78,1.05])+(ao*(1-sky)*.35)[...,None]*np.float32([.5,.5,.3])
    c=alb[...,:3]*E*1.55
    if bg is not None:c=c*alb[...,3:]+bg*(1-alb[...,3:])
    return c
def tonemap(c):c=np.maximum(c,0)*.92;return l2s(c*(2.51*c+.03)/(c*(2.43*c+.59)+.14))
def skybg(h,w,ground=.12):
    y=np.linspace(0,1,h)[:,None,None];s=np.float32([.35,.52,.85])*(1-y)+np.float32([.75,.85,.95])*y;g=np.float32([.07,.11,.035]);return np.broadcast_to(np.where(y>1-ground,g,s),(h,w,3)).astype(np.float32)
