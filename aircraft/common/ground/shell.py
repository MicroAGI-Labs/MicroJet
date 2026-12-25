"""Seen-from-outside test and simple shells of vehicles (levels of detail 2 and 3), both from depth pictures made on the CPU."""
import os,subprocess,ctypes as C,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(os.environ.get('TMPDIR','/tmp'),'sky_raster.dylib')
if not os.path.exists(D) or os.path.getmtime(D)<os.path.getmtime(H+'/raster.c'): subprocess.run(['cc','-O3','-shared','-fPIC',H+'/raster.c','-o',D],check=True)
L=C.CDLL(D); F=C.POINTER(C.c_float)
def depth(T,R,res,o=None,wh=None):
    """T: n,3,3 triangles; R: rows right, up, toward the eye; res: pixels per metre -> depth, triangle id, origin"""
    V=T@R.T; o=V.reshape(-1,3).min(0)[:2] if o is None else np.asarray(o,float); w,h=wh or (np.ceil((V.reshape(-1,3).max(0)[:2]-o)*res).astype(int)+1); V=V.copy(); V[...,:2]=(V[...,:2]-o)*res; V=np.ascontiguousarray(V,np.float32); z=np.full((h,w),-1e9,np.float32); i=np.full((h,w),-1,np.int32); L.raster(V.ctypes.data_as(F),len(V),int(w),int(h),z.ctypes.data_as(F),i.ctypes.data_as(C.POINTER(C.c_int))); return z,i,o
def basis(d): d=np.array(d,float); d/=np.linalg.norm(d); r=np.cross([0,0,1],d) if abs(d[2])<.99 else np.array([0,1.,0]); r/=np.linalg.norm(r); return np.stack([r,np.cross(d,r),d])
def seen(T,res=None,n=70,low=-.12):
    """triangles visible from outside (views from slightly below the horizon up to straight above)"""
    res=res or min(260,1500/np.ptp(T.reshape(-1,3),axis=0).max()); s=np.zeros(len(T),bool)
    for k in range(n):
        e=low+(1-low)*(k+.5)/n; a=k*2.399963; c=np.sqrt(max(0,1-e*e)); _,i,_=depth(T,basis((c*np.cos(a),c*np.sin(a),e)),res); s[np.unique(i[i>=0])]=True
    return s
def wheels_of(T,r):
    """(x, outer |y|) of the wheels: places near the ground"""
    P=T.reshape(-1,3); Q=P[(P[:,2]<.06)&(P[:,1]>.3)]; g=np.sort(Q[:,0]); gr=np.split(g,np.where(np.diff(g)>.45)[0]+1); return [((q[0]+q[-1])/2,float(np.percentile(P[(abs(P[:,0]-(q[0]+q[-1])/2)<r*.9)&(P[:,2]<r*.8)&(P[:,1]>0)][:,1],97))) for q in gr if len(q)>3]
