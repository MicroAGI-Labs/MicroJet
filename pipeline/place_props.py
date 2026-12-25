"""Puts 3D vehicles and parked aircraft where the aerial photos show real ones:  place_props.py [output] -> data/world/props.bin
Input: data/raw/vehicles/*.json (find_vehicles.py), data/raw/aprons (clean_aprons.py), kinds and sizes from aircraft/common/ground/props/props.json.
Aircraft: the detector gives place and size; type and heading come from matching the outline of every fitting model with the photo. Taxi routes, runways and the stands offered to the player stay free."""
import sys,os,json,glob,math,struct,zlib,heapq,collections; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'../aircraft/common/ground')]
from common import *; import numpy as np,cv2,shapely,shapely.ops,bake,clean_aprons as CA
OUT=sys.argv[1] if len(sys.argv)>1 else ROOT+'/data/world/props.bin'; J=json.load(open(ROOT+'/aircraft/common/ground/props/props.json')); K={k['name']:(i,k) for i,k in enumerate(J['kinds'])}
rnd=lambda *a:(zlib.crc32(repr([round(float(x),1) if not isinstance(x,str) else x for x in a]).encode())%100003)/100003
def pick(u,*w):
    t=u*sum(w[1::2])
    for n,q in zip(w[::2],w[1::2]):
        t-=q
        if t<0: return n
    return w[-2]
def outlines():
    """silhouettes from above of all aircraft kinds at 2 px per metre, nose to the right"""
    from models import Src; from shell import depth
    b=open(ROOT+'/aircraft/common/ground/props/props.glb','rb').read(); n,=struct.unpack('<I',b[12:16]); j=json.loads(b[20:20+n]); N={x['name']:i for i,x in enumerate(j['nodes'])}; Z=Src.__new__(Src); Z.j=j; Z.B=b[28+n:]; O={}
    for k,(i,q) in K.items():
        if q['cls']!='plane': continue
        Z.G=[]; Z.rec(N[q['lod'][0]],np.eye(4),''); T=np.concatenate([g[2][g[5]] for g in Z.G]); s=2*int(max(q['len'],np.abs(T[...,1]).max()*2)/2+3)*2; d,_,_=depth(T,np.eye(3),2,(-s/4,-s/4),(s,s)); O[k]=((d>-1e8).astype(np.float32)[::-1],q['len'],float(np.abs(T[...,1]).max()*2))
    return O
def outlines_out(SH):
    """outlines of all recognised aircraft for clean_aprons.py"""
    O=[]
    for sh,(o,kl,ks),h,e,n,sc in SH:
        c=max(cv2.findContours((o>0).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0],key=len)[:,0].astype(float); q=o.shape[0]; x=(c[:,0]+.5-q/2)/2*sc; y=(q/2-c[:,1]-.5)/2*sc; a,b=math.cos(math.radians(h)),math.sin(math.radians(h)); p=shapely.make_valid(shapely.Polygon(np.stack([e+a*x-b*y,n+b*x+a*y],1)).simplify(.25)); p=max(shapely.get_parts(p),key=lambda g:g.area)
        if p.geom_type=='Polygon': O.append([[round(u,2),round(v,2)] for u,v in p.exterior.coords])
    json.dump(O,open(CA.D+'/planes.json','w')); print(len(O),'aircraft outlines',flush=True)
