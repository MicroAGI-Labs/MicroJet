"""Draws runways, markings and taxiways into the satellite picture and levels the ground below them, for airports without a free aerial photo."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from common import *; import cv2; from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
@lru_cache(1)
def taxi():
    p=RAW+'/nav/taxi.json'; return json.load(open(p)) if os.path.exists(p) else {}
@lru_cache(1)
def aprons():
    """aprons closed over the taxi lanes between them, plus the ground around the stands: {airport: [rings]}"""
    import shapely; from pyproj import Transformer; T=Transformer.from_crs(4326,2056,always_xy=True); O={}
    for a,L in taxi().items():
        P=[shapely.make_valid(shapely.Polygon(t['p'])) for t in L if t['k']=='apron' and len(t['p'])>3 and t['p'][0]==t['p'][-1]]; f=f'{RAW}/stands/{a}.json'; S=[]
        if os.path.exists(f):
            for w in json.load(open(f))['elements']:
                if w['type']=='way' and w['tags'].get('aeroway')=='parking_position' and len(w['geometry'])>1: S.append(shapely.LineString([T.transform(g['lon'],g['lat']) for g in w['geometry']]).buffer(24))
        if not P: continue
        u=shapely.union_all(P+S).buffer(42).buffer(-42); O[a]=[[list(c) for c in r.coords] for q in shapely.get_parts(u) if q.geom_type=='Polygon' for r in [q.exterior]]
    return O
def network(e0,n0,w,h,res,R,C=None,con=None):
    """taxiways and aprons as a mask (C: yellow lines, con: concrete)"""
    n1=n0+h*res; pts=lambda P:np.round((np.array([[(p[0]-e0)/res,(n1-p[1])/res] for p in P])-.5)*16).astype(np.int32); A=np.zeros((h,w),np.uint8); out=lambda P,m=40:max(p[0] for p in P)+m<e0 or min(p[0] for p in P)-m>e0+w*res or max(p[1] for p in P)+m<n0 or min(p[1] for p in P)-m>n1
    for a in sorted({r['apt'] for r in R}):
        for P in aprons().get(a,[]):
            if out(P): continue
            cv2.fillPoly(A,[pts(P)],255,cv2.LINE_AA,4)
            if con is not None: cv2.fillPoly(con,[pts(P)],255,cv2.LINE_AA,4)
        for t in taxi().get(a,[]):
            P=t['p']
            if t['k']=='apron' or out(P): continue
            W=t['w'] or (23 if t['k']=='taxiway' else 18); W=min(W,45); cv2.polylines(A,[pts(P)],P[0]==P[-1],255,max(1,int(round(W/res))),cv2.LINE_AA,4)
            if con is not None and t['k']=='taxiway': cv2.polylines(con,[pts(P)],P[0]==P[-1],0,max(1,int(round(W/res))),cv2.LINE_AA,4)
            if C is not None and res<=.8: cv2.polylines(C,[pts(P)],P[0]==P[-1],255,max(1,int(round(.2/res))),cv2.LINE_AA,4)
    return A
@lru_cache(32)
def mapped(a):
    f=f'{RAW}/stands/{a}.json'
    if not os.path.exists(f): return []
    from pyproj import Transformer; T=Transformer.from_crs(4326,2056,always_xy=True); return [([T.transform(g['lon'],g['lat']) for g in w['geometry']],{'taxiway':28,'taxilane':28,'parking_position':52}[w['tags']['aeroway']]) for w in json.load(open(f))['elements'] if w['type']=='way' and w['tags'].get('aeroway') in('taxiway','taxilane','parking_position')]
def pavement(e0,n0,w,h,res,kind='paint'):
    """0/255 mask of runways, taxiways and aprons of the airports drawn here"""
    R=hit(e0,n0,w*res,h*res,2500); F=hit(e0,n0,w*res,h*res,2500,'fr') if kind=='all' else []; n1=n0+h*res
    if not R and not F: return np.zeros((h,w),np.uint8)
    A=network(e0,n0,w,h,res,R) if R else np.zeros((h,w),np.uint8)
    for a in sorted({r['apt'] for r in F}):
        for P,W in mapped(a):
            if max(p[0] for p in P)+60>e0 and min(p[0] for p in P)-60<e0+w*res and max(p[1] for p in P)+60>n0 and min(p[1] for p in P)-60<n1: cv2.polylines(A,[np.round((np.array([[(p[0]-e0)/res,(n1-p[1])/res] for p in P])-.5)*16).astype(np.int32)],False,255,max(1,int(round(W/res))),cv2.LINE_8,4)
    R=R+F
    for r in R:
        ax,ay,ux,uy,L,W=geo(r); p=[[(x-e0)/res,(n1-y)/res] for x,y in((ax+uy*W/2,ay-ux*W/2),(ax-uy*W/2,ay+ux*W/2),(ax+ux*L-uy*W/2,ay+uy*L+ux*W/2),(ax+ux*L+uy*W/2,ay+uy*L-ux*W/2))]; cv2.fillPoly(A,[np.round((np.array(p)-.5)*16).astype(np.int32)],255,cv2.LINE_8,4)
    return ((A>127)*255).astype(np.uint8)
def surround(e0,n0,w,h,res,R):
    """colour of the ground beside the pavement without the smear of the 10 m picture, and its weight; computed on a fixed 3.2 m grid so that neighbouring tiles agree"""
    from bake import s2_image; r=3.2; m=90; x0=math.floor(e0/r)-m; y0=math.floor(n0/r)-m; W=int(math.ceil((e0+w*res)/r))+m-x0; H=int(math.ceil((n0+h*res)/r))+m-y0; P=pavement(x0*r,y0*r,W,H,r)
    if not P.any(): return None,None
    im,_=s2_image(x0*r,y0*r,W,H,r); im=im.astype(np.float32); d=cv2.distanceTransform((P==0).astype(np.uint8),cv2.DIST_L2,5)*r; v=(d>24).astype(np.float32); o=np.zeros_like(im); g=np.zeros(d.shape,np.float32)
    for s in(90,28): q=cv2.GaussianBlur(v,(0,0),s/r); c=cv2.GaussianBlur(im*v[...,None],(0,0),s/r)/np.maximum(q,1e-4)[...,None]; k=np.clip(q*(12 if s==28 else 60),0,1); o=o*(1-k[...,None])+c*k[...,None]; g=np.maximum(g,k)
    k=np.clip((30-d)/14,0,1)*g; top=(y0+H)*r; A=np.float64([[res/r,0,(e0+res/2-x0*r)/r-.5],[0,res/r,(top-(n0+h*res-res/2))/r-.5]]); f=lambda z:cv2.warpAffine(z,A,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE); return f(o),f(k)
def geo(r):
    a,b=r['ends']; L=math.hypot(b['e']-a['e'],b['n']-a['n']); return a['e'],a['n'],(b['e']-a['e'])/L,(b['n']-a['n'])/L,L,r['w']
@lru_cache(64)
def glyph(t):
    f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',400,index=1); x0,y0,x1,y1=f.getbbox(t); im=Image.new('L',(x1-x0,y1-y0),0); ImageDraw.Draw(im).text((-x0,-y0),t,font=f,fill=255); return np.asarray(im.resize((60,180),Image.LANCZOS),np.float32)/255
def noise(e0,n1,w,h,res,cell,seed):
    """value noise fixed to world coordinates"""
    x0=math.floor(e0/cell)-1; y0=math.floor((n1-h*res)/cell)-1; nx=int(w*res/cell)+5; ny=int(h*res/cell)+5; X,Y=np.meshgrid(np.arange(nx)+x0,np.arange(ny)+y0); v=np.sin(X*127.1+Y*311.7+seed*74.7)*43758.5453; v=(v-np.floor(v)).astype(np.float32)[::-1].copy()
    top=(y0+ny-1+.5)*cell; A=np.float64([[res/cell,0,(e0+res/2)/cell-x0-.5],[0,res/cell,(top-(n1-res/2))/cell]]); return cv2.warpAffine(v,A,(w,h),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)-.5
def hit(e0,n0,w,h,m,kind='paint'):
    out=[]
    for r in APT.get(kind,()):
        x=[p['e'] for p in r['ends']]; y=[p['n'] for p in r['ends']]
        if max(x)+m<e0 or min(x)-m>e0+w or max(y)+m<n0 or min(y)-m>n0+h: continue
        out.append(r)
    return out
def paint(img,e0,n0,w,h,res):
    """img: RGB uint8, row 0 = north. Returns the picture with the airport drawn on it."""
    R=hit(e0,n0,w*res,h*res,2500); 
    if not R: return img
    n1=n0+h*res; X,Y=np.meshgrid(np.float32(np.arange(w)+.5)*res,np.float32(np.arange(h)+.5)*res); o=img.astype(np.float32); aa=lambda d:np.clip(d/res+.5,0,1)          # d = distance inside the edge, m
    nz=noise(e0,n1,w,h,res,23,1)*7+noise(e0,n1,w,h,res,5,2)*6+(noise(e0,n1,w,h,res,.9,3)*9 if res<.7 else 0)
    # ---- taxiways and aprons first, runways above them
    C=np.zeros((h,w),np.uint8); con=np.zeros((h,w),np.uint8); A=network(e0,n0,w,h,res,R,C,con)
    sc,sk=surround(e0,n0,w,h,res,R)
    if sc is not None: sk=sk[...,None]; o=o*(1-sk)+(sc+nz[...,None]*1.2)*sk
    near=np.full((h,w),1e6,np.float32); S=[]
    for r in R:
        ax,ay,ux,uy,L,W=geo(r); dx=X+np.float32(e0-ax); dy=np.float32(n1-ay)-Y; s=dx*np.float32(ux)+dy*np.float32(uy); t=dx*np.float32(uy)-dy*np.float32(ux); S.append((r,L,W,s,t))
        d=np.maximum(np.abs(t)-W/2,np.maximum(-s,s-L)); near=np.minimum(near,d)
    # the 10 m picture smears the bright runway over its surroundings: fill the strip with the grass colour found beside it
    m=(near>55)&(near<110)&(cv2.dilate(A,np.ones((3,3),np.uint8))==0)
    big=cv2.GaussianBlur(o,(0,0),max(1,25/res)) if res>2 else None
    if m.sum()>50:
        k=o[m]; g=np.median(k[(k[:,1]>=k[:,2])] if (k[:,1]>=k[:,2]).sum()>50 else k,axis=0)
        f=np.clip((60-near)/25,0,1)[...,None]*.9; o=o*(1-f)+(g+nz[...,None]*1.3)*f
    a=(A.astype(np.float32)/255)[...,None]; cc=(con.astype(np.float32)/255)[...,None]; base=np.float32([104,104,103])*(1-cc)+np.float32([146,143,134])*cc
    if a.max()>0:
        o=o*(1-a)+(base+nz[...,None])*a
        if C.max()>0: c=(C.astype(np.float32)/255*np.clip(near/3,0,1))[...,None]*.8; o=o*(1-c)+np.float32([196,160,50])*c
    for r,L,W,s,t in S:
        conc='CON' in r['surf'].upper(); tone=np.float32([148,146,138] if conc else [92,92,93]); at=np.abs(t); sh=5 if W>=45 else 1.5
        q=aa(np.minimum(W/2+sh-at,np.minimum(s+45,L+45-s)))[...,None]; o=o*(1-q)+(tone*.86+nz[...,None])*q                        # shoulder and blast pad
        q=aa(np.minimum(W/2-at,np.minimum(s,L-s)))[...,None]; col=tone+nz[...,None]; rub=np.zeros_like(s); wh=np.zeros_like(s); band=lambda x,a,b:np.minimum(aa(x-a),aa(b-x))
        for i,e in enumerate(r['ends']):
            z=(s if i==0 else L-s)-e['disp']; u=t if i==0 else -t; au=np.abs(u); LL=L-e['disp']-r['ends'][1-i]['disp']
            rub=np.maximum(rub,np.exp(-((z-430)/230)**2)*np.exp(-(au/7.5)**2)*(.75 if L>1800 else .35)); wh=np.maximum(wh,0)
            nb={True:16}.get(W>=58,12 if W>=43 else 8 if W>=28 else 6 if W>=22 else 4); p=(au-.9-1.8*0)/3.6; bar=(au>.9)*(au<.9+nb/2*3.6)*np.minimum(aa((au-.9)%3.6),aa(1.8-(au-.9)%3.6)); wh=np.maximum(wh,bar*band(z,6,36))
            if e['disp']>0: wh=np.maximum(wh,band(z,-1.2,.6)*aa(W/2-au))
            id=e['id']; side=id[-1] if id[-1] in 'LRC' else ''; num=id.rstrip('LRC'); num=num if num[0]!='0' or len(num)<2 else num; y0=48
            def text(tx,y0,x0):
                g=glyph(tx); gx=(u-x0)/3.6*60; gy=(9-(z-y0))/9*180; k=(gx>=0)&(gx<59)&(gy>=0)&(gy<179)
                if k.any(): wh[k]=np.maximum(wh[k],cv2.remap(g,gx[k].astype(np.float32).reshape(-1,1),gy[k].astype(np.float32).reshape(-1,1),cv2.INTER_LINEAR).ravel())
            if side: text(side,y0,-1.8); y0+=15
            if len(num)==2: text(num[0],y0,-4.6); text(num[1],y0,1.0)
            elif num: text(num[0],y0,-1.8)
            if L>=1500:                                                                                                          # aiming point and touchdown zone
                ap=400 if LL>=2400 else 300; wd=8 if W>=43 else 6; wh=np.maximum(wh,band(z,ap,ap+(55 if LL>=2400 else 40))*band(au,9,9+wd))
                for dist,n in ((150,3),(300,3),(450,2),(600,2),(750,1),(900,1)):
                    if abs(dist-ap)<60 or dist>LL/2-150: continue
                    for j in range(n): wh=np.maximum(wh,band(z,dist,dist+22.5)*band(au,9+j*3.3,9+j*3.3+1.8))
        d0,d1=r['ends'][0]['disp'],r['ends'][1]['disp']; cl=((s-d0-78)%50<30)*(s>d0+78)*(s<L-d1-78); wh=np.maximum(wh,cl*aa(.45-at)); 
        if W>=28: wh=np.maximum(wh,band(at,W/2-1.5,W/2-.6)*(s>0)*(s<L))
        col=col*(1-.62*rub[...,None]*(1+.5*noise(e0,n1,w,h,res,3,7)[...,None])); wv=(wh*(.86+.25*noise(e0,n1,w,h,res,1.7,9))*(1-.45*rub))[...,None]; col=col*(1-wv)+np.float32([232,232,228])*wv; o=o*(1-q)+col*q
    return np.clip(o+.5,0,255).astype(np.uint8)
def level(base,e0,n1,w,h,res):
    """radar heights are bumpy: smooth profile along each runway, blended out to the sides. e0,n1 = top left corner"""
    from scipy.ndimage import gaussian_filter1d
    R=hit(e0,n1-h*res,w*res,h*res,200)
    if not R: return base
    X,Y=np.meshgrid(np.float32(np.arange(w)+.5)*res,np.float32(np.arange(h)+.5)*res); import bake
    for r in R:
        ax,ay,ux,uy,L,W=geo(r); st=20.0; k=np.arange(-300,L+300+st,st); Z=[]
        xs,ys=ax+ux*k,ay+uy*k; a,b=min(xs)-200,min(ys)-200; gw,gh=int((max(xs)+200-a)/20)+1,int((max(ys)+200-b)/20)+1; D=bake.dem30(a,b,gw,gh,20.0); T=b+gh*20
        for off in (-20,0,20): Z.append(cv2.remap(D,np.float32((xs+uy*off-a)/20-.5).reshape(1,-1),np.float32((T-(ys-ux*off))/20-.5).reshape(1,-1),cv2.INTER_LINEAR)[0])
        P=gaussian_filter1d(np.median(Z,0),200/st,mode='nearest'); dx=X+np.float32(e0-ax); dy=np.float32(n1-ay)-Y; s=dx*np.float32(ux)+dy*np.float32(uy); t=np.abs(dx*np.float32(uy)-dy*np.float32(ux))
        prof=cv2.remap(P.astype(np.float32).reshape(1,-1),((s+300)/st).astype(np.float32),np.zeros_like(s,np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); d=np.maximum(t-(W/2+30),np.maximum(-s-120,s-L-120)); f=np.clip(1-d/130,0,1); f=f*f*(3-2*f); base=(base*(1-f)+prof*f).astype(np.float32)
    return base
if __name__=='__main__':                                                                                                          # preview: runway_paint.py <airport> <out.png>
    import bake; r=[q for q in APT['paint'] if q['apt']==sys.argv[1]][0]; a=dict(r['ends'][0]); _,_,ux,uy,_,_=geo(r); a['e']+=ux*(a['disp']+250); a['n']+=uy*(a['disp']+250); res=float(sys.argv[3]) if len(sys.argv)>3 else .5; q=int(700/res); e0,n0=a['e']-350,a['n']-350
    im,_=bake.s2_image(e0,n0,q,q,res); cv2.imwrite(sys.argv[2],np.hstack([im,paint(im,e0,n0,q,q,res)])[...,::-1])