def shell(T,M,rubber,ns,zl,wheels,void,rr=.31):
    """T triangles, M material index per triangle -> list of (material, quad corner points) of a symmetric shell with ns cross sections; zl: heights (share of the total) of the side points"""
    WH=wheels_of(T,rr); M=M.copy(); G=T.mean(1)
    for cx,_ in WH: M[(G[:,0]-cx)**2+(G[:,2]-rr)**2<(1.12*rr)**2]=rubber[0]
    lo,hi=T.reshape(-1,3).min(0),T.reshape(-1,3).max(0); HH=hi[2]; res=100; top,ti,to=depth(T,np.array([[1,0,0],[0,1,0],[0,0,1.]]),res); sid,si,so=depth(T,np.array([[-1,0,0],[0,0,1],[0,1,0.]]),res)          # from above; from the left
    def Z(x,y): i=int(np.clip((y-to[1])*res,0,top.shape[0]-1)); j=int(np.clip((x-to[0])*res,0,top.shape[1]-1)); v=top[i,max(0,j-2):j+3]; v=v[v>-1e8]; return float(np.median(v)) if len(v) else np.nan
    def W(x,z): i=int(np.clip((z-so[1])*res,0,sid.shape[0]-1)); j=int(np.clip((-x-so[0])*res,0,sid.shape[1]-1)); v=sid[max(0,i-2):i+3,max(0,j-2):j+3]; v=v[v>-1e8]; return float(np.median(v)) if len(v) else np.nan
    def mt(x,y): i=int(np.clip((y-to[1])*res,0,ti.shape[0]-1)); j=int(np.clip((x-to[0])*res,0,ti.shape[1]-1)); return M[ti[i,j]] if ti[i,j]>=0 else -1
    def ms(x,z): i=int(np.clip((z-so[1])*res,0,si.shape[0]-1)); j=int(np.clip((-x-so[0])*res,0,si.shape[1]-1)); return M[si[i,j]] if si[i,j]>=0 else -1
    e=.04; X=np.arange(lo[0]+e,hi[0]-e,.03); c=np.array([mt(x,.12) for x in X]); ch=[X[i] for i in range(4,len(X)-4) if (c[i-3:i]==c[i-1]).all() and (c[i:i+3]==c[i]).all() and c[i]!=c[i-1]]             # where bonnet, windscreen, roof ... meet
    S=[lo[0]+e,hi[0]-e]
    for x in ch:
        if min(abs(x-s) for s in S)>.16 and len(S)<ns-2: S.append(x)
    while len(S)<ns: S.sort(); g=np.diff(S); k=int(g.argmax()); S.append((S[k]+S[k+1])/2)
    S=np.array(sorted(S)); w0=np.nanpercentile([W(x,.45*HH) for x in X],60); sec=[]
    for x in S:
        h=np.nanmax([Z(x,0),Z(x,.3*w0),.3*HH]); hs=[min(z*HH,h*.93) for z in zl]; w=[W(x,z) for z in hs]; w=[q if np.isfinite(q) else np.nan for q in w]; f=[q for q in w if np.isfinite(q)]; f=f or [w0*.8]
        w=[q if np.isfinite(q) else f[0] for q in w]; w=[max(q,.45*w0) if k<len(w)-1 else max(q,.3*w0) for k,q in enumerate(w)]; w=[min(q,w0*1.03) for q in w]; yr=min(w[-1]*.86,.8*w0); zr=Z(x,yr); zr=zr if np.isfinite(zr) and zr>hs[-1] else hs[-1]+.02; sec.append([(x,a,b) for a,b in zip(w,hs)]+[(x,yr,min(zr,h+.02)),(x,0,h)])
    Q=[]; m=len(zl)
    def major(a): a=[q for q in a if q>=0 and q not in void]; return max(set(a),key=a.count) if a else void[0]
    for a,b in zip(sec[:-1],sec[1:]):
        for k in range(m+1):
            p=[a[k],b[k],b[k+1],a[k+1]]; smp=[]
            for u in(.2,.4,.6,.8):
                for v in(.25,.5,.75): q=(1-v)*((1-u)*np.array(p[0])+u*np.array(p[1]))+v*((1-u)*np.array(p[3])+u*np.array(p[2])); smp.append(ms(q[0],q[2]) if k<m-1 or k==m-1 and abs(p[0][2]-p[3][2])>.15 else mt(q[0],q[1]))
            smp=[q for q in smp if q not in rubber]; mm=major(smp); Q+=[(mm,p),(mm,[(x,-y,z) for x,y,z in p[::-1]])]
    for s,o in((sec[0],1),(sec[-1],-1)):                                                              # rear and front
        fz,fi,fo=depth(T,np.array([[0,-o,0],[0,0,1],[-o,0,0.]]),res)
        for k in range(m+1):
            p=[s[k],s[k+1],(s[k+1][0],-s[k+1][1],s[k+1][2]),(s[k][0],-s[k][1],s[k][2])]; zz=(s[k][2]+s[k+1][2])/2; r=[]
            for y in np.linspace(-.8,.8,9)*s[k][1]:
                i=int(np.clip((zz-fo[1])*res,0,fi.shape[0]-1)); j=int(np.clip((-o*y-fo[0])*res,0,fi.shape[1]-1)); r.append(M[fi[i,j]] if fi[i,j]>=0 else -1)
            Q.append((major(r),p if o<0 else p[::-1])) if p[0]!=p[1] else None
    tri=[]
    for mm,p in Q: tri+=[(mm,(p[0],p[1],p[2])),(mm,(p[0],p[2],p[3]))]
    if wheels:
        for cx,yo in WH:
            a=np.linspace(0,2*np.pi,wheels,endpoint=False)
            for sg in(1,-1):
                P=[(cx+rr*np.cos(t),sg*(yo+.01),rr+rr*np.sin(t)) for t in a]; Pi=[(x,sg*(yo-.2),z) for x,_,z in P]; rim=[(cx+.62*rr*np.cos(t),sg*(yo+.012),rr+.62*rr*np.sin(t)) for t in a]; f=lambda t:t if sg<0 else t[::-1]
                for k in range(wheels):
                    n=(k+1)%wheels; tri+=[(rubber[0],f((P[k],P[n],rim[n]))),(rubber[0],f((P[k],rim[n],rim[k])))]
                    if wheels>7: tri+=[(rubber[0],f((Pi[k],Pi[n],P[n]))),(rubber[0],f((Pi[k],P[n],P[k])))]
                    if 0<k<wheels-1: tri.append((-2,f((rim[0],rim[k],rim[n]))))
    return tri