def match(e,n,L,W,OL):
    """best (score, kind, heading, e, n, length factor) for an aircraft on the photo"""
    p=.955 if L>50 else .985 if L>30 else 1; L,W=L*p,W*p                                             # boxes of large aircraft are drawn a little too large
    S=int(max(L,W)*1.25+10)*2; e0,n0=e-S/4,n-S/4; im,ok=CA.photo(e0,n0,S,S,.5)
    if ok.min()==0: return None
    g=None
    for a,b in CA.boxes().items():
        if b[0]<e<b[2] and b[1]<n<b[3]: o,P,C,(H,Wd)=CA.data(a); T=o[1]+H*CA.R; g=cv2.warpAffine(C.astype(np.float32),np.float64([[.5/1.6,0,(e0+.25-o[0])/1.6-.5],[0,.5/1.6,(T-(n0+S*.5-.25))/1.6-.5]]),(S,S),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    f=im.astype(np.float32); 
    if g is None: g=np.zeros_like(f)+np.median(f.reshape(-1,3),0)
    d=f-g; l=d.mean(2); c=np.abs(d-l[...,None]).max(2); m=np.clip((l-6)/22,0,1)+np.clip((c-14)/20,0,1)*(l>-45)-np.clip((-l-14)/30,0,1)*.45; m=cv2.GaussianBlur(m.clip(-.5,1),(0,0),1.0); best=None; D=[]
    for k,(o,kl,ks) in OL.items():
        big=max(kl,ks); q=abs(math.log(math.hypot(kl,ks)/math.hypot(L,W))); D.append((q,k))
    D=sorted(D); D=[x for x in D if x[0]<.22][:6] or D[:2]
    def score(k,h,sc):
        o,kl,ks=OL[k]; s=o.shape[0]; A=cv2.getRotationMatrix2D((s/2-.5,s/2-.5),h,sc); r=int(s*max(1,sc)+2)//2*2; A[:,2]+=(r-s)/2; t=cv2.GaussianBlur(cv2.warpAffine(o,A,(r,r)),(0,0),.8); a=S//2; u=min(r,S-8); v=(r-u)//2; t=t[v:v+u,v:v+u]; q=cv2.matchTemplate(m,t,cv2.TM_CCOEFF_NORMED); y0=(q.shape[0]-1)/2; w=int(min(y0,8)); y1=int(y0)-w; z=q[y1:y1+2*w+1,y1:y1+2*w+1]; i=np.unravel_index(z.argmax(),z.shape); return float(z.max()),(i[1]+y1-y0)/2,-(i[0]+y1-y0)/2
    for q,k in D:
        m_=.06 if OL[k][1]>30.5 else .12; sc=min(1+m_,max(1-m_,math.hypot(L,W)/math.hypot(OL[k][1],OL[k][2]))) if q<.22 else 1
        for h in range(0,360,12):
            z=score(k,h,sc)
            if best is None or z[0]-q*.8-(.05 if k=='a343' else 0)>best[0]: best=(z[0]-q*.8-(.05 if k=='a343' else 0),k,h,z[1],z[2],sc)
    b=best
    for st in(4,1.5):
        c=b[2]
        for h in(c-2*st,c-st,c+st,c+2*st):
            for sc in(b[5],) if st>2 else(b[5]*.98,b[5],b[5]*1.02):
                z=score(b[1],h,sc)
                if z[0]>b[0]+.0005: b=(z[0],b[1],h,z[1],z[2],sc)
    return b[0],b[1],b[2]%360,e+b[3],n+b[4],b[5]
DOOR={'a321':(5.0,20.4,1.98),'a320':(5.0,0,1.98),'a220':(4.7,0,1.75),'e190':(4.6,0,1.55),'b738':(4.6,0,1.88),'a333':(6.4,18.9,2.82),'a343':(6.4,18.9,2.82),'b789':(6.6,18.2,2.88),'b77w':(7.6,18.6,3.3)}   # left doors behind the nose, half width of the fuselage
WIDE=('a333','a343','b789','b77w')
def arms(X):
    """ends of the fixed parts of boarding bridges: (rotunda, outward direction, mapped cab hinge or None, its direction)"""
    A=[]
    for a in X:                                                                                       # Swiss survey: short raised links 5 x 11 m
        if not X[a]['term'] or a not in('LSZH','LSGG'): continue
        T=shapely.union_all([shapely.make_valid(shapely.Polygon(p)) for p in X[a]['term'] if len(p)>2]); import pyogrio; b=T.buffer(60).bounds; _,_,g,f=pyogrio.raw.read(glob.glob(RAW+'/vec/bld/*.gdb')[0],layer='sB20',bbox=b,columns=['OBJEKTART'])
        for q,t in zip(g,f[0]):
            if q is None or not str(t).startswith('Offenes'): continue
            c=shapely.get_coordinates(shapely.from_wkb(q),include_z=True); R=shapely.MultiPoint(c[:,:2]).minimum_rotated_rectangle
            if R.geom_type!='Polygon' or np.ptp(c[:,2])<1.2: continue
            C=np.asarray(R.exterior.coords)[:4]; u,v=C[1]-C[0],C[2]-C[1]
            if np.hypot(*u)<np.hypot(*v): C=np.roll(C,-1,0); u,v=v,u
            l,w=np.hypot(*u),np.hypot(*v)
            if not(3.5<w<6.6 and 9<l<18): continue
            m=C.mean(0); u=u/l; p,q_=m+u*l/2,m-u*l/2
            if T.distance(shapely.Point(p))<T.distance(shapely.Point(q_)): u=-u; p=q_
            A.append((p-u*2.0,u,None,None))
    f=CA.D+'/bridges.json'
    for w in sum(json.load(open(f)).values(),[]) if os.path.exists(f) else []:                         # mapped in OpenStreetMap: wall, rotunda, ..., cab hinge, door
        w=[np.array(p) for p in w]
        if len(w)<3: continue
        u=w[1]-w[0]; l=np.hypot(*u); d=w[-1]-w[-2]; k=-2
        if np.hypot(*d)<1.2: continue
        while len(w)+k>1 and np.hypot(*(w[k]-w[k-1]))<1: k-=1
        A.append((w[1],u/l,w[k],d/np.hypot(*d)))
    return A
def bridges(AC,Pl,St,X):
    """boarding bridges for the placed airliners (AC: kind, e, n, heading, length factor, outline) and folded ones at free gates"""
    A=[a for a in arms(X) if not any(q.contains(shapely.Point(a[0])) for q in St)]; O=[]; B=[]; cnt=collections.Counter(); wall=[shapely.make_valid(shapely.Polygon(p)) for a in X if a in('LSZH','LSGG') for p in X[a]['term'] if len(p)>2]; W=shapely.union_all(wall); WT=shapely.boundary(W); tp=shapely.STRtree(Pl); hd=lambda v:math.atan2(v[1],v[0])
    def put(R,out,C,cab,t):
        L=float(np.hypot(*(C-R))); i=min(range(5),key=lambda i:abs(L/JET[i]-1)); sc=L/JET[i]; d=(C-R)/L; w=(235,236,236); O.append((R[0],R[1],hd(out),1,w,K['jetfix'][0])); O.append((R[0],R[1],hd(d),sc,w,K[f'jet{i}{t}'][0])); O.append((C[0],C[1],hd(cab),1,w,K['jetcab_'+t][0])); B.append(shapely.LineString([R-out*3,R,C,C+cab*2.9]).buffer(2.1))
    free=lambda g,own=None,m=0.:not any(Pl[j] is not own and Pl[j].distance(g)<m for j in tp.query(g.buffer(m+.1))) and not any(b.distance(g)<.8 for b in B) and not any(q.intersects(g) for q in St)
    J=[]
    for k,e,n,h,sc,sh in AC:
        if k not in DOOR: continue
        L=K[k][1]['len']*sc; f=np.array([math.cos(h),math.sin(h)]); r=np.array([f[1],-f[0]]); p0=np.array([e,n])
        for x in DOOR[k][:2]:
            if x: C=p0+f*(L/2-x*sc)-r*(DOOR[k][2]*sc+2.95); J.append((k,p0,f,r,C,sh,x>9))
    used=set(); cand=[]
    def ok(R,C,f,r,sh,p0):
        d=C-R; L=np.hypot(*d)
        if not 14.6<L<37.5 or np.dot(d/L,r)<.05 or np.dot(d/L,f)>.55: return None
        g=shapely.LineString([R,C-d/L*1.0]).buffer(1.6); return L if g.distance(sh)>.4 else None
    for i,a in enumerate(A):
        for q,(k,p0,f,r,C,sh,b) in enumerate(J):
            if np.hypot(*(a[0]-C))<40:
                L=ok(a[0],C,f,r,sh,p0)
                if L and np.dot((C-a[0])/L,a[1])>-.35: cand.append((L+(6 if b else 0),i,q))
    dn=set()
    for c,i,q in sorted(cand):
        if i in used or q in dn: continue
        k,p0,f,r,C,sh,b=J[q]; R=A[i][0]; g=shapely.LineString([R,C]).buffer(1.8)
        if b and any(J[z][1] is p0 and z not in dn and any(cc[2]==z and cc[1]==i for cc in cand) for z in range(len(J)) if z!=q): pass
        if not free(g,sh,1.0): continue
        put(R,A[i][1],C,r,'h' if k in WIDE else 'l'); used.add(i); dn.add(q); cnt['docked']+=1
    for q,(k,p0,f,r,C,sh,b) in enumerate(J):                                                          # no surveyed arm: from the terminal wall ahead, as at the player's stands
        if b or q in dn or any(J[z][1] is p0 for z in dn): continue
        best=None
        for a in range(6,82,3):
            u=f*math.cos(math.radians(a))-r*math.sin(math.radians(a)); x=shapely.LineString([C,C+u*50]).intersection(WT)
            if x.is_empty: continue
            t=x.distance(shapely.Point(C))
            if t<18.6: continue
            L=min(36.5,max(14.8,t-4)); R=C+u*L; g=shapely.LineString([R,C]).buffer(1.8); c=L+abs(a-28)*.35
            if ok(R,C,f,r,sh,p0) and (best is None or c<best[0]) and free(g,sh,1.0) and not W.intersects(g):
                wp=np.array(shapely.get_coordinates(shapely.ops.nearest_points(shapely.Point(R),WT)[1])[0]) if hasattr(shapely,'ops') else R+u*(t-L); o=R-wp; o=o/max(np.hypot(*o),1e-6); best=(c,R,-u if np.dot(o,-u)<.2 else o,t)
        if best and best[3]-np.hypot(*(best[1]-C))<14: put(best[1],best[2],C,r,'h' if k in WIDE else 'l'); dn.add(q); cnt['docked from the wall']+=1
    for i,(R,u,C,d) in enumerate(A):                                                                  # free gates
        if i in used: continue
        if C is not None and 14.6<np.hypot(*(C-R))<37.5 and free(shapely.LineString([R,C]).buffer(1.8),None,1.5): put(R,u,C,d,'l'); cnt['as mapped']+=1; continue
        for a in (35,-35,20,-20,50,-50,65,-65,0,80,-80):
            t=math.radians(a); v=np.array([u[0]*math.cos(t)-u[1]*math.sin(t),u[0]*math.sin(t)+u[1]*math.cos(t)]); C=R+v*15.4
            if free(shapely.LineString([R,C+v*3]).buffer(2.2),None,3.0) and not W.intersects(shapely.LineString([R+v*3,C+v*3]).buffer(1.5)): put(R,u,C,v,'l'); cnt['folded']+=1; break
        else: cnt['no room']+=1
    print(len(A),'arms; bridges',dict(cnt),flush=True); return O,B
JET=(17.0,20.0,23.6,27.8,32.6)
def main():
    OL=outlines(); V=[]; P=[]
    for f in sorted(glob.glob(RAW+'/vehicles/*.json')): V+=[r for r in json.load(open(f))]
    V.sort(key=lambda r:-r[6]); cell=collections.defaultdict(list); keep=[]                             # one box per vehicle (tiles overlap)
    for r in V:
        q=(int(r[0]//8),int(r[1]//8)); lim=1.4 if r[5] else max(4,.35*min(r[3],r[4]))
        if any(math.hypot(r[0]-o[0],r[1]-o[1])<lim and (o[5]==0)==(r[5]==0) for x in range(-1,2) for y in range(-1,2) for o in cell[q[0]+x,q[1]+y]): continue
        cell[q].append(r); keep.append(r)
    print(len(V),'found,',len(keep),'different',flush=True); V=[r for r in keep if r[5]>0 and r[6]>.33]; A=[r for r in keep if r[5]==0 and r[6]>.45 and max(r[3],r[4])>6.5]
    # ---- places that stay free
    nav=json.load(open(ROOT+'/data/world/nav.json')); X=json.load(open(ROOT+'/data/world/taxi.json')); RW=[]; 
    for v in nav['airports']:
        for r in v['runways']: e=r['ends'][0]; RW.append(shapely.LineString([(e['e'],e['n']),(e['end_e'],e['end_n'])]))
    rwy=shapely.STRtree(RW); main_=[]; lane=[]; named=[]; st=[]
    for a,x in X.items():
        N=x['nodes']; G=collections.defaultdict(list)
        for i,(p,q,nm) in enumerate(x['edges']): d=math.dist(N[p],N[q]); G[p].append((q,d,i)); G[q].append((p,d,i)); (named if nm else lane).append(shapely.LineString([N[p],N[q]]))
        R=[r for r in RW if r.distance(shapely.Point(N[0]))<6000]; RU=shapely.union_all(R); goal=[i for i,p in enumerate(N) if i in G and RU.distance(shapely.Point(p))<75]
        for s in x['stands']:
            D={s['join']:0}; pr={}; h=[(0,s['join'])]
            while h:
                d,i=heapq.heappop(h)
                if d>D[i]: continue
                for q,w,k in G[i]:
                    if d+w<D.get(q,1e18): D[q]=d+w; pr[q]=(i,k); heapq.heappush(h,(d+w,q))
            use=set()
            for g in goal:
                while g in pr and pr[g][1] not in use: use.add(pr[g][1]); g=pr[g][0]
            main_+=[shapely.LineString([N[x['edges'][k][0]],N[x['edges'][k][1]]]) for k in use]; h=math.radians(90-s['hdg']); c,q=math.cos(h),math.sin(h); st.append(shapely.Polygon([(s['e']+c*u-q*w,s['n']+q*u+c*w) for u,w in((16,46),(16,-46),(-88,-46),(-88,46))])); main_.append(shapely.LineString(s['line']))
    Tm=shapely.STRtree(main_); Tl=shapely.STRtree(lane); Tn=shapely.STRtree(named); Ts=shapely.STRtree(st); near=lambda T,g,d:len(T.query(g,predicate='dwithin',distance=d))>0
    # ---- aircraft
    pal=[(178,24,28),(178,24,28),(178,24,28),(24,52,120),(20,36,84),(24,52,120),(228,120,20),(240,240,238),(30,110,80),(120,130,140),(245,200,30)]; Pl=[]; SH=[]; AC=[]; O=[]; no=collections.Counter()
    for r in A:
        b=match(r[0],r[1],r[3],r[4],OL)
        if b is None or b[0]<.36: no['outline' if b else 'no photo']+=1; continue
        s,k,h,e,n,sc=b; L,S=OL[k][1]*sc,OL[k][2]*min(sc,1); c,q=math.cos(math.radians(h)),math.sin(math.radians(h)); w=lambda u,v:(e+c*u-q*v,n+q*u+c*v); sh=shapely.union_all([shapely.Polygon([w(L/2,2),w(L/2,-2),w(-L/2,-2),w(-L/2,2)]),shapely.Polygon([w(.12*L,0),w(-.12*L,S/2),w(-.2*L,S/2),w(-.12*L,0),w(-.2*L,-S/2),w(-.12*L,-S/2)])]) if L>9 else shapely.Point(e,n).buffer(L/2)
        SH.append((sh,OL[k],h,e,n,sc))
        why='runway' if near(rwy,sh,95 if L>20 else 60) else 'stand' if near(Ts,sh,2) else 'route' if near(Tm,sh,33.5) else 'taxiway' if near(Tn,sh,17) else 'overlap' if any(p.intersects(sh) for p in Pl) else ''; no[why]+=1
        if why: continue
        AC.append((k,e,n,math.radians(h),sc,sh)); Pl.append(sh); u=rnd(e,n); col=pal[int(u*len(pal))]; O.append((e,n,math.radians(h),sc,col,K[k][0])); P.append((k,round(s,2)))
    print(len(A),'aircraft seen,',len(P),'placed:',dict(collections.Counter(k for k,_ in P)),'left out',dict(no),flush=True); outlines_out(SH); BO,BP=bridges(AC,Pl,st,X); O+=BO; Pl=Pl+BP; Tp=shapely.STRtree(Pl)
    # ---- vehicles
    ap=[]
    for f in sorted(glob.glob(CA.D+'/*.npz')):
        a=os.path.basename(f)[:-4]; U,B=CA.polys(a); U=shapely.union_all(U)
        if U.is_empty: continue
        ap.append(U.buffer(12)); shapely.prepare(ap[-1]); pf=f'{CA.D}/{a}_props.json'; c=collections.defaultdict(list)
        for r in V:
            if ap[-1].bounds[0]<r[0]<ap[-1].bounds[2] and ap[-1].bounds[1]<r[1]<ap[-1].bounds[3]: c[int(r[0]//6),int(r[1]//6)].append(r)
        for e,n,d,l,w,dk in json.load(open(pf)) if os.path.exists(pf) else []:                           # equipment the detector does not know
            if l<14 and w>1.3 and not any(math.hypot(o[0]-e,o[1]-n)<3.4 for x in(-1,0,1) for y in(-1,0,1) for o in c[int(e//6)+x,int(n//6)+y]): V.append([e,n,d,l,w,11,.5,70 if dk else 205,72 if dk else 205,75 if dk else 205])
    if not V: return
    xy=np.array([r[:2] for r in V]); g=collections.defaultdict(list); pts=shapely.points(xy)
    for i,(e,n) in enumerate(xy): g[int(e//2000),int(n//2000)].append(i)
    TL=glob.glob(RAW+'/vec/tlm/**/*.gpkg',recursive=True)[0]; inb=np.zeros(len(V),bool); turn=np.full(len(V),np.nan)
    for (a,b),ix in g.items():
        box=(a*2000-40,b*2000-40,a*2000+2040,b*2000+2040); F=[]
        for p,l in((TL,'tlm_bauten_gebaeude_footprint'),(RAW+'/vec/bld2_fr.gpkg','bld')):
            _,_,q,_=bake.read_layer(p,l,box,[]); F+=[shapely.make_valid(z) for z in shapely.force_2d(shapely.from_wkb(q))]
        ix=np.array(ix)
        if F: t=shapely.STRtree(F); j=t.query(pts[ix],predicate='intersects')[0]; inb[ix[np.unique(j)]]=True
        _,_,q,f=bake.read_layer(TL,'tlm_strassen_strasse',box,['objektart']); Q=[z for z,o in zip(shapely.force_2d(shapely.from_wkb(q)),f[0]) if not str(o).startswith(('1m','2m'))]
        if Q:
            t=shapely.STRtree(Q); i,j=t.query_nearest(pts[ix],max_distance=9,all_matches=False)
            for x,y in zip(i,j):                                                                          # on a road: along it, keeping to the right
                r=V[ix[x]]; l=Q[y]; s=l.project(pts[ix[x]]); p,q=l.interpolate(max(0,s-2)),l.interpolate(s+2); d=math.degrees(math.atan2(q.y-p.y,q.x-p.x)); u=(d-r[2]+90)%180-90
                if abs(u)<14: c=l.interpolate(s); left=(q.x-p.x)*(r[1]-c.y)-(q.y-p.y)*(r[0]-c.x); turn[ix[x]]=(d if left<0 else d+180)%360
    n0=len(O); cnt=collections.Counter(); drop=collections.Counter()
    for i,r in enumerate(V):
        e,n,d,L,W,cl,s,cr,cg,cb=r; pt=pts[i]; L-=.12
        if inb[i]: drop['building']+=1; continue
        if near(rwy,pt,85): drop['runway']+=1; continue
        if near(Ts,pt,3): drop['stand']+=1; continue
        if near(Tm,pt,34.5+L/2) or near(Tn,pt,17+L/2) or near(Tl,pt,9+L/2): drop['taxiway']+=1; continue
        if near(Tp,pt,1.5+min(W,3)/2): drop['aircraft']+=1; continue
        ona=any(U.contains(pt) for U in ap); u,v=rnd(e,n),rnd(n,e); h=d+(180 if v<.5 else 0); h=turn[i] if np.isfinite(turn[i]) else h; col=[cr,cg,cb]; sc=None
        if ona:
            if L/max(W,.1)>4.6 and W<2.6 and L>8:                                                        # a baggage train
                h0=math.radians(h); m=int((L-3.2)//3.7); x=L/2-1.6; O.append((e+math.cos(h0)*x,n+math.sin(h0)*x,h0,1,(225,226,224),K['tractor'][0])); cnt['tractor']+=1; x-=3.6
                for _ in range(max(1,m)): O.append((e+math.cos(h0)*x,n+math.sin(h0)*x,h0,1,(225,226,224),K['cart' if u<.6 else 'dolly'][0])); cnt['cart']+=1; x-=3.7
                continue
            k=(None if L<1.9 or W<1.15 else pick(u,'dolly',3,'cart',2,'tractor',1) if L<3.45 else pick(u,'tractor',2,'gpu',3,'smart',1,'dolly',2) if L<4.0 else pick(u,'city',2,'hatch',1,'suv',2,'gpu',1) if L<4.7 else pick(u,'van',3,'suv',2,'lavatory',1) if L<5.5 else
               pick(u,'van2',3,'fuel',2,'lavatory',2,'truck',1) if L<6.6 else pick(u,'belt',4,'truck',3,'fuel',1) if L<8.4 else ('loader' if W>3.2 else pick(u,'catering',3,'stairs',2,'loader',1)) if L<10.6 else 'bus' if W<3.7 and L<15 else None)
            if cl==11 and k in('city','hatch','suv','smart','van','van2','truck','bus') and s<.6 and W<1.4: k='cart'
        else: k='smart' if L<3.0 else pick(u,'small',3,'city',3,'smart',.4) if L<3.8 else pick(u,'hatch',4,'small',2,'city',2,'suv',1) if L<4.2 else pick(u,'hatch',3,'suv',3,'sedan',2,'coupe',1) if L<4.55 else pick(u,'sedan',4,'suv',3,'limo',2,'coupe',1) if L<5.1 else pick(u,'van',5,'van2',2,'limo',1) if L<5.8 else pick(u,'van2',4,'van',2,'truck',1) if L<6.5 else 'truck' if L<7.9 else 'truck9' if L<11.2 else ('bus' if W<2.75 and v<.4 else 'truck9') if L<12.8 else 'semi' if L<19.5 else None
        if k is None: drop['size']+=1; continue
        kl=K[k][1]['len']; sc=min(1.10,max(.88,L/kl)); lo=max(col); col=[min(248,x*1.06) for x in col]; m=sum(col)/3
        if K[k][1]['cls']!='gse' and m>150 and max(col)-min(col)<22: col=[min(240,m*1.05)]*3                  # white and silver cars look a little blue or yellow on photos
        O.append((e,n,math.radians(h),sc,col,K[k][0])); cnt[k]+=1
    print(len(O)-n0,'vehicles',dict(cnt),'left out',dict(drop),flush=True)
    C=collections.defaultdict(list)
    for o in O: C[math.floor(o[0]/200),math.floor(o[1]/200)].append(o)
    H=b''; I=[]
    for (a,b),q in sorted(C.items()):
        H+=struct.pack('<ddII',a*200+100,b*200+100,len(I),len(q))
        for e,n,h,sc,c,k in q: I.append(struct.pack('<ffffIHH',e-a*200-100,n-b*200-100,h,sc,sum(int(max(0,min(255,x)))<<8*j for j,x in enumerate(c)),k,0))
    open(OUT,'wb').write(struct.pack('<4sIII',b'PROP',len(C),len(I),1)+H+b''.join(I)); print(OUT,len(C),'cells',os.path.getsize(OUT)>>10,'KB')
if __name__=='__main__': main()
