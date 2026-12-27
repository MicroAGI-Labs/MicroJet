"""Cabin of the 757 and 767 flight deck, in the frame of lay757.py: the parts of shell777.py laid round the nose of the type, with its own glareshield (thin beside the mode control panel).  Pane 2 opens on both types."""
from lay757 import *
import shell777 as S7,ped757; use(S7)
from shell777 import *
import shell as S350,shell737 as H7
use(sys.modules[__name__])
from main777 import GS
S7.CHK,S7.FEZ=(12.,.431) if Z7 else (45.,.462); S7.X0=X0=1.10 if Z7 else 1.12; S7.XW=XW=REAR+.03; S7.OVR=OVR=float(AFT_O[0]); S7.ped777=ped757.Q; S7.YL=YL=.835 if Z7 else .845
ZW=.60 if Z7 else .62                                                        # height below which an edge point of the windshield counts as its lower edge
TAIL=[(1.886,.735,HL-.010),(1.940,.806,HL-.036),(1.984,.862,HL-.076),(2.022,.930,HL-.120),(2.054,1.010,HL-.160),(2.076,1.075,HL-.188)] if Z7 else [(1.886,.735,HL-.010),(1.944,.818,HL-.036),(1.994,.890,HL-.074),(2.034,.965,HL-.118),(2.066,1.045,HL-.156)]
# ------------------------------------------------------------------------------------------------ lining under the sharp brow above the windshield
_K=[]
def _tree():
    """points of the skin with their normals: the lining keeps its full distance from the nearest of them"""
    if not _K:
        from scipy.spatial import cKDTree
        X,V=np.meshgrid(Ux(np.arange(.92,2.75,.0055)),np.arange(-126,126.1,.42),indexing='ij'); U_,V_=X.ravel(),V.ravel(); P=F(U_,V_); N=fd_normal(F,U_,V_); _K.extend((cKDTree(P),P,N))
    return _K
_L=S7.LIN
def push(p,want):
    """where the skin bends sharply a parallel surface folds over itself: moves such points inwards until they are as far from the skin as wanted; second result = direction into the cabin"""
    K,P,N=_tree(); p=np.array(p,float); q=p.reshape(-1,3); w=np.broadcast_to(np.asarray(want,float),p.shape[:-1]).reshape(-1); low=np.flatnonzero(q[:,0]<2.60)
    for _ in range(4):
        if not len(low): break
        d,i=K.query(q[low]); k=d<w[low]-.0012; low,i,d=low[k],i[k],d[k]; e=q[low]-P[i]; e=np.where((d>.02)[:,None],e/np.maximum(d,1e-6)[:,None],-N[i]); q[low]=P[i]+e*w[low][:,None]
    return q.reshape(p.shape)
def LIN(d=0.): return lambda U,V: push(_L(d)(U,V),depth(U,V)+d)
S7.LIN=LIN
def sheet(d,us,vs,reg,holes):
    m=trim(LIN(d),us,vs,reg,holes,eps=1e-3); K,P,N=_tree(); a,b,c=(m.P[m.F[:,k]] for k in range(3)); f=np.cross(b-a,c-a); inn=fd_normal(F,m.UV[:,0],m.UV[:,1])*-1.; s=(f*inn[m.F].sum(1)).sum(1)<0; m.F[s]=m.F[s][:,::-1]; f[s]*=-1; n=np.zeros_like(m.P); [np.add.at(n,m.F[:,k],f) for k in range(3)]; q=np.round(m.P/2e-5).astype(np.int64); _,g=np.unique(q,axis=0,return_inverse=True); g=g.ravel(); t=np.zeros((g.max()+1,3)); np.add.at(t,g,n); m.N=unit(t[g]+1e-12); bad=(m.N*inn).sum(1)<.3; m.N[bad]=inn[bad]; return m
