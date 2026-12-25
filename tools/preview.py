import sys,os,numpy as np,moderngl; from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
def render(groups,eye,target,out,fov=60,up=(0,1,0),size=(1600,1000)):
    """groups: list of (P(n,3), U, C, texpath|None)"""
    c=moderngl.create_standalone_context(); pr=c.program(vertex_shader='''#version 330
in vec3 p;in vec2 u;in vec3 c;in vec3 n;uniform mat4 M;out vec2 U;out vec3 C;out vec3 N;void main(){gl_Position=M*vec4(p,1);U=u;C=c;N=n;}''',fragment_shader='''#version 330
in vec2 U;in vec3 C;in vec3 N;uniform sampler2D t;uniform int ht;out vec4 o;void main(){vec4 a=ht==1?texture(t,U):vec4(1);if(a.a<.3)discard;vec3 n=normalize(N);if(!gl_FrontFacing)n=-n;float d=.35+.5*max(0,dot(n,normalize(vec3(.4,.8,.5))))+.25*max(0,dot(n,normalize(vec3(-.7,.2,-.3))));o=vec4(pow(C*a.rgb*d,vec3(.8)),1);}''')
    fb=c.framebuffer([c.renderbuffer(size,4)],c.depth_renderbuffer(size)); fb.use(); c.enable(moderngl.DEPTH_TEST); fb.clear(.55,.65,.8,1)
    e=np.array(eye,float);t=np.array(target,float);f=t-e;f/=np.linalg.norm(f);s=np.cross(f,up);s/=np.linalg.norm(s);u=np.cross(s,f)
    V=np.eye(4);V[0,:3]=s;V[1,:3]=u;V[2,:3]=-f;V[:3,3]=-V[:3,:3]@e; a=size[0]/size[1];h=1/np.tan(np.radians(fov)/2);n_,fr=.05,500
    Pm=np.zeros((4,4));Pm[0,0]=h/a;Pm[1,1]=h;Pm[2,2]=(fr+n_)/(n_-fr);Pm[2,3]=2*fr*n_/(n_-fr);Pm[3,2]=-1
    pr['M'].write((Pm@V).T.astype('f4').tobytes())
    for P,U,C,tex in groups:
        if len(P)==0: continue
        N=np.cross(P[1::3]-P[0::3],P[2::3]-P[0::3]); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; N=np.repeat(N,3,0).astype('f4')
        ok=tex and os.path.exists(tex); pr['ht'].value=1 if ok else 0
        if ok:
            im=Image.open(tex).convert('RGBA').transpose(Image.FLIP_TOP_BOTTOM); tx=c.texture(im.size,4,im.tobytes()); tx.build_mipmaps(); tx.use(0)
        vb=c.buffer(np.hstack([P,U,C,N]).astype('f4').tobytes()); c.vertex_array(pr,[(vb,'3f 2f 3f 3f','p','u','c','n')]).render()
    Image.frombytes('RGB',size,fb.read(components=3)).transpose(Image.FLIP_TOP_BOTTOM).save(out); c.release()
