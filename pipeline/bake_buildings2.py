"""Extruded buildings for France, Italy and Germany (raw/vec/bld2_*.gpkg) -> added to <world>/bld/<x>_<y>.bin after the Swiss ones (bake_buildings.py).
Repeatable: bld/base.json keeps the number of vertices each tile had before."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from bake import *; import shapely, pyogrio, json, mapbox_earcut as ec
from concurrent.futures import ProcessPoolExecutor
from bake_buildings import DT, octe
from functools import lru_cache
SRC=[('fr','bld2_fr'),('osm','bld2_alsace'),('osm','bld2_franche-comte'),('osm','bld2_rhone-alpes'),('it','bld2_nord-ovest'),('de','bld2_baden-wuerttemberg'),('de','bld2_schwaben'),('osm','bld2_lorraine'),('de','bld2_austria'),('it','bld2_nord-est'),('de','bld2_oberbayern')]
PAL={'it':[(172,112,86),(158,102,80),(150,106,88),(182,126,100),(140,104,88),(128,126,122)],'de':[(122,76,62),(106,70,60),(134,88,70),(84,82,82),(98,94,92),(66,66,68)],'fr':[(140,94,76),(124,84,70),(112,86,74),(134,100,84),(100,98,96)]}
SMALL={'garage','garages','shed','hut','carport','roof','greenhouse','kiosk','service','bunker','container','toilets','allotment_house'}; HALL={'industrial','warehouse','commercial','retail','hangar','supermarket','manufacture','factory','sports_hall','sports_centre','storage_tank','silo'}; TALL={'apartments','hospital','university','public','office','hotel','dormitory','civic','government'}; BARN={'barn','farm_auxiliary','stable','cowshed','sty','farm'}; HIGH={'church','cathedral','basilica','chapel','terminal','stadium','train_station','castle'}
@lru_cache(64)
def mosh(x,y): p=f'{OUT}/mos/{x}_{y}.npz'; return np.load(p)['h'].astype(np.float32) if os.path.exists(p) else None
def zat(E,N):   # height of the finished terrain (25.6 m grid)
    z=np.full(E.shape,np.nan); T=tsize(7); X=((E-OE)//T).astype(int); Y=((N-ON)//T).astype(int)
    for k in set(zip(X.tolist(),Y.tolist())):
        h=mosh(*k)
        if h is None: continue
        m=(X==k[0])&(Y==k[1]); u=(E[m]-OE-k[0]*T)/T*256; v=(1-(N[m]-ON-k[1]*T)/T)*256; i=np.clip(u.astype(int),0,255); j=np.clip(v.astype(int),0,255); a=u-i; b=v-j; z[m]=(h[j,i]*(1-a)+h[j,i+1]*a)*(1-b)+(h[j+1,i]*(1-a)+h[j+1,i+1]*a)*b
    return z
def tri2(rings):
    V=np.vstack(rings); i=ec.triangulate_float64(V-V[0],np.cumsum([len(r) for r in rings]).astype(np.uint32)); return V[i]
def gable(R,ze,l1,l2,hip,out):   # pitched roof on a rectangle, R[0]-R[1] is the long side
    rh=min(l2*.5*.52,4.2); zr=ze+rh; k=.45/l2; o=(R[0]-R[3])*k; ax=(R[1]-R[0])/l1; e=ax*.35; a0,a1,a2,a3=R[0]+o-e,R[1]+o+e,R[2]-o+e,R[3]-o-e; c=min(l2*.5,l1*.42) if hip else -.35; m0=(R[3]+R[0])/2+ax*c; m1=(R[1]+R[2])/2-ax*c; lo=ze-.3
    P=lambda p,z:(p[0],p[1],z); out+=[P(a0,lo),P(a1,lo),P(m1,zr),P(a0,lo),P(m1,zr),P(m0,zr),P(a2,lo),P(a3,lo),P(m0,zr),P(a2,lo),P(m0,zr),P(m1,zr)]
    if hip: out+=[P(a1,lo),P(a2,lo),P(m1,zr),P(a3,lo),P(a0,lo),P(m0,zr)]
    else:
        g0,g1=(R[3]+R[0])/2,(R[1]+R[2])/2; out+=[P(R[1],lo),P(R[2],lo),P(g1,zr-.15),P(R[3],lo),P(R[0],lo),P(g0,zr-.15)]
def rect_of(p):
    r=shapely.minimum_rotated_rectangle(p)
    if r.geom_type!='Polygon': return None
    R=np.asarray(shapely.orient_polygons(r).exterior.coords)[:4,:2]; l1,l2=np.hypot(*(R[1]-R[0])),np.hypot(*(R[2]-R[1]))
    if l1<l2: R=np.roll(R,-1,0); l1,l2=l2,l1
    return R,l1,l2,l1*l2
def split_l(r):   # L shape: cut along the side that ends at the inner corner -> two polygons
    a=np.roll(r,1,0); b=np.roll(r,-1,0); c=(r[:,0]-a[:,0])*(b[:,1]-r[:,1])-(r[:,1]-a[:,1])*(b[:,0]-r[:,0]); q=np.where(c<-.5)[0]
    if len(q)!=1 or len(r)>8: return None
    i=int(q[0]); n=len(r); d=r[i]-a[i]; d=d/max(np.hypot(*d),1e-6); best=None
    for k in range(n):
        j=(i+k)%n; p,s=r[j],r[(j+1)%n]-r[j]
        if j in(i,(i-1)%n): continue
        det=d[0]*s[1]-d[1]*s[0]
        if abs(det)<1e-6: continue
        w=p-r[i]; t=(w[0]*s[1]-w[1]*s[0])/det; u=(w[0]*d[1]-w[1]*d[0])/det
        if t>1 and -1e-6<=u<=1+1e-6 and (best is None or t<best[0]): best=(t,j)
    if best is None: return None
    x=r[i]+d*best[0]; j=best[1]; P1=[r[(i+k)%n] for k in range((j-i)%n+1)]+[x]; P2=[x]+[r[(j+1+k)%n] for k in range((i-j-1)%n+1)]
    out=[]
    for P in(P1,P2):
        P=np.array(P); g=shapely.Polygon(P)
        if not g.is_valid or g.area<8: return None
        out.append(g)
    return out
def tile(a):
    x,y=a; p=f'{OUT}/bld/{x}_{y}.bin'; key=f'{x}_{y}'
    try:
        T=tsize(5); e0,n0=tile_origin(5,x,y); box=(e0,n0,e0+T,n0+T); org=(e0+T/2,n0+T/2); m=600; bb=(e0-m,n0-m,e0+T+m,n0+T+m); G=[];H=[];Lv=[];K=[];S=[]
        for reg,f in SRC:
            q=f'{VEC}/{f}.gpkg'
            if not os.path.exists(q) or not hits(q,bb): continue
            _,_,g,c=pyogrio.raw.read(q,layer='bld',bbox=bb)
            if not len(g): continue
            g=shapely.from_wkb(g); G.append(g); n=len(g); S+=[reg]*n
            if reg=='fr': H.append(c[0].astype(float)); Lv.append(np.full(n,np.nan)); K+=['']*n
            else: H.append(c[0].astype(float)); Lv.append(c[1].astype(float)); K+=[str(k) for k in c[2]]
        if not G: return 0
        G=np.concatenate(G);H=np.concatenate(H);Lv=np.concatenate(Lv);S=np.array(S);K=np.array(K,object); A=shapely.area(G); B=shapely.bounds(G); cx,cy=(B[:,0]+B[:,2])/2,(B[:,1]+B[:,3])/2
        g1=np.zeros((int((T+2*m)/100)+1,)*2,np.float32); np.add.at(g1,(np.clip(((cx-bb[0])/100).astype(int),0,g1.shape[0]-1),np.clip(((cy-bb[1])/100).astype(int),0,g1.shape[1]-1)),np.minimum(A,8000)); near_=cv2.blur(g1,(3,3))/1e4; wide=cv2.blur(g1,(11,11))/1e4
        sel=(cx>=e0)&(cx<e0+T)&(cy>=n0)&(cy<n0+T)&(A>9)&~np.isnan(cx)
        old=[]   # footprints that already have a building
        for src,lay in((TLM[0],'tlm_bauten_gebaeude_footprint'),(VEC+'/fr_bat.gpkg','bld')):
            _,_,g,_c=pyogrio.raw.read(src,layer=lay,columns=[],bbox=box)
            if len(g): old.append(shapely.force_2d(shapely.from_wkb(g)))
        if 'fr' in S and (S=='osm').any(): old.append(G[(S=='fr')])     # surveyed heights win over the map
        if old:
            old=np.concatenate(old); tr=shapely.STRtree(old); I=np.where(sel)[0]; c=shapely.point_on_surface(G[I]); h=tr.query(c,predicate='within'); hit=np.zeros(len(I),bool)
            fr_from=len(old)-(S=='fr').sum() if 'fr' in S and (S=='osm').any() else len(old)
            for i,o in h.T:
                if o<fr_from or S[I[i]]!='fr': hit[i]=True
            sel[I[hit]]=False
        I=np.where(sel)[0]
        if not len(I): return 0
        img=np.zeros((512,512,3),np.uint8); s2=s2_image(e0,n0,512,512,T/512); img=s2[0] if isinstance(s2,tuple) else s2
        fi=np.zeros((2048,2048,3),np.uint8); hasfr=False
        if (S[I]=='fr').any(): fr_image(fi,np.zeros((2048,2048),np.uint8),e0,n0,2048,2048,T/2048,(6400,1600)); hasfr=fi.any()
        VV=[];NN=[];OO=[];off=0
        for i in I:
            rng=((int(cx[i]*7+cy[i]*13))*2654435761)&0xffffffff; r1=(rng&255)/255; r2=(rng>>8&255)/255; r3=(rng>>16&255)/255; ar=A[i]; k=K[i]; reg=S[i]; u=min(g1.shape[0]-1,int((cx[i]-bb[0])/100)),min(g1.shape[1]-1,int((cy[i]-bb[1])/100)); d1,d2=near_[u],wide[u]; h=H[i]
            if not h>0 and Lv[i]>0: h=min(Lv[i],60)*3.1+.8
            if not h>0:
                if k in SMALL or ar<42: h=2.7+.5*r1
                elif k in BARN: h=5.5+2*r1
                elif k in HIGH: h=13+5*r1 if ar>250 else 7
                elif k in HALL or(ar>1400 and d1<.42): h=7.5+4*r1
                else:
                    c=min(1,max(0,(d2-.15)/.17)); c=c*c*(3-2*c); b=min(1,max(0,(d1-.20)/.2)); h=(5.8 if ar<90 else 6.8)+1.4*r1+b*(2.5+c*9.5)*(1 if ar>110 else .45)+(5*c if k in TALL else 0)+(3 if k in TALL else 0)
            h=float(min(max(h,2.4),180)); big=ar>450 or h>14
            for s in shapely.get_parts(G[i]):
                if s.geom_type!='Polygon' or s.is_empty: continue
                s=shapely.orient_polygons(s); r=np.asarray(s.exterior.coords)[:-1,:2]
                if len(r)<3 or s.area<8: continue
                z=zat(r[:,0],r[:,1]) if len(r)<60 else zat(r[::3,0],r[::3,1])
                if np.isnan(z).any(): continue
                lo=z.min(); hi=z.max(); z0=lo-1.6; z1=lo+(hi-lo)*.5+h; w=[]; rf=[]; rings=[r]+[np.asarray(q.coords)[:-1,:2] for q in s.interiors if shapely.Polygon(q).area>20]
                pitched=not big and ar>16 and len(rings)==1; roofs=[]
                if pitched:
                    R=rect_of(s)
                    if R and R[3]*.84<s.area and R[2]>3: roofs=[R]
                    else:
                        q=split_l(r)
                        if q:
                            q=[rect_of(t)+(t.area,) if rect_of(t) else None for t in q]
                            if all(t and t[3]*.84<t[4] and t[2]>2.5 for t in q): roofs=q
                ze=z1-(min(max(t[2] for t in roofs)*.5*.52,4.2)*.45 if roofs else 0)
                for q in rings: a_=q;b_=np.roll(q,-1,0); n=len(q); t=np.empty((n,6,3)); t[:,0,:2]=a_;t[:,1,:2]=b_;t[:,2,:2]=b_;t[:,3,:2]=a_;t[:,4,:2]=b_;t[:,5,:2]=a_; t[:,(0,1,3),2]=z0;t[:,(2,4,5),2]=ze if roofs else z1; w.append(t.reshape(-1,3))
                if roofs:
                    for t in roofs: gable(t[0],ze,t[1],t[2],(r2<.55 and t[1]>t[2]*1.12) if reg=='it' else r2<.12,rf)
                    rf=np.array(rf)
                else: q=tri2(rings); rf=np.column_stack([q,np.full(len(q),z1)])
                v=np.vstack(w+[rf]); t=v.reshape(-1,3,3); n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); l=np.linalg.norm(n,axis=1); ok=l>.02
                if not ok.any(): continue
                nw=sum(len(q) for q in w)//3; up=np.arange(len(t))>=nw; gab=up&(np.abs(n[:,2])<.05*l); up&=~gab; t=t[ok];n=n[ok]/l[ok,None];up=up[ok]; n=np.where(up[:,None]&(n[:,2:3]<0),-n,n); v=t.reshape(-1,3); N=np.repeat(n,3,0); U=np.repeat(up,3); o=np.zeros(len(v),DT)
                o['x']=np.clip(np.round((v[:,0]-org[0])*32),-32767,32767); o['y']=np.clip(np.round((v[:,1]-org[1])*32),-32767,32767); o['z']=np.clip(np.round((v[:,2]+100)*10),0,65535); o['seed']=rng>>24; tx=np.stack([-N[:,1],N[:,0]],1); tx/=np.linalg.norm(tx,axis=1,keepdims=True)+1e-9; q=v[:,:2]-r[0]; dd=N[:,:2]/(np.linalg.norm(N[:,:2],axis=1,keepdims=True)+1e-9)
                ff=U&(np.abs(N[:,2])>.999); tx[ff]=(1,0); dd[ff]=(0,1); o['u']=np.clip((q*tx).sum(1)*16,-32767,32767); o['v']=np.clip(np.where(U,(q*dd).sum(1)/np.maximum(N[:,2],.3),v[:,2]-z0-1.6)*16,-32767,32767)
                cc=None; e_=s.centroid
                if hasfr:
                    px=int((e_.x-e0)/T*2048),int((n0+T-e_.y)/T*2048); g=fi[max(0,px[1]-2):px[1]+3,max(0,px[0]-2):px[0]+3].reshape(-1,3)
                    if len(g) and g.max()>0: cc=np.median(g,0)
                photo=cc is not None
                if cc is None and ar>900:
                    g=img[min(511,max(0,int((n0+T-e_.y)/T*512))),min(511,max(0,int((e_.x-e0)/T*512)))].astype(float); cc=np.clip(g,45,215) if g.max()>0 else None
                    if cc is not None: cc=cc*.7+cc.mean()*.3
                if cc is None: P=PAL['de' if reg=='de' else 'it' if reg=='it' else 'fr']; cc=np.array(P[int(r3*len(P))%len(P)],float)*(.86+.24*r1)
                o['kind']=np.where(U,1,0)|(2 if big else 0)|(0 if photo else 4); cc=np.clip(np.sqrt((np.clip(cc,0,255)/255)**2.2)*255,0,255).astype(np.uint32); o['col']=cc[0]|(cc[1]<<8)|(cc[2]<<16); OO.append((o,N))
        if not OO: return 0
        N=np.vstack([q[1] for q in OO]); O=np.concatenate([q[0] for q in OO]); e=octe(N); O['nx']=e[:,0];O['ny']=e[:,1]; n=0
        if os.path.exists(p):
            with open(p,'rb') as f: h=f.read(32); d=f.read()
            n=struct.unpack('<4sI2d2f',h)[1]; n=BASEN.get(key,n); O=np.concatenate([np.frombuffer(d,DT,n),O])
        z=O['z'].astype(np.float32)/10-100
        with open(p+'.t','wb') as f: f.write(struct.pack('<4sI2d2f',b'BLD1',len(O),org[0],org[1],float(z.min()),float(z.max()))); f.write(O.tobytes())
        os.replace(p+'.t',p); return key,n,len(O)-n,len(I)
    except Exception: import traceback; print(a,traceback.format_exc(),flush=True); return -1
@lru_cache(16)
def binfo(q): return tuple(pyogrio.read_info(q,layer='bld',force_total_bounds=True)['total_bounds'])
def hits(q,b): t=binfo(q); return t[0]<b[2] and t[2]>b[0] and t[1]<b[3] and t[3]>b[1]
TLM=glob.glob(VEC+'/tlm/**/*.gpkg',recursive=True); BJ=OUT+'/bld/base.json'; BASEN=json.load(open(BJ)) if os.path.exists(BJ) else {}
if __name__=='__main__':
    T=tsize(5); lim=[float(v)*1000 for v in sys.argv[1:5]] if len(sys.argv)>4 else [2452000,1000000,2868000,1398000]
    J=[(x,y) for x in range(int((lim[0]-OE)//T),int((lim[2]-OE)//T)+1) for y in range(int((lim[1]-ON)//T),int((lim[3]-ON)//T)+1)]; print(len(J),'tiles',flush=True); n=v=0; t0=time.time(); new=dict(BASEN)
    with ProcessPoolExecutor(int(os.environ.get('NP','9'))) as ex:
        for i,r in enumerate(ex.map(tile,J,chunksize=4)):
            if isinstance(r,tuple): new.setdefault(r[0],r[1]); v+=r[2]; n+=r[3]
            if i%4000==0: print(i,n,v,round(time.time()-t0),flush=True)
    json.dump(new,open(BJ,'w')); print('DONE',n,'buildings',v,'vertices',round(time.time()-t0),flush=True)