S7.sheet=sheet
def lip_line():
    ei,eo,f,v=GS['r']; o=lambda e,k=.007: tuple(np.r_[(e-f*k)[:2],HL]); w=np.array([2.092,lin_y(2.092,.420 if Z7 else .430)+.055,HL-(.206 if Z7 else .186)])
    return np.array([(MCP_TOP[0]-.007,0.,HL),(MCP_TOP[0]-.007,.22,HL),(MCP_TOP[0]-.007,.41,HL),(MCP_TOP[0]-.004,.4395,HL)]+[o(ei+(eo-ei)*t) for t in(.06,.35,.7,.96)]+[*TAIL,tuple(w)])
def glareshield():
    n=180; P,N,W=ring3(pane(1)); j=sorted([i for i in range(len(P)) if P[i,2]<ZW and W[i,2]<-.15 and P[i,1]>.085],key=lambda i:P[i,1]); B1=(P-N*.085+W*.040)[j]; B1=B1[B1[:,2]<(.455 if Z7 else .530)]; P2,N2,W2=ring3(pane(2)); j2=sorted([i for i in range(len(P2)) if W2[i,2]<-.5 and P2[i,0]>1.86],key=lambda i:P2[i,0]); B2=(P2-N2*.085+W2*.040)[j2]
    LIP=lip_line(); w_=LIP[-1]; B=np.vstack([[B1[0][0]-.012,0,B1[0][2]],B1[::3],B2[::2]]); B=B[np.r_[True,np.linalg.norm(np.diff(B,axis=0),axis=1)>.012]]; e=np.argmin(np.abs(B[:,0]-(w_[0]-.012))); B=curve(B[:e+1],n); B[-8:]=B[-8:]+(w_-B[-8:])*np.linspace(0,1,8)[:,None]; A,tA,eA=S7.bull(LIP,n); B=np.stack([np.interp(tA,np.linspace(0,1,n),B[:,k]) for k in range(3)],1)
    T=[]
    for a,b,e_ in zip(A,B,eA):
        a=a-[0,0,(1-e_)*S7.H2]; d=b-a; Lh=np.hypot(d[0],d[1]); fw=np.r_[d[:2]/Lh,0] if Lh>.012 else fw; r=min(.012,max(.003,Lh*.13)); k=min(1.,Lh/.10); r,k=max(.0006,r*e_),k*e_; pts=[a+fw*min(.055,Lh*.45)+[0,0,-.0135*k],a+fw*min(.012,Lh*.2)+[0,0,-.0135*k]]+[a+fw*(r-r*np.cos(t))+np.array([0,0,-r+r*np.sin(t)]) for t in np.linspace(-.9,np.pi/2,10)]+[a+fw*r+(b-a-fw*r)*t+np.array([0,0,1])*(np.sin(np.pi*t)*.006*min(1,Lh/.35)**2) for t in np.linspace(0,1,30)[1:]]; T.append(pts)
    S7.BE=B; G=np.array(T); m=grid(np.concatenate([G[::-1]*[1,-1,1],G[1:]])); tadd('glareshield',m if m.N[:,2].mean()>0 else m.flip(),9.)
    K,tK,eK=S7.bull(LIP,160); t=np.gradient(K[:,:2],axis=0); nr=np.c_[t[:,1],-t[:,0]]; nr/=np.linalg.norm(nr,axis=1,keepdims=True); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K[:,:2],axis=0),axis=1))]; sy=lambda y: np.interp(y,K[:,1],s); k1,k2=sy(ROW_W/2000+.001),sy(.655); hh=np.interp(s,[0,k1-.004,k1+.004,k2,k2+.12,s[-1]],[.108,.108,.068,.066,.050,.056]); of=np.interp(s,[0,k1,k2,k2+.03,s[-1]],[.0125,.0125,.012,.010,.009]); f=[]; global SOF; SOF=S7.SOF=[]
    for p,n_,h,o,e_,kk in zip(K,nr,hh,of,eK,np.interp(tK,tA,np.clip(np.linalg.norm((B-A)[:,:2],axis=1)*.13/.012,.25,1.))): v=np.r_[n_,0]; c_=p-[0,0,S7.H2]; SOF.append(c_+(p-v*.012+[0,0,-h-.0085]-c_)*e_); f.append([c_+(t_-c_)*e_ for t_ in(p-v*.010+[0,0,-.011*kk],p-v*.001+[0,0,-.012*kk],p+v*o+[0,0,-h],p+v*(o-.004)+[0,0,-h-.006],p-v*.012+[0,0,-h-.0085])])
    f=np.array(f); m=grid(np.concatenate([f[::-1]*[1,-1,1],f[1:]])); tadd('soft_black',m if m.N[:,0].mean()>0 else m.flip(),9.)
    for sd in(-1,1):
        add('flood_light',sweep([np.array([p+np.r_[-v*.020,0]+[dx,0,-h-.0125+dz] for dx,dz in((-.005,0),(-.004,-.002),(.004,-.002),(.005,0))])*[1,sd,1] for p,v,h in list(zip(K,nr,hh))[:int(np.searchsorted(s,k1-.035))]],None,closed=False))
        # chart clip on the glareshield in front of each pilot
        i=int(np.argmin(np.abs(A[:,1]-SEAT_Y))); a,b=A[i],B[i]; c=a+(b-a)*.17+[0,0,.012]; add('lever_black',bbox(c*[1,sd,1],(.05,.20,.006),rot((0,0,1),-sd*np.degrees(np.arctan2(.101,.2175))),bev=.002)); add('metal_dark',bbox((c+[-.004,0,.007])*[1,sd,1],(.016,.10,.008),rot((0,0,1),-sd*np.degrees(np.arctan2(.101,.2175))),bev=.003))
