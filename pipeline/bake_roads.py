"""Road and railway bridges as 3D structures and the routes of the moving road traffic.
  python bake_roads.py bridges   -> <world>/brg/x_y.bin   (same vertex format and tiles as <world>/bld, see bake_buildings.py; Scenery.mm loads both)
  python bake_roads.py traffic   -> <world>/traffic.bin   (routes with travel times, read by Traffic.mm)
Sources: swissTLM3D (centre lines with real heights) and, abroad, OpenStreetMap (raw/vec/road_*.gpkg from extract_roads.py; heights of bridges are interpolated between their ends)."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from common import *
import json,glob,struct,zlib,time,collections,pickle,math; import numpy as np, shapely, pyogrio
from functools import lru_cache
VEC=RAW+'/vec'; TLM=glob.glob(VEC+'/tlm/**/*.gpkg',recursive=True)[0]
WORLD=os.path.join(ROOT,'data','world') if not os.environ.get('SKY_WORLD') else ROOT+os.environ['SKY_WORLD']
VT=np.dtype([('x','<i2'),('y','<i2'),('z','<u2'),('kind','u1'),('seed','u1'),('nx','<i2'),('ny','<i2'),('u','<i2'),('v','<i2'),('col','<u4')])
# ---------------------------------------------------------------- heights of the finished world: the ground exactly as the game draws it
class World:
    def __init__(s,d):
        s.d=d; b=open(d+'/index.bin','rb').read(); nf,nt=struct.unpack('<2I',b[:8]); o=8; s.f=[]
        for _ in range(nf): l,=struct.unpack('<I',b[o:o+4]); s.f.append(b[o+4:o+4+l].decode()); o+=4+l
        R=np.frombuffer(b,np.dtype([('typ','u1'),('L','u1'),('file','<u2'),('x','<u4'),('y','<u4'),('size','<u4'),('off','<u8')]),nt,o); R=R[R['typ']==1]
        s.k={L:None for L in range(3,14)}
        for L in s.k: q=R[R['L']==L]; k=(q['x'].astype(np.int64)<<32)|q['y']; i=np.argsort(k); s.k[L]=(k[i],q[i])
    def tile(s,r):
        with open(f"{s.d}/pak/{s.f[r['file']]}",'rb') as f: f.seek(int(r['off'])); b=f.read(int(r['size']))
        lo,sc=struct.unpack('<2f',b[:8]); lh,=struct.unpack('<I',b[16:20]); t=np.frombuffer(zlib.decompress(b[24:24+lh],-15),np.uint8); n=259*259; h=(t[:n].astype(np.uint16)|(t[n:2*n].astype(np.uint16)<<8)).reshape(259,259).copy()
        h[:,0]=np.cumsum(h[:,0],dtype=np.uint16); return lo+sc*np.cumsum(h,1,dtype=np.uint16).astype(np.float64)
    def z(s,E,N):
        E=np.asarray(E,float); N=np.asarray(N,float); z=np.full(E.shape,np.nan); rest=np.arange(len(E))
        for L in range(3,14):
            if not len(rest) or not len(s.k[L][0]): continue
            T=tsize(L); fx=(E[rest]-OE)/T; fy=(N[rest]-ON)/T; key=(np.floor(fx).astype(np.int64)<<32)|np.floor(fy).astype(np.int64); K,Q=s.k[L]; i=np.clip(np.searchsorted(K,key),0,len(K)-1); ok=K[i]==key; ix=np.where(ok)[0]; o=np.argsort(key[ix],kind='stable'); ix=ix[o]
            if len(ix):
                cut=np.concatenate([[0],np.where(np.diff(key[ix]))[0]+1,[len(ix)]])
                for a,b in zip(cut[:-1],cut[1:]):
                    q=ix[a:b]; h=s.tile(Q[i[q[0]]]); u=(fx[q]-np.floor(fx[q]))*256+1; v=(1-(fy[q]-np.floor(fy[q])))*256+1; c=np.minimum(257,u.astype(int)); r=np.minimum(257,v.astype(int)); p=u-c; w=v-r
                    z[rest[q]]=(h[r,c]*(1-p)+h[r,c+1]*p)*(1-w)+(h[r+1,c]*(1-p)+h[r+1,c+1]*p)*w
            rest=rest[~ok]
        return z
# ---------------------------------------------------------------- the network
#           0 motorway carriageway  1 expressway  2 main road, wide  3 main road  4 minor through road  5 slip road  6 other road  7 railway
WID=       {0:11.8,                 1:11.0,       2:10.4,            3:8.6,       4:7.0,                5:6.6,       6:5.0,        7:4.7}
SW={'Autobahn':0,'Autostrasse':1,'10m Strasse':2,'8m Strasse':3,'6m Strasse':4,'Einfahrt':5,'Ausfahrt':5,'4m Strasse':6,'3m Strasse':6}
OS={'motorway':0,'trunk':1,'primary':2,'secondary':3,'tertiary':4,'motorway_link':5,'trunk_link':5,'primary_link':5,'unclassified':6,'residential':6,'rail':7}
class Link: __slots__=('p','cls','one','br','hid','d','lanes','ch','sep','mat','ramp')
def network():
    """all roads and the railway bridges as Link: p (n,3), z nan abroad; one: 1 = driven in the direction of p, 0 both ways, 2 one direction, not known which"""
    L=[]
    _,_,g,f=pyogrio.raw.read(TLM,layer='tlm_strassen_strasse',columns=['objektart','kunstbaute','richtungsgetrennt','verkehrsbeschraenkung','verkehrsbedeutung','kreisel'],where="objektart IN ("+','.join(f"'{k}'" for k in SW)+")")
    for q,o,k,r,kr,vb,bd in zip(shapely.from_wkb(g),*f):   # pyogrio returns the columns in the order of the file
        l=Link(); l.p=shapely.get_coordinates(q,include_z=True); l.cls=SW[o]; k=str(k); l.br='ruecke' in k and 'edeckt' not in k and 'Treppe' not in k; l.hid=k.startswith(('Tunnel','Unterfuehrung','Galerie','Gedeckt','in/auf')); l.sep=r=='Wahr'; l.ramp=o if l.cls==5 else ''
        if l.cls==1 and l.sep: l.cls=0
        l.one=2 if (l.cls in(0,5) or (l.sep and l.cls<=3)) else 0; l.d=1. if l.cls!=4 else .8 if bd=='Durchgangsstrasse' else .35 if bd=='Verbindungsstrasse' else .10
        if l.cls==6 or kr=='Wahr' or str(vb) not in ('Keine','k_W','None'): l.d=0
        l.lanes=2; l.ch=True; l.mat=0; L.append(l)
    _,_,g,f=pyogrio.raw.read(TLM,layer='tlm_oev_eisenbahn',columns=['objektart','kunstbaute','anzahl_spuren'],where="kunstbaute='Bruecke'")
    for q,o,k,n in zip(shapely.from_wkb(g),*f): l=Link(); l.p=shapely.get_coordinates(q,include_z=True); l.cls=7; l.br=True; l.hid=False; l.sep=False; l.ramp=''; l.one=0; l.d=0; l.lanes=2 if str(n)=='2' else 1; l.ch=True; l.mat=1 if 'Schmal' in o else 0; L.append(l)
    n0=len(L); tr=shapely.STRtree([shapely.LineString(l.p[:,:2]) for l in L if l.cls<6]); big=[l for l in L if l.cls<6]
    for p in sorted(glob.glob(VEC+'/road_*.gpkg')):
        _,_,g,f=pyogrio.raw.read(p,layer='road'); G=shapely.from_wkb(g); G=[(q,r) for q,r in zip(G,zip(*f)) if q is not None and not q.is_empty and q.geom_type=='LineString']
        mid=shapely.line_interpolate_point(np.array([q for q,_ in G]),.5,normalized=True); near=np.zeros(len(G),bool); near[np.unique(tr.query(mid,predicate='dwithin',distance=14)[0])]=True
        for (q,(c,one,br,tu,la)),s in zip(G,near):
            if s: continue                                   # already in the Swiss data
            l=Link(); a=shapely.get_coordinates(q); l.p=np.column_stack([a,np.full(len(a),np.nan)]); l.cls=OS[c]; l.br=bool(br) and not tu; l.hid=bool(tu); l.sep=one!=0; l.ramp=''; l.mat=0
            if one==-1: l.p=l.p[::-1].copy()
            if l.cls==1 and one: l.cls=0
            l.one=1 if one else 0; l.d={2:.8,3:.55,4:.3,6:0,7:0}.get(l.cls,1.); l.lanes=max(1,la) if l.cls==0 and la else 2 if l.cls==0 else 1; l.ch=False; L.append(l)
    # several OSM extracts overlap at their borders
    seen=set(); O=[]
    for l in L:
        k=(round(l.p[0,0],1),round(l.p[0,1],1),round(l.p[-1,0],1),round(l.p[-1,1],1),len(l.p))
        if k in seen and not l.ch: continue
        seen.add(k); O.append(l)
    print('links',len(O),'Swiss',n0,flush=True); return O
def densify(p,step):
    """points at most `step` apart along the polyline, vertices kept unless closer than 1.5 m to the last one"""
    d=np.hypot(*np.diff(p[:,:2],axis=0).T); k=np.concatenate([[True],d>1e-3]); p=p[k]
    if len(p)<2: return p
    d=np.hypot(*np.diff(p[:,:2],axis=0).T); s=np.concatenate([[0],np.cumsum(d)]); o=[0.]
    for a,b in zip(s[:-1],s[1:]):
        n=max(1,int(math.ceil((b-a)/step))); o+=[a+(b-a)*i/n for i in range(1,n+1)]
    o=np.array(o); keep=[0]
    for i in range(1,len(o)-1):
        if o[i]-o[keep[-1]]>=1.5 and o[-1]-o[i]>=1.5: keep.append(i)
    o=o[keep+[len(o)-1]]; return np.column_stack([np.interp(o,s,p[:,i]) for i in range(p.shape[1])])
def tang(p):
    d=np.diff(p[:,:2],axis=0); l=np.hypot(*d.T)[:,None]+1e-9; d/=l; t=np.vstack([d[:1],d[:-1]*l[1:]+d[1:]*l[:-1],d[-1:]]); return t/(np.hypot(*t.T)[:,None]+1e-9)
# ---------------------------------------------------------------- bridges
def bridge_lines(L,W):
    """consecutive bridge links joined; heights completed; returns lines (points at most 9 m apart) with height above ground, and {link: line index or -1 where the terrain already carries the road}"""
    grp=collections.defaultdict(list)
    for i,l in enumerate(L):
        if l.br: grp[(l.cls,l.ch,l.mat,l.lanes if l.cls in(0,7) else 1)].append(i)
    out=[]; of={}
    for k,ix in grp.items():
        g=shapely.line_merge(shapely.multilinestrings([shapely.linestrings(L[i].p) if k[1] else shapely.linestrings(L[i].p[:,:2]) for i in ix])); parts=[q for q in shapely.get_parts(g) if q.length>.5]
        t=shapely.STRtree(parts); mid=shapely.points([shapely.get_coordinates(shapely.linestrings(L[i].p[:,:2]).interpolate(.5,normalized=True))[0] for i in ix]); a,b=t.query_nearest(mid,max_distance=.6,all_matches=False)
        for i,j in zip(a,b): of[ix[i]]=len(out)+int(j)
        for q in parts: c=shapely.get_coordinates(q,include_z=True); out.append(dict(p=densify(c,9.),k=k))
    n=np.cumsum([0]+[len(b['p'])+2 for b in out]); E=np.empty(n[-1]); N=np.empty(n[-1])
    for b,i in zip(out,n):                                           # plus one point 3 m beyond either end: the abutments
        p=b['p']; t=tang(p); E[i:i+len(p)]=p[:,0]; N[i:i+len(p)]=p[:,1]; m=i+len(p); E[m],N[m]=p[0,:2]-t[0]*3; E[m+1],N[m+1]=p[-1,:2]+t[-1]*3
    Z=W.z(E,N); kept=0
    for b,i in zip(out,n):
        p=b['p']; m=len(p); g=Z[i:i+m]; e0,e1=Z[i+m],Z[i+m+1]; s=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(p[:,:2],axis=0).T))]); b['len']=s[-1]; b['s']=s
        if not b['k'][1]: p[:,2]=e0+(e1-e0)*s/max(s[-1],1e-3)
        b['g']=g; h=p[:,2]-g; b['ok']=bool(np.isfinite(h).all() and s[-1]>4 and h.max()>1.6 and np.abs(h).max()<260); kept+=b['ok']
    print('bridges',len(out),'above the ground',kept,'length km',round(sum(b['len'] for b in out if b['ok'])/1000),flush=True); return out,of
def octe(n):
    n=n/(np.abs(n).sum(1,keepdims=True)+1e-12); s=np.where(n[:,:2]>=0,1.0,-1.0); o=np.where(n[:,2:3]>=0,n[:,:2],(1-np.abs(n[:,1::-1]))*s); return np.clip(np.round(o*.5*65535),-32767,32767).astype(np.int16)
lin=lambda r,g,b: sum(int(math.sqrt(c)*255)<<8*i for i,c in enumerate((r,g,b)))
ROAD,BALLAST=lin(.20,.20,.20),lin(.20,.175,.15); CONC=[lin(.44,.42,.385),lin(.40,.385,.36),lin(.36,.35,.33),lin(.47,.45,.41)]; STONE=[lin(.34,.31,.265),lin(.30,.28,.25),lin(.37,.33,.27)]
class Mesh:
    def __init__(s): s.q=[]            # blocks of quads: (n,4,3), kind, colour, seed, (n,4,2) uv
    def add(s,A,B,C,D,kind,col,seed,uv=None):
        q=np.stack([A,B,C,D],1).astype(float)
        if uv is None:
            u=np.hypot(*(q[:,1]-q[:,0])[:,:2].T); u0=np.concatenate([[0],np.cumsum(u)])[:-1]%64; uv=np.stack([np.stack([u0,q[:,0,2]%64],1),np.stack([u0+u,q[:,0,2]%64+(q[:,1,2]-q[:,0,2])],1),np.stack([u0+u,q[:,0,2]%64+(q[:,2,2]-q[:,0,2])],1),np.stack([u0,q[:,0,2]%64+(q[:,3,2]-q[:,0,2])],1)],1)
        s.q.append((q,kind,col,seed,uv))
    def box(s,c,t,nv,a,b,z0,z1,kind,col,seed):
        """upright box, centre c, half sizes a along t and b along nv"""
        P=[c+t*x*a+nv*y*b for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]; f=lambda p,z:np.array([*p,z]); A=[];B=[];C=[];D=[]
        for i in range(4): p,q=P[i],P[(i+1)%4]; A.append(f(p,z0));B.append(f(q,z0));C.append(f(q,z1));D.append(f(p,z1))
        s.add(np.array(A),np.array(B),np.array(C),np.array(D),kind,col,seed)
def build(b,j,M,road):
    p=b['p'].copy(); cls,ch,mat,lanes=b['k']; w=WID[cls]+(3.6*(lanes-2) if cls==0 else 4.2*(lanes-1) if cls==7 else 0); s=b['s']; Ln=b['len']; h=p[:,2]-b['g']; seed=(j*37)&255; p[:,2]+=.10
    t=tang(p); nv=np.column_stack([-t[:,1],t[:,0]]); at=lambda x:np.array([np.interp(x,s,p[:,i]) for i in range(3)]); tan=lambda x:(lambda v:v/np.hypot(*v))(np.array([np.interp(x,s,t[:,i]) for i in range(2)])); gr=lambda x:np.interp(x,s,b['g'])
    ext=np.vstack([p[0]-np.array([*t[0]*2.5,(p[1,2]-p[0,2])/max(s[1],1)*2.5]),p,p[-1]+np.array([*t[-1]*2.5,(p[-1,2]-p[-2,2])/max(s[-1]-s[-2],1)*2.5])]); nx=np.vstack([nv[:1],nv,nv[-1:]])       # the deck reaches a little into the ground at both ends
    P=lambda y,z,e=ext,m=nx:np.column_stack([e[:,:2]+m*y,e[:,2]+z]); hw=w/2
    strip=lambda A,B,kind,col,uv=None:M.add(A[:-1],A[1:],B[1:],B[:-1],kind,col,seed,uv)
    ex=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(ext[:,:2],axis=0).T))]); a_=(ex-np.floor(ex/64)*64)[:-1]; d_=np.diff(ex); uvd=np.stack([np.stack([a_,np.full_like(a_,hw)],1),np.stack([a_+d_,np.full_like(a_,hw)],1),np.stack([a_+d_,np.full_like(a_,-hw)],1),np.stack([a_,np.full_like(a_,-hw)],1)],1)
    hm=float(h.max()); stone=mat==1 and hm>5 and Ln>24; C=STONE[j%3] if stone else CONC[j%4]; K=32|(16 if stone else 0)
    M.add(P(hw,0)[:-1],P(hw,0)[1:],P(-hw,0)[1:],P(-hw,0)[:-1],33,BALLAST if cls==7 else ROAD,cls|(min(lanes,7)<<3)|(64 if mat else 0),uvd)   # the shader paints the lanes: seed = class, lanes, narrow gauge
    q=ext[:,:2]; SEG.append(np.column_stack([q[:-1],q[1:],np.full(len(q)-1,hw+3.5),np.minimum(np.r_[h[:1],h],np.r_[h,h[-1:]])]))
    pa,pt=(1.05,.34) if cls in(0,1,5) else (.95,.24) if cls!=7 else (.55,.35)
    for y in(1,-1): strip(P(y*hw,0),P(y*hw,pa),K,C); strip(P(y*hw,pa),P(y*(hw+pt),pa),K,C); strip(P(y*(hw+pt),pa),P(y*(hw+pt),-.45),K,C)
    if stone:                                                        # masonry viaduct with round arches
        S=min(max(hm*.55,8.),18.); n=max(1,int(round(Ln/S))); S=Ln/n; tp=max(1.6,S*.16); r=(S-tp)/2; X=[];Zl=[]
        for i in range(n):
            x0=i*S; c=x0+S/2; X+=[x0,x0+tp/2]; Zl+=[None,None]
            for a in np.linspace(0,math.pi,11): x=c-r*math.cos(a); X.append(x); Zl.append((c,r*math.sin(a)))
            X+=[x0+S-tp/2,x0+S]; Zl+=[None,None]
        Q=np.array([at(x) for x in X]); TT=np.array([tan(x) for x in X]); V=np.column_stack([-TT[:,1],TT[:,0]]); g=np.array([gr(x) for x in X]); lo=np.empty(len(X)); crown={}
        for i,q in enumerate(Zl): lo[i]=g[i]-2.5 if q is None else max(np.interp(q[0],s,p[:,2])-1.25-r+q[1],g[i]-2.5)
        sp=lambda y,z:np.column_stack([Q[:,:2]+V*y,z]); hs=hw+pt*.6
        for y in(1,-1): A,B=sp(y*hs,lo),sp(y*hs,Q[:,2]-.3); m=np.diff(np.array(X))>1e-4; M.add(A[:-1][m],A[1:][m],B[1:][m],B[:-1][m],K,C,seed)
        A,B=sp(hs,lo),sp(-hs,lo); M.add(A[:-1],A[1:],B[1:],B[:-1],K,C,seed)
        return
    # concrete: slab with a narrower girder below, piers where nothing passes underneath
    S=min(max(hm*.9+16,22.),62.); n=max(1,int(round(Ln/S))); S=Ln/n; tk=min(max(S/19.,.55),3.2); tk=min(tk,max(.5,hm*.5)); bw=hw*(.62 if w>6 else .74)
    for y in(1,-1): strip(P(y*(hw+pt),-.45),P(y*bw,-.62),K,C); strip(P(y*bw,-.62),P(y*bw*.86,-tk),K,C)
    strip(P(bw*.86,-tk),P(-bw*.86,-tk),K,C)
    a=min(max(hm*.035+.45,.5),1.9); bb=min(bw*.72,3.4)
    for i in range(1,n):
        for o in(0,3,-3,6,-6,9,-9,12,-12):
            x=i*S+o
            if not 5<x<Ln-5 or abs(o)>S*.42: continue
            c=at(x); g=gr(x)
            if c[2]-tk-g<1.2: break
            q=road.query(shapely.Point(c[0],c[1]).buffer(bb+4.2)); bad=False
            for r in q: l=RL[r]; bad|=shapely.distance(shapely.Point(c[0],c[1]),RG[r])<WID[l.cls]/2+max(a,bb*.8)+.5
            if bad: continue
            T_=tan(x); M.box(c[:2],T_,np.array([-T_[1],T_[0]]),a,bb,g-3,c[2]-tk+.15,K,C,seed); break
# ---------------------------------------------------------------- portals: where a road or railway goes below the ground
DARK=lin(.006,.006,.007)
def moving_areas():
    """points on taxiways and stands, points on runways"""
    Q=[]
    def walk(o):
        if isinstance(o,list) and len(o)>=2 and all(isinstance(v,(int,float)) for v in o[:2]) and 2.4e6<o[0]<2.9e6 and 1e6<o[1]<1.4e6: Q.append(o[:2])
        elif isinstance(o,(list,dict)): [walk(v) for v in (o.values() if isinstance(o,dict) else o)]
    walk(json.load(open(WORLD+'/taxi.json'))); X=[]
    for ap in json.load(open(WORLD+'/nav.json'))['airports']:
        for r in ap['runways']: a,b=[np.array([e['e'],e['n']]) for e in r['ends'][:2]]; X+=[a+(b-a)*t for t in np.linspace(0,1,int(np.hypot(*(b-a))//20)+2)]
    return np.array(Q),np.array(X)
def portals(L,M,W):
    from scipy.spatial import cKDTree
    G=collections.defaultdict(list); hid=shapely.STRtree([shapely.linestrings(l.p[:,:2]) for l in L if l.hid and l.ch])
    c6=[l for l in L if l.ch and l.cls==6 and not l.br]; near=np.zeros(len(c6),bool); near[np.unique(hid.query([shapely.linestrings(l.p[:,:2]) for l in c6],predicate='dwithin',distance=40)[0])]=True
    for l in [l for l in L if l.ch and l.cls<6 and not l.br]+[l for l,k in zip(c6,near) if k]: G[(l.cls,0,1)].append(shapely.linestrings(l.p))
    _,_,g,f_=pyogrio.raw.read(TLM,layer='tlm_oev_eisenbahn',columns=['objektart','anzahl_spuren'],where="kunstbaute<>'Bruecke'")
    for q,o,n in zip(shapely.from_wkb(g),*f_): G[(7,1 if 'Schmal' in o else 0,2 if str(n)=='2' else 1)].append(q)
    Ls=[]                                                           # (cls, narrow, tracks, points 2 m apart, true heights?)
    for k,v in G.items():
        for q in shapely.get_parts(shapely.line_merge(shapely.multilinestrings(v))):
            if q.length>8: Ls.append((k,densify(shapely.get_coordinates(q,include_z=True),2.),True))
    H=collections.defaultdict(list)
    for l in L:
        if l.hid and not l.ch: H[(l.cls,0,1)].append(shapely.linestrings(l.p[:,:2]))
    for k,v in H.items():
        for q in shapely.get_parts(shapely.line_merge(shapely.multilinestrings(v))):
            if q.length>20: p=densify(shapely.get_coordinates(q),2.); Ls.append((k,np.column_stack([p,np.zeros(len(p))]),False))
    n=np.cumsum([0]+[len(p) for _,p,_ in Ls]); A=np.concatenate([p for _,p,_ in Ls]); g=W.z(A[:,0],A[:,1]); C=[]
    for (k,p,real),i in zip(Ls,n):
        m=len(p); gz=g[i:i+m]
        for dr in(1,-1):
            q=p[::dr]; h=gz[::dr]; s=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(q[:,:2],axis=0).T))]); need=2.7 if k[0]==6 else 3.9
            if real: d=h-q[:,2]; ix=np.where((d[1:]>=.7)&(d[:-1]<.7))[0]+1
            else: d=h-h[0]; ix=np.where((d[1:]>=.7)&(d[:-1]<.7))[0][:1]+1; ix=ix[s[ix]<40]
            for j in ix:
                e=np.searchsorted(s,s[j]+14); w=d[j:e+1]
                if not np.isfinite(w).all() or w.max()<need: continue
                b=j+int(np.argmax(w>=need)); below=d[b:]<need*.7; r=s[b+int(np.argmax(below))]-s[b] if below.any() else s[-1]-s[b]
                if r<4 or (not real and (r<110 or w.max()<6)): continue   # abroad the terrain is too coarse for underpasses
                a0=max(0,j-3); t=q[min(m-1,j+3),:2]-q[a0,:2]; t/=np.hypot(*t)+1e-9; C.append((k,q[j,:2],q[j,2] if real else h[0],t,w.max(),r,real))
    print('portal candidates',len(C),flush=True)
    P=np.array([c[1] for c in C]); Q,X=moving_areas(); ok=(cKDTree(Q).query(P)[0]>45)&(cKDTree(X).query(P)[0]>75); C=[c for c,o in zip(C,ok) if o]
    keep=[]; seen=collections.defaultdict(list)                     # one per mouth
    for c in sorted(C,key=lambda c:-c[5]):
        kk=(round(c[1][0]/20),round(c[1][1]/20)); near=[o for x in(-1,0,1) for y in(-1,0,1) for o in seen[(kk[0]+x,kk[1]+y)]]
        if any(np.hypot(*(o[1]-c[1]))<6 and o[3]@c[3]>.5 and abs(o[2]-c[2])<4 for o in near): continue
        seen[kk].append(c); keep.append(c)
    C=keep; S=np.arange(-9,14.1,.5); hw=np.array([(WID[c[0][0]]+(4.2*(c[0][2]-1) if c[0][0]==7 else 0))/2+(.9 if c[0][0]<6 else .5) for c in C]); P=np.array([c[1] for c in C]); T=np.array([c[3] for c in C]); V=np.column_stack([-T[:,1],T[:,0]]); Z=np.array([c[2] for c in C]); O=np.array([-.8,0,.8])
    # neighbours at the same level limit the width to either side
    K=[(l.p,l.cls) for l in L if l.cls<6 and not l.br]+[(p,k[0]) for k,p,r in Ls if k[0]==7]; tr=shapely.STRtree([shapely.linestrings(p[:,:2]) for p,_ in K])
    pts=P[:,None,None]+T[:,None,None]*S[None,:,None,None]+V[:,None,None]*(O[None,None,:,None]*hw[:,None,None,None]); gz=W.z(pts[...,0].ravel(),pts[...,1].ravel()).reshape(pts.shape[:3])-Z[:,None,None]; cnt=collections.Counter()
    for c,a,p,t,v,z,d in zip(C,hw,P,T,V,Z,gz):
        cls=c[0][0]; at=[]
        for o in range(3):
            u=np.where(d[:,o]>=.45)[0]; u=u[(S[u]>-7)]; r=[i for i in u if i==0 or d[i-1,o]<.45]; r=min(r,key=lambda i:abs(S[i])) if r else None; at.append(np.nan if r is None else S[r])
        sR,sC,sL=at; sC=0. if np.isnan(sC) else sC; lim=.95*a
        sl=(np.nan_to_num(sL,nan=sC)-np.nan_to_num(sR,nan=sC))/(1.6*a); sl=0. if abs(sl)<.08 else float(np.clip(sl,-.9,.9)); s0=min(sC,(np.nan_to_num(sL,nan=sC)+np.nan_to_num(sR,nan=sC))/2)-.25
        u=v+t*sl; u=u*1.0                                          # along the face: 1 m to the left moves sl metres on
        aL=aR=a; eL=eR=2.4
        for r in tr.query(shapely.linestrings([p-v*22,p+v*22])):
            q=shapely.intersection(shapely.linestrings(K[r][0][:,:2]),shapely.linestrings([p-v*22,p+v*22]))
            for x in shapely.get_coordinates(q):
                y=float((x-p)@v)
                if abs(y)<max(1.5,.5*(a+WID[K[r][1]]/2)): continue         # merges right here: one opening for both
                kz=K[r][0]; i=int(np.argmin(np.hypot(kz[:,0]-x[0],kz[:,1]-x[1])))
                if np.isfinite(kz[i,2]) and abs(kz[i,2]-z)>4.5: continue
                h=abs(y)/2
                if y>0: aL=min(aL,h-.15); eL=min(eL,max(.15,h-aL))
                else: aR=min(aR,h-.15); eR=min(eR,max(.15,h-aR))
        if min(aL,aR)<1.6: cnt['narrow']+=1; continue
        top=c[4]; arch=c[5]>110 and top>6.5 and cls!=6; oh=min({7:6.2 if not c[0][1] else 5.2,6:4.3}.get(cls,5.3),max(top-.45,2.3))
        if arch: oh=min(7.4 if cls!=7 else 6.6,top-.6)
        hh=min(max(top+.95,oh+.9),oh+2.6); f=lambda y,s,h:np.array([*(p+t*(s0+s)+u*y),z+h]); seed=len(keep)*7&255; col=CONC[int(abs(p[0])+abs(p[1]))%4]; y=np.linspace(-aR,aL,13 if arch else 2); mid=(aL-aR)/2; half=(aL+aR)/2
        yo=(oh*.42+(oh*.58)*np.sqrt(np.clip(1-((y-mid)/half)**2,0,1))) if arch else np.full(len(y),oh); F,B=-1.3,0.
        def quads(a_,b_,c_,d_,kc): M.add(np.array(a_),np.array(b_),np.array(c_),np.array(d_),32,kc,seed)
        ya,yb=y[:-1],y[1:]; ha,hb=yo[:-1],yo[1:]
        quads([f(q,B,-1.2) for q in ya],[f(q,B,-1.2) for q in yb],[f(q,B,h) for q,h in zip(yb,hb)],[f(q,B,h) for q,h in zip(ya,ha)],DARK)          # the dark inside
        quads([f(q,F,h) for q,h in zip(ya,ha)],[f(q,F,h) for q,h in zip(yb,hb)],[f(q,F,hh) for q in yb],[f(q,F,hh) for q in ya],col)                   # face above the opening
        quads([f(q,F,h) for q,h in zip(ya,ha)],[f(q,F,h) for q,h in zip(yb,hb)],[f(q,B,h) for q,h in zip(yb,hb)],[f(q,B,h) for q,h in zip(ya,ha)],col)   # vault
        yl=[(-aR-eR,-aR),(aL,aL+eL)]; quads([f(q,F,-2.5) for q,_ in yl],[f(q,F,-2.5) for _,q in yl],[f(q,F,hh) for _,q in yl],[f(q,F,hh) for q,_ in yl],col)
        j_=[(-aR,yo[0]),(aL,yo[-1])]; quads([f(q,F,-2.5) for q,_ in j_],[f(q,B,-2.5) for q,_ in j_],[f(q,B,h) for q,h in j_],[f(q,F,h) for q,h in j_],col)
        l_,r_=-aR-eR,aL+eL; quads([f(l_,F,hh),f(l_,B+.3,-2.5),f(l_,F,-2.5),f(r_,F,-2.5)],[f(r_,F,hh),f(r_,B+.3,-2.5),f(l_,B+.3,-2.5),f(r_,B+.3,-2.5)],[f(r_,B+.3,hh),f(r_,B+.3,hh),f(l_,B+.3,hh),f(r_,B+.3,hh)],[f(l_,B+.3,hh),f(l_,B+.3,hh),f(l_,F,hh),f(r_,F,hh)],col)   # coping, back, ends
        cnt[('arch' if arch else 'lid',cls)]+=1; POR.append([*(p+t*s0),z,math.degrees(math.atan2(t[0],t[1]))%360,cls,c[5],top])
    print('portals',sum(v for k,v in cnt.items() if k!='narrow'),dict(cnt),flush=True); np.save(ROOT+'/logs/portals.npy',np.array(POR))
POR=[]
RL=[];RG=[];SEG=[]
def write_tiles(M,out):
    q=np.concatenate([a[0] for a in M.q]); n=[len(a[0]) for a in M.q]; kind=np.repeat([a[1] for a in M.q],n); col=np.repeat(np.array([a[2] for a in M.q],np.uint32),n); seed=np.repeat([a[3] for a in M.q],n); uv=np.concatenate([a[4] for a in M.q])
    c=q.mean(1); T=tsize(5); X=np.floor((c[:,0]-OE)/T).astype(np.int64); Y=np.floor((c[:,1]-ON)/T).astype(np.int64); N=np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1]); l=np.linalg.norm(N,axis=1); ok=l>1e-4; N=N/np.maximum(l,1e-9)[:,None]; N[(kind&1)==1]*=np.sign(N[(kind&1)==1][:,2:3]); key=X*100000+Y; key[~ok]=-1
    o=np.argsort(key,kind='stable'); ks=key[o]; u=np.unique(ks[ks>=0]); os.makedirs(out,exist_ok=True); [os.remove(f) for f in glob.glob(out+'/*.bin')]; tot=0
    for k in u:
        ix=o[np.searchsorted(ks,k):np.searchsorted(ks,k,'right')]; x,y=int(k//100000),int(k%100000); cx,cy=OE+(x+.5)*T,ON+(y+.5)*T; tri=[0,1,2,0,2,3]; v=q[ix][:,tri].reshape(-1,3); e=octe(np.repeat(N[ix],6,0)); R=np.zeros(len(v),VT)
        R['x']=np.clip(np.round((v[:,0]-cx)*32),-32767,32767); R['y']=np.clip(np.round((v[:,1]-cy)*32),-32767,32767); R['z']=np.clip(np.round((v[:,2]+100)*10),0,65535); R['kind']=np.repeat(kind[ix],6); R['seed']=np.repeat(seed[ix],6); R['nx'],R['ny']=e[:,0],e[:,1]; w=np.clip(np.round(uv[ix][:,tri].reshape(-1,2)*16),-32767,32767); R['u'],R['v']=w[:,0],w[:,1]; R['col']=np.repeat(col[ix],6)
        with open(f'{out}/{x}_{y}.bin','wb') as f: f.write(struct.pack('<4sI2d2f',b'BLD1',len(R),cx,cy,float(v[:,2].min()),float(v[:,2].max()))+R.tobytes())
        tot+=len(R)
    print('bridge tiles',len(u),'triangles',tot//3,'MB',tot*24>>20,flush=True)
def cached():
    p=RAW+'/roads.pkl'
    if os.path.exists(p) and not os.environ.get('FRESH'): return pickle.load(open(p,'rb'))
    L=network(); W=World(WORLD); B,of=bridge_lines(L,W); d=[[tuple(getattr(l,s) for s in Link.__slots__) for l in L],B,of]; pickle.dump(d,open(p,'wb')); return d
def load():
    d,B,of=cached(); L=[]
    for t in d:
        l=Link(); [setattr(l,s,v) for s,v in zip(Link.__slots__,t)]; L.append(l)
    return L,B,of
def bridges():
    global RL,RG
    L,B,of=load(); RL=[l for l in L if not l.br and not l.hid]; RG=[shapely.linestrings(l.p[:,:2]) for l in RL]
    _,_,g,f=pyogrio.raw.read(TLM,layer='tlm_oev_eisenbahn',columns=['objektart'],where="kunstbaute='Keine'")
    for q in shapely.force_2d(shapely.from_wkb(g)): l=Link(); l.cls=7; RL.append(l); RG.append(q)
    road=shapely.STRtree(RG); M=Mesh(); t0=time.time()
    for j,b in enumerate(B):
        if b['ok']: build(b,j,M,road)
    print('built',round(time.time()-t0),'s',flush=True); portals(L,M,World(WORLD)); print('portals built',round(time.time()-t0),'s',flush=True); write_tiles(M,OUT+'/brg'); q=np.vstack(SEG); q[:,[0,2]]-=OE; q[:,[1,3]]-=ON; q.astype('<f4').tofile(OUT+'/bridges.seg'); print('deck pieces',len(q))   # x0 y0 x1 y1 (m from the south-west corner), half width to keep clear, height above ground: TileStore keeps the trees below
# ---------------------------------------------------------------- traffic
PT=np.dtype([('x','<i4'),('y','<i4'),('z','<f4'),('t','<f4'),('d','u1'),('fl','u1'),('hd','<i2')])          # cm from the south-west corner of the world; height (nan: on the terrain); travel time from the start of the route [s]; density 0..255; 1 hidden (tunnel); heading [pi/32767]
CT=np.dtype([('first','<u4'),('n','<u4'),('h','<f4'),('one','u1'),('cls','u1'),('nl','u1'),('pad','u1'),('off','<f4',3),('fac','<f4',3),('t','<f4'),('len','<f4')]); assert CT.itemsize==48 and PT.itemsize==20
#        speed m/s, headway of the places s, lane offsets to the right, time factors of the lanes
CLS={0:(33.,2.6,(1.85,-1.85),(1.36,1.)),1:(25.5,3.6,(1.9,),(1.,)),2:(22.2,4.6,(2.3,),(1.,)),3:(22.2,6.,(1.8,),(1.,)),4:(20.,8.,(1.45,),(1.,)),5:(17.,5.,(0.,),(1.,))}
def houses():
    p=RAW+'/house_grid.npz'
    if os.path.exists(p): d=np.load(p); return d['a'],d['b']
    A=np.zeros((8500,7200),np.float32)
    for f,l in [(TLM,'tlm_bauten_gebaeude_footprint')]+[(f,'bld') for f in sorted(glob.glob(VEC+'/bld2_*.gpkg'))]:
        _,_,g,_=pyogrio.raw.read(f,layer=l,columns=[]); b=shapely.bounds(shapely.from_wkb(g)); i=((b[:,0]+b[:,2])/2-2449000)//50; j=((b[:,1]+b[:,3])/2-980000)//50; m=(i>=0)&(j>=0)&(i<A.shape[0])&(j<A.shape[1]); np.add.at(A,(i[m].astype(int),j[m].astype(int)),1); print(os.path.basename(f),len(g),flush=True)
    import cv2; a=cv2.blur(A,(5,5))*25; q=cv2.resize(A,(A.shape[1]//10,A.shape[0]//10),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(q,(0,0),7); np.savez(p,a=a,b=b); return a,b
def chains(L,use):
    """joins links end to end: at every node the two ends that continue each other best"""
    node=collections.defaultdict(list)
    for i in use:
        l=L[i]; p=l.p
        for e in(0,1):
            q=p[-e]; r=p[1] if e==0 else p[-2]; k=0
            v=r[:2]-q[:2]; n=np.hypot(*v)
            if n<3 and len(p)>2: v=(p[2] if e==0 else p[-3])[:2]-q[:2]; n=np.hypot(*v)
            node[(round(q[0],1),round(q[1],1),0 if not l.ch else round(q[2]))].append((i,e,v/max(n,1e-6)))
    nxt={}
    for N in node.values():
        if len(N)<2: continue
        C=[]
        for a in range(len(N)):
            for b in range(a+1,len(N)):
                i,e,v=N[a]; j,f,w=N[b]; x,y=L[i],L[j]; c=-float(v@w)
                if i==j or c<.55 or (x.one==0)!=(y.one==0) or (x.one==1 and y.one==1 and e==f): continue
                C.append((1-c+.25*abs(x.cls-y.cls)+(.3 if (x.cls==5)!=(y.cls==5) else 0),a,b))
        u=set()
        for c,a,b in sorted(C):
            if a in u or b in u: continue
            u|={a,b}; nxt[N[a][:2]]=N[b][:2]; nxt[N[b][:2]]=N[a][:2]
    seen=set(); O=[]
    def walk(i,e):                                                 # enters link i at end e
        r=[]
        while i not in seen:
            seen.add(i); r.append((i,e)); k=nxt.get((i,1-e))
            if k is None: break
            i,e=k
        return r
    for i in use:
        for e in(0,1):
            if i not in seen and (i,e) not in nxt: O.append(walk(i,e))
    for i in use:
        if i not in seen: O.append(walk(i,0))
    return O
_W=None
def ground(a):
    global _W
    if _W is None: _W=World(WORLD)
    return _W.z(*a)
def traffic():
    L,B,of=load(); A5,P5=houses(); bz={}
    _,_,g,f=pyogrio.raw.read(TLM,layer='tlm_areale_verkehrsareal',columns=['objektart']); AP=[q for q,o in zip(shapely.force_2d(shapely.from_wkb(g)),f[0]) if str(o).startswith(('Flughafen','Flugplatz','Flugfeld'))]; ap=shapely.STRtree(AP); print('airport areas',len(AP))
    use=[i for i,l in enumerate(L) if l.d>0 and l.cls<=5]; mid=shapely.points([L[i].p[len(L[i].p)//2,:2] for i in use]); bad=set(np.unique(ap.query(mid,predicate='intersects')[0]).tolist()); use=[i for n,i in enumerate(use) if n not in bad or L[i].cls==0]
    for i in use:                                                  # heights of the bridge decks; everything else follows the terrain
        l=L[i]; b=B[of[i]] if i in of else None; l.p=l.p.copy()
        if b is not None and b['ok'] and l.br:
            if not l.ch: q=shapely.linestrings(b['p'][:,:2]); s=shapely.line_locate_point(q,shapely.points(l.p[:,:2])); l.p[:,2]=np.interp(s,b['s'],b['p'][:,2])
            l.p[:,2]+=.10
        else: l.br=False
    C=chains(L,use); print('routes',len(C),flush=True); cp=[];ch=[];motor=[]
    for c in C:
        P=[];F=[];D=[]
        for i,e in c:
            l=L[i]; p=densify(l.p if l.ch or l.br else np.column_stack([l.p[:,:2],np.zeros(len(l.p))]),12.); p=p[::-1] if e else p; k=1 if P else 0
            z=p[k:,2] if l.br else np.full(len(p)-k,np.nan); P.append(np.column_stack([p[k:,:2],z,p[k:,2] if l.ch else np.full(len(p)-k,np.nan)])); F.append(np.full(len(p)-k,1 if l.hid else 0,np.uint8)); D.append(np.full(len(p)-k,l.d))
        P=np.vstack(P);
        if len(P)<3: continue
        s=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]); cls=min(collections.Counter(L[i].cls for i,_ in c).items(),key=lambda a:(-a[1],a[0]))[0]; one=L[c[0][0]].one
        if s[-1]<(400 if cls in(3,4) else 150): continue
        ch.append([P,np.concatenate(F),np.concatenate(D),s,cls,one,c])
    # driving direction of the separated carriageways: right-hand traffic, the other carriageway is on the left
    M=[(k,c) for k,c in enumerate(ch) if c[5]==2 and c[4]!=5]; pts=[];own=[];tg=[]
    for k,c in M: t=tang(c[0]); pts.append(c[0][:,:2]); own.append(np.full(len(t),k)); tg.append(t)
    from scipy.spatial import cKDTree; pts,own,tg=np.vstack(pts),np.concatenate(own),np.vstack(tg); kd=cKDTree(pts); vote={}
    for R in(38,130):                                              # carriageways of tunnels lie further apart
        for k,c in M:
            if vote.get(k): continue
            t=tang(c[0]); v=0
            for i in range(0,len(t),max(1,len(t)//60)):
                q=[j for j in kd.query_ball_point(c[0][i,:2],R) if own[j]!=k and abs(tg[j]@t[i])>.94]
                if not q: continue
                d=pts[q]-c[0][i,:2]; lat=t[i,0]*d[:,1]-t[i,1]*d[:,0]; j=np.argmin(np.abs(lat)+1000*(np.abs(lat)<5))
                if abs(lat[j])>5: v+=np.sign(lat[j])
            vote[k]=v
    for _ in range(4):                                             # still open: continue the neighbour at either end
        for k,c in M:
            if vote[k]: continue
            t=tang(c[0]); v=0
            for i in(0,-1):
                for j in kd.query_ball_point(c[0][i,:2],16):
                    if own[j]!=k and vote[own[j]] and abs(tg[j]@t[i])>.9: v+=np.sign(tg[j]@t[i])*np.sign(vote[own[j]])
            vote[k]=v
    rev=[k for k,v in vote.items() if v<0]; und=[k for k,v in vote.items() if v==0]
    def flip(c): c[0]=c[0][::-1].copy(); c[1]=c[1][::-1].copy(); c[2]=c[2][::-1].copy(); c[3]=c[3][-1]-c[3][::-1]
    for k in rev: flip(ch[k])
    print('separated carriageways',len(M),'turned',len(rev),'undecided',len(und),'km',round(sum(ch[k][3][-1] for k in und)/1000))
    # slip roads: an exit begins at the motorway, an entry ends there
    pts=[];tg=[]
    for k,c in M: pts.append(c[0][:,:2]); tg.append(tang(c[0]))
    kd=cKDTree(np.vstack(pts)); tg=np.vstack(tg); drop=set(und)
    for k,c in enumerate(ch):
        if c[4]!=5 or c[5]!=2: continue
        t=tang(c[0]); sc=0
        for e,i in((0,0),(1,-1)):
            d,j=kd.query(c[0][i,:2])
            if d<14: a=float(tg[j]@t[i]); sc+=a if abs(a)>.7 else 0
        r=collections.Counter(L[i].ramp for i,_ in c[6]).most_common(1)[0][0]
        if sc==0:
            d0,d1=kd.query(c[0][0,:2])[0],kd.query(c[0][-1,:2])[0]; sc=(1 if d0<d1 else -1)*(1 if r=='Ausfahrt' else -1)
        if sc<0: flip(c)
    # travel times
    out=[];CH=[];SV=[];n=0; O=np.array([OE,ON])
    for k,c in enumerate(ch):
        if k in drop: continue
        P,F,D,s,cls,one,cc=c; t=tang(P); a=np.unwrap(np.arctan2(t[:,1],t[:,0])); v0,hw,off,fac=CLS[cls]; w=14.; cur=np.abs(np.interp(s+w,s,a)-np.interp(s-w,s,a))/np.maximum(np.minimum(s+w,s[-1])-np.maximum(s-w,0),3.)
        v=np.minimum(v0,np.sqrt(2.3/np.maximum(cur,1e-5))); i=np.clip(((P[:,0]-2449000)//50).astype(int),0,A5.shape[0]-1); j=np.clip(((P[:,1]-980000)//50).astype(int),0,A5.shape[1]-1)
        if cls>0 and cls!=5: v=np.minimum(v,np.where(A5[i,j]>=9,13.5,v0))
        if cls>=1: v[0]=v[-1]=min(8.,v[0],v[-1])
        v=np.maximum(v,4.5); ds=np.diff(s)
        for q in range(len(v)-1): v[q+1]=min(v[q+1],math.sqrt(v[q]**2+2*1.1*ds[q]))
        for q in range(len(v)-2,-1,-1): v[q]=min(v[q],math.sqrt(v[q+1]**2+2*1.1*ds[q]))
        T=np.concatenate([[0],np.cumsum(2*ds/(v[1:]+v[:-1]))]); pop=np.clip(P5[np.clip(i//10,0,P5.shape[0]-1),np.clip(j//10,0,P5.shape[1]-1)]/2.2,0,1)**.6
        d=D*(np.clip(.34+.75*pop,0,1) if cls in(0,1,5) else np.clip(.16+.95*pop,0,1))*(.6 if cls==5 else 1)
        r=np.zeros(len(P),PT); xy=np.round((P[:,:2]-O)*100); r['x'],r['y']=xy[:,0],xy[:,1]; r['z']=P[:,2]; r['t']=T; r['d']=np.clip(d*255,1,255); r['fl']=F; r['hd']=np.round(np.arctan2(t[:,1],t[:,0])/math.pi*32767);
        q=np.zeros((),CT); q['first']=n; q['n']=len(P); q['h']=hw; q['one']=one!=0; q['cls']=cls; nl=len(off)
        if cls==0:
            m=collections.Counter(L[i].lanes for i,_ in cc).most_common(1)[0][0]
            if m>=3: off,fac=(3.6,0.,-3.6),(1.36,1.12,1.)
            elif m==1: off,fac=(0.,),(1.1,)
            nl=len(off)
        elif one: off=(0.,)
        q['nl']=nl; q['off'][:nl]=off; q['fac'][:nl]=fac; q['t']=T[-1]; q['len']=s[-1]; CH.append(q); out.append(r); SV.append(P[:,3]); n+=len(P)
    R=np.concatenate(out); m=np.where(np.isnan(R['z']))[0]; E=R['x'][m]/100+OE; N=R['y'][m]/100+ON; T=tsize(5); o=np.argsort(((E-OE)//T).astype(np.int64)*100000+((N-ON)//T).astype(np.int64),kind='stable'); m,E,N=m[o],E[o],N[o]
    from concurrent.futures import ProcessPoolExecutor; c=np.linspace(0,len(m),max(2,len(m)//20000)).astype(int); t0=time.time()
    with ProcessPoolExecutor(int(os.environ.get('NP','6'))) as ex: z=np.concatenate(list(ex.map(ground,[(E[a:b],N[a:b]) for a,b in zip(c[:-1],c[1:])],chunksize=2)))
    print('heights',len(z),'missing',int(np.isnan(z).sum()),round(time.time()-t0),'s',flush=True); sv=np.concatenate(SV)[m]; k=np.abs(z-sv)>1.; print('surveyed height kept',int(k.sum())); z[k]=sv[k]   # terrain across the road (underpass, tunnel mouth) or a hole below it: the road stays where the survey has it
    R['z'][m]=z; R['fl'][m[np.isnan(z)]]|=1; R['z'][m[np.isnan(z)]]=0
    from scipy.spatial import cKDTree; Q=[]                          # never on or beside taxiways, stands and runways
    def walk(o):
        if isinstance(o,list) and len(o)>=2 and all(isinstance(v,(int,float)) for v in o[:2]) and 2.4e6<o[0]<2.9e6 and 1e6<o[1]<1.4e6: Q.append(o[:2])
        elif isinstance(o,(list,dict)): [walk(v) for v in (o.values() if isinstance(o,dict) else o)]
    walk(json.load(open(WORLD+'/taxi.json'))); X=[]
    for ap_ in json.load(open(WORLD+'/nav.json'))['airports']:
        for r_ in ap_['runways']:
            a_,b_=[np.array([e_['e'],e_['n']]) for e_ in r_['ends'][:2]]; k=int(np.hypot(*(b_-a_))//20)+2; X+=[a_+(b_-a_)*t for t in np.linspace(0,1,k)]
    xy=np.column_stack([R['x']/100+OE,R['y']/100+ON]); near=(cKDTree(np.array(Q)).query(xy,distance_upper_bound=45)[0]<45)|(cKDTree(np.array(X)).query(xy,distance_upper_bound=75)[0]<75); print('hidden near taxiways and runways',int((near&(R['fl']==0)).sum())); R['fl'][near]|=1
    H=np.array(CH,CT); km=collections.Counter()
    for q in H: km[int(q['cls'])]+=float(q['len'])/1000
    print('routes',len(H),'points',len(R),'km by class',{k:round(v) for k,v in sorted(km.items())})
    # vehicles of the aerial photo that stand on these roads give way to the moving ones
    b=open(WORLD+'/props.bin','rb').read(); _,nc,ni,_=struct.unpack('<4s3I',b[:16]); ce=np.frombuffer(b,np.dtype([('e','<f8'),('n','<f8'),('first','<u4'),('count','<u4')]),nc,16); it=np.frombuffer(b,np.dtype([('x','<f4'),('y','<f4'),('hd','<f4'),('sc','<f4'),('col','<u4'),('kind','<u2'),('fl','<u2')]),ni,16+24*nc)
    E=np.repeat(ce['e'],ce['count'])+it['x']; N=np.repeat(ce['n'],ce['count'])+it['y']; X=R['x']/100+OE; Y=R['y']/100+ON; c2=np.repeat(H['cls'],H['n']); d,j=cKDTree(np.column_stack([X,Y])).query(np.column_stack([E,N]),distance_upper_bound=14); ok=np.isfinite(d); j[~ok]=0; hd=R['hd'][j]/32767*math.pi; lat=np.abs(-np.sin(hd)*(E-X[j])+np.cos(hd)*(N-Y[j])); da=np.abs((it['hd']-hd+math.pi/2)%math.pi-math.pi/2); half=np.array([5.6,4.6,4.8,3.9,3.0,3.4])[c2[j]]
    hide=np.where(ok&(it['kind']<14)&(lat<half)&(da<.4)&(R['fl'][j]==0))[0].astype(np.uint32); print('photographed vehicles replaced',len(hide),'of',ni)
    with open(OUT+'/traffic.bin.t','wb') as f: f.write(struct.pack('<4s4I',b'TRF1',len(H),len(R),len(hide),ni)+H.tobytes()+R.tobytes()+hide.tobytes())
    os.replace(OUT+'/traffic.bin.t',OUT+'/traffic.bin'); print('traffic.bin',os.path.getsize(OUT+'/traffic.bin')>>20,'MB')
if __name__=='__main__':
    for a in sys.argv[1:]: globals()[a]()
