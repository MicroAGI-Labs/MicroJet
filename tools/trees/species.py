"""Eight forest-grade species assembled from the scanned sources. build(g,name) -> dict(parts, meta)."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from treelib import *
D=math.radians
def is_trunk(p):return 'trunk' in p['name']
def leafpts(g,parts,step=61):return np.concatenate([p for p,k in g.points(parts,step) if k=='leaf'])
def warp(g,parts,H,prof,lo=.45,hi=2.2,q=97,skip=lambda p:is_trunk(p)):
    """radial warp so that the q-percentile crown radius follows prof(h) (metres)"""
    P=leafpts(g,parts);r=np.hypot(P[:,0],P[:,1]);h=P[:,2]/H;f=[]
    for i in range(17):
        c=i/16;m=np.abs(h-c)<.045;f.append(prof(c)/max(np.percentile(r[m],q),1e-3) if m.sum()>60 else np.nan)
    f=np.array(f);i=np.arange(17);ok=~np.isnan(f);f=np.clip(np.interp(i,i[ok],f[ok]),lo,hi);f=np.convolve(np.pad(f,1,'edge'),[.2,.6,.2],'valid')
    for p in parts:
        if not skip(p.prim):p.prof=f;p.pz=(0,H)
def crown_copy(g,src,node,M,target,var,zr=(-1e9,1e9),wood=(1,1,1),trunk=False,dead=False,bark=(1,1,1),barkzr=None,droop=(0,0,0),zn=0.,aGain=1.):
    out=[]
    for p in g.prims(src,node):
        if p['kind']=='leaf':out.append(Part(p,M,target,var,zr,wood=wood,droop=droop,zn=zn,aGain=aGain))
        elif is_trunk(p):
            if trunk:out.append(Part(p,M,bark,zr=(-1e9,1e9)))
        elif 'dead' in p['name']:
            if dead:out.append(Part(p,M,bark))
        else:out.append(Part(p,M,bark if not any(is_trunk(q) for q in g.prims(src,node)) else wood,zr=barkzr or zr,droop=droop,zn=zn))
    return out
def jit(rng,c,h=.10,l=.12):c=np.array(c);w=rng.normal(0,h);return c*np.exp(rng.normal(0,l))*np.array([1+w,1,1-w*.5])

# ---------------------------------------------------------------- conifers
TOP={('fir_tree_01','_a'):18.84,('fir_tree_01','_b'):13.97,('fir_sapling_medium','_a'):8.74,('fir_sapling_medium','_b'):7.68,('fir_sapling_medium','_c'):5.75,('pine_tree_01','_a'):20.29,('pine_tree_01','_c'):17.45}
def stack(g,src,items,T,rng,var,H,droop,topcut=.80,h=.05,l=.08,zn=0.,lowcut=None,**kw):
    """items: (node,yaw,xy scale,z scale,dz); the first one keeps its leader, the others are cut below it so that there is a single tip"""
    out=[]
    for i,(n,a,sx,sz,dz) in enumerate(items):
        top=(H*(topcut+(.965-topcut)*((i*.618)%1))-dz)/sz if i else 1e9;lo=lowcut.get(n,-1e9) if lowcut else -1e9
        k=dict(kw)
        if i:k['trunk']=k['dead']=False
        out+=crown_copy(g,src,n,tr(0,0,dz)@rotz(D(a))@sc(sx,sx,sz),jit(rng,T,h,l),var,zr=(lo,top),zn=zn,droop=(*droop,H),**k)
    return out
def spruce_tall(g):
    """Picea abies, forest-edge form: slim spire, drooping tiers, foliage to the ground. fir_tree_01 a+b crowns, dropped and layered."""
    T=np.array([.031,.054,.0225]);rng=np.random.default_rng(3);H=13.4
    p=stack(g,'fir_tree_01',[('_a',0,1,1,-5.45),('_a',118,1,.985,-5.6),('_a',236,.96,.965,-4.95),('_b',60,1.0,1.36,-5.45),('_b',185,1.02,1.32,-4.9),('_b',300,.98,1.28,-5.2)],T,rng,(.45,.9,.45,.9),H,(.20,.62),zn=2.2,wood=(.40,.35,.32),trunk=True,bark=(.50,.47,.45))
    warp(g,p,H,lambda h:2.75*(1-h)**.98*(.82+.18*min(1,h/.12))+.05,lo=.30,hi=1.7)
    for q in p:
        if not is_trunk(q.prim):q.tier=(.27,11.)
    return dict(parts=p,kind='conifer',source='fir_tree_01 (a,b)',natural=30.,target=T)
def spruce_wide(g):
    """Younger, broader open-grown spruce/fir with visible branch tiers."""
    T=np.array([.036,.061,.026]);rng=np.random.default_rng(5);H=8.3
    p=stack(g,'fir_sapling_medium',[('_a',0,1,1,-.45),('_a',97,.98,.985,-.65),('_a',200,.95,.96,-.3),('_a',290,.9,.94,-.6),('_b',40,1.1,1.12,-.5),('_b',160,1.12,1.10,-.7),('_b',262,1.08,1.08,-.4),('_a',150,.7,1.0,-.5),('_b',330,.75,1.1,-.45)],T,rng,(.45,.9,.45,1.2),H,(.12,.45),zn=1.4,wood=(.45,.38,.34),bark=(.45,.38,.34))
    warp(g,p,H,lambda h:2.1*(1-h)**.86*(.86+.14*min(1,h/.12))+.04,lo=.35,hi=1.7,skip=lambda p:False)
    for q in p:q.tier=(.15,9.)
    return dict(parts=p,kind='conifer',source='fir_sapling_medium (a,b)',natural=20.,target=T)
def pine(g):
    """Pinus sylvestris: bare lower bole, layered dense rounded crown."""
    T=np.array([.035,.057,.023]);rng=np.random.default_rng(7);H=20.0
    p=stack(g,'pine_tree_01',[('_a',0,1,1,-.3),('_a',125,1,.99,-.2),('_a',245,.97,.97,0),('_c',60,1.02,1.15,-.3),('_c',190,1.0,1.14,-.1),('_c',310,1.0,1.12,-.1)],T,rng,(.25,.85,.45,.7),H,(.10,.42),topcut=.96,zn=3.6,lowcut={'_a':7.6,'_c':6.4},wood=(.34,.36,.24),trunk=True,dead=True,bark=(.80,.60,.48),aGain=1.35)
    warp(g,p,H,lambda h:4.0*np.clip(1-((h-.62)/.395)**2,.012,1)**.62 if h>.62 else 4.0*np.clip(1-((.62-h)/.40)**2.6,.3,1),lo=.62,hi=1.35)
    return dict(parts=p,kind='conifer',source='pine_tree_01 (a,c)',natural=26.,target=T)
def larch(g):
    """Larix decidua / younger conifer: light green, airy, narrow, visible limbs."""
    T=np.array([.052,.083,.030]);rng=np.random.default_rng(11);H=7.6
    p=stack(g,'fir_sapling_medium',[('_b',0,1,1,-.12),('_b',130,.96,.98,-.25),('_c',70,1,1.34,-.2),('_c',215,1,1.30,-.05),('_a',300,.80,.86,-.2)],T,rng,(.45,.9,.42,1.1),H,(.05,.35),zn=1.3,wood=(.55,.47,.40),bark=(.55,.47,.40))
    warp(g,p,H,lambda h:1.42*(1-h)**.74*(.66+.34*min(1,h/.16))+.04,lo=.35,hi=1.6,skip=lambda p:False)
    return dict(parts=p,kind='conifer',source='fir_sapling_medium (a,b,c)',natural=24.,target=T)

# ---------------------------------------------------------------- broadleaf: scanned foliage clumps over a dome, scanned limbs inside
CL={'small':('tree_small_02','_LOD0',(.15,-.76,3.15),1.55),'isl1':('island_tree_01','_LOD0',(.03,.17,3.0),2.2),'isl2':('island_tree_02','_LOD0',(.07,-.9,2.35),1.75),'jac':('jacaranda_tree','_LOD0',(-.7,.4,11.),9.5),'sea':('searsia_burchellii','_large',(.35,-.2,1.6),1.9)}
def clump(g,kind,c,R,yaw,axis,target,var,wood,squash=.85,limbs=True):
    a,n,cc,rr=CL[kind];k=R/rr;az=math.atan2(axis[1],axis[0]);ti=math.acos(np.clip(axis[2],-1,1));M=tr(*c)@tilt(ti,az)@rotz(yaw)@sc(k,k,k*squash)@tr(-cc[0],-cc[1],-cc[2]);out=[]
    for p in g.prims(a,n):
        if p['kind']=='leaf':out.append(Part(p,M,target,var,cl=(c[0],c[1],c[2],1),wood=wood))
        elif limbs and not is_trunk(p) and 'branch' in p['name']:out.append(Part(p,M,wood))
    return out
def dome(rng,n,c,r,up=-.45,shell=(.60,.80)):
    """jittered fibonacci directions over an ellipsoid from its top down to z=up"""
    out=[]
    for i in range(n):
        z=1-(1-up)*(i+.5)/n;ph=i*math.pi*(3-math.sqrt(5))+rng.normal(0,.22);z=np.clip(z+rng.normal(0,.05),-1,1);s=math.sqrt(max(0,1-z*z));d=np.array([s*math.cos(ph),s*math.sin(ph),z]);out.append((d,np.array(c)+d*np.array(r)*rng.uniform(*shell)))
    return out
def limbs(g,src,node,M,bark):return [Part(p,M,bark) for p in g.prims(src,node) if is_trunk(p)]
def broad(g,seed,T,c,r,n,Rr,kinds,wood,trunk,var=(.30,.85,.42,.45),up=-.45,inner=5,squash=.85,lean=.55,hj=.05,lj=.09,shell=(.62,.80)):
    rng=np.random.default_rng(seed);parts=list(trunk);R=np.mean(r[:2])
    for d,p in dome(rng,n,c,r,up,shell)+[(np.array([0,0,1.]),np.array(c)+rng.normal(0,.22,3)*np.array(r)) for _ in range(inner)]:
        ax=d*lean+np.array([0,0,1-lean*.6]);ax/=np.linalg.norm(ax);k=kinds[rng.integers(len(kinds))]
        parts+=clump(g,k,p,R*rng.uniform(*Rr),rng.uniform(0,6.28),ax,jit(rng,T,hj,lj),var,wood,squash)
    return parts
def oak(g):
    """Quercus-like: broad heavy billowing crown on a short bole."""
    T=np.array([.056,.094,.030]);tk=limbs(g,'jacaranda_tree','_LOD0',tr(-.2,.2,-.5)@sc(.95,.95,1.0),(.29,.33,.35))
    p=broad(g,21,T,(0,0,11.3),(8.6,8.6,8.6),36,(.31,.43),['small','isl1'],(.30,.27,.22),tk,up=-.84,inner=9)
    for q in p[len(tk):]:q.clamp=(8.6,10.6)
    return dict(parts=p,kind='broadleaf',source='tree_small_02 + island_tree_01 (limbs jacaranda_tree)',natural=21.,target=T)
BSEED=int(os.environ.get('BSEED','5'))
def beech(g):
    """Fagus-like: tall ovoid, dense fine-textured crown, smooth grey bole."""
    T=np.array([.050,.098,.029]);tk=limbs(g,'island_tree_02','_LOD0',tr(0,0,-.9)@sc(2.4,2.4,5.6),(.58,.57,.55))
    p=broad(g,BSEED,T,(0,0,15.6),(7.4,7.4,12.6),50,(.31,.43),['small','isl2'],(.32,.29,.26),tk,up=-.92,squash=1.,inner=10,shell=(.66,.79))
    warp(g,p,29.,lambda h:7.9*np.clip(1-abs((h-.50)/.54)**2.3,.03,1)**.62,lo=.6,hi=1.35)
    return dict(parts=p,kind='broadleaf',source='tree_small_02 + island_tree_02',natural=30.,target=T)
def poplar(g):
    """Slender birch/poplar-like: narrow upright airy crown, pale stem."""
    T=np.array([.062,.110,.035]);tk=[Part(p,tr(-.15,.1,-.3)@sc(1.05,1.05,4.6),(1.5,1.6,1.75)) for p in g.prims('tree_small_02','_LOD0') if is_trunk(p)]
    p=broad(g,47,T,(0,0,12.4),(2.9,2.9,11.0),34,(.42,.66),['small'],(.42,.38,.34),tk,up=-.95,squash=1.25,lean=.35,inner=8)
    warp(g,p,24.,lambda h:3.5*np.clip(1-abs((h-.42)/.60)**2.,.02,1)**.75,lo=.35,hi=1.5)
    return dict(parts=p,kind='broadleaf',source='tree_small_02',natural=24.,target=T)
def shrub(g):
    """Small tree / hazel-like bush: rounded, foliage to the ground."""
    T=np.array([.064,.114,.035]);tk=[Part(p,sc(.75),(.35,.31,.27)) for p in g.prims('searsia_burchellii','_large') if p['name']!='leaves']
    return dict(parts=broad(g,59,T,(0,0,2.75),(2.05,2.05,3.0),28,(.42,.60),['isl1','isl2','small'],(.34,.30,.25),tk,up=-.93,inner=6),kind='broadleaf',source='island_tree_01/02 + tree_small_02 (stems searsia_burchellii)',natural=6.,target=T)
ORDER=[('spruce_tall',spruce_tall),('spruce_wide',spruce_wide),('pine',pine),('larch',larch),('oak',oak),('beech',beech),('poplar',poplar),('shrub',shrub)]
def finish(g,s):
    parts=s['parts'];P=[p for p,k in g.points(parts,2)];A=np.concatenate(P);A=A[A[:,2]>=0];L=leafpts(g,parts,17);H=A[:,2].max()*1.008;W=np.hypot(A[:,0],A[:,1]).max()*1.02
    lo,hi=np.percentile(L,1,0),np.percentile(L,99,0);cc=(lo+hi)/2;cr=np.maximum((hi-lo)/2,1e-3)*1.15
    if s['kind']=='conifer':cc=np.array([0,0,lo[2]]);cr=np.array([W,W,(hi[2]-lo[2])*1.05]) # upper half-ellipsoid: normals tilt upwards like a cone's flank
    a=math.radians(40);rr=np.hypot(A[:,0],A[:,1]);y0=min(0,(A[:,2]*math.cos(a)-rr*math.sin(a)).min());y1=(A[:,2]*math.cos(a)+rr*math.sin(a)).max();m=.012*(y1-y0);s.update(H=H,W=W,cc=cc,cr=cr,y0=y0-m,y1=y1+m,R=.5*math.hypot(H,2*W)*1.02);return s