def compass():
    c=np.array([1.800,0.,.985] if Z7 else [1.862,0.,.972])
    with moved(c-np.array([2.60,0,1.105])): S350.compass()
    P,N=ins(c[0]-.005,y=0.); add('black_plastic',bbox((c[0]-.002,0,(P[2]+c[2]+.028)/2),(.024,.028,max(.02,P[2]-c[2]-.008)),bev=.003)); add('white_paint',bbox((c[0]+.0185,0,c[2]-.053),(.0012,.062,.026),rot((0,1,0),14),bev=0)); add('black_plastic',bbox((c[0]+.0175,0,c[2]-.053),(.0012,.068,.032),rot((0,1,0),14),bev=0))
def under_glareshield(n0):
    """removes the lower parts of window frames and strips that lie inside the glareshield"""
    from scipy.spatial import cKDTree
    if H7.FAIR is not None:                                                  # the smooth lining of liner.py stays closed; only the sill of the windshield would look out under the glareshield
        Ls=sc.nodes['Cockpit']['trim_frame']; T=np.concatenate([g.P for g,_ in sc.nodes['Cockpit']['glareshield']]); K=cKDTree(T[:,:2])
        for i,(g,fx) in enumerate(Ls):
            if g.P is not None and len(g.F)>4000:
                c=g.P[g.F]; d,k=K.query(c[...,:2].reshape(-1,2)); d,k=d.reshape(-1,3),k.reshape(-1,3); hide=((c[...,2]<T[k,2]+.036)&(c[...,2]<S7.FEZ+.068)&(c[...,2]>S7.FEZ+.004)&(c[...,0]<1.82)&(np.abs(c[...,1])>.14)&(d<.075)).all(1); Ls[i]=(Mesh(g.P,g.N,g.F[~hide],g.UV),fx)
        return
    T=np.concatenate([g.P[g.N[:,2]>.3] for g,_ in sc.nodes['Cockpit']['glareshield']]); K=cKDTree(T[:,:2])
    for mt in('trim_frame','rubber_black'):
        Ls=sc.nodes['Cockpit'][mt]
        for i,(g,fx) in enumerate(Ls):
            c=g.P[g.F]; d,k=K.query(c[...,:2].reshape(-1,2),k=5); z=T[k,2].max(1).reshape(-1,3); hide=(c[...,2]<z-.010).any(1)&((c[...,2]<z+.012)&(c[...,0]<2.03)).all(1)&(d[:,0].reshape(-1,3).min(1)<.05)&(d[:,0].reshape(-1,3).max(1)<.17)
            if hide.any(): Ls[i]=(Mesh(g.P,g.N,g.F[~hide],g.UV),fx)
def build():
    for n in('lip_line','glareshield','compass','under_glareshield'): setattr(S7,n,globals()[n])
    S7.build()
