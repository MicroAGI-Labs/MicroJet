"""Paints the aircraft, vehicles and shadows of the aerial photo out of the stands offered in the game (taxi.json "stands"): clean concrete, slab joints, lead-in line.
Called by bake.ch_image for every resolution; colours and noise are fixed to world coordinates, so that all levels agree."""
import os, json, math, numpy as np, cv2
from functools import lru_cache
BOX={'E67':(5.5,102.0,42.0)}; FWD,AFT0,HALF0=5.5,79.0,35.5          # box around the stop mark of the nose wheel: ahead, behind, to each side (m)
@lru_cache(1)
def stands():
    from common import ROOT
    p=ROOT+'/data/world/taxi.json'; A=json.load(open(p)) if os.path.exists(p) else {}; return [(s['e'],s['n'],math.radians(s['hdg']),s['ref'],a) for a in('LSZH',) if a in A for s in A[a]['stands'] if s.get('use',1)]
@lru_cache(4)
def roofs(ap):
    from common import ROOT
    return [np.array(t,float) for t in json.load(open(ROOT+'/data/world/taxi.json'))[ap]['term']]
@lru_cache(64)
def colour(i):
    """concrete colour: the typical grey of the photo in and around the box, without white aircraft, shadows, grass and paint"""
    import bake; e,n,h,_,_=stands()[i]; r=1.0; c=140; im,m=bake.ch_image_raw(e-c-40*math.sin(h),n-c-40*math.cos(h),2*c,2*c,r,('img08','img2'),1250)
    p=im.reshape(-1,3).astype(np.float32); mx,mn=p.max(1),p.min(1); l=p.mean(1); k=(mx-mn<26)&(l>60); q=l[k]; hi,ed=np.histogram(q,48,(60,225)); hi=np.convolve(hi,[1,2,3,2,1],'same'); t=ed[hi[:40].argmax()]+1.7; k&=np.abs(l-t)<9; return np.median(p[k],0)
def clean(img,e0,n0,w,h,res):
    if res>4: return img
    n1=n0+h*res; out=None; from runway_paint import noise
    for i,(e,n,hd,ref,ap) in enumerate(stands()):
        _,AFT,HALF=BOX.get(ref,(FWD,AFT0,HALF0))
        if e<e0-130 or e>e0+w*res+130 or n<n0-130 or n>n1+130: continue
        fx,fy=math.sin(hd),math.cos(hd); C=[(e+a*fx+b*fy,n+a*fy-b*fx) for a in(FWD+4,-AFT-4) for b in(-HALF-4,HALF+4)]; x=[(c[0]-e0)/res for c in C]; y=[(n1-c[1])/res for c in C]
        x0,x1=max(0,int(min(x))),min(w,int(max(x))+2); y0,y1=max(0,int(min(y))),min(h,int(max(y))+2)
        if x1-x0<2 or y1-y0<2: continue
        if out is None: out=img.astype(np.float32)
        W,H=x1-x0,y1-y0; E0,N1=e0+x0*res,n1-y0*res; X,Y=np.meshgrid((np.float32(np.arange(W)+.5)*res)+np.float32(E0-e),np.float32(N1-n)-np.float32(np.arange(H)+.5)*res); s=X*fx+Y*fy; t=X*fy-Y*fx   # s ahead of the stop mark, t to the right
        nz=lambda c,k:noise(E0,N1-H*res+H*res,W,H,res,c,k)
        d=np.minimum(np.minimum(FWD-s,s+AFT),HALF-np.abs(t))+nz(6,11)*2.4; a=np.clip(d/2.4+.2,0,1); a=a*a*(3-2*a)
        for r in roofs(ap):
            q=np.stack([(r[:,0]-E0)/res,(N1-r[:,1])/res],1); m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(q*16).astype(np.int32)],255,cv2.LINE_AA,4); a*=1-m.astype(np.float32)/255
        g=nz(31,12)*9+nz(9,13)*7+nz(2.2,14)*5+(nz(.6,15)*7 if res<.7 else 0)+(nz(.22,16)*7 if res<.25 else 0)
        aa=lambda q:np.clip(q/res+.5,0,1); sl=np.floor(s/6.0)*7+np.floor(t/6.0)*13; g+=(np.modf(np.abs(np.sin(sl*12.9898)*43758.5))[0]-.5)*7                          # slabs of 6 m with a slightly different tone
        j=np.maximum(aa(.05-np.abs((s+3)%6-3)),aa(.05-np.abs((t+3)%6-3)))*min(1,.12/res+.15); g-=j*26
        for c,wd,k in((0,1.6,16),(-5.3,1.5,20),(5.3,1.5,20),(-10.5,3.0,9),(10.5,3.0,9)): g-=k*np.exp(-((t-c)/wd)**2)*np.clip((nz(4,17+int(c))+.45),0,1)*np.clip((8+(s if c==0 else -abs(s+(29 if abs(c)<6 else 21))+4))/9 if c else np.clip((6-np.abs(s+2))/6,0,1),0,1)   # tyre marks, oil below the engines
        o=colour(i)+g[...,None]*np.float32([1,.99,.96])
        ln=aa(.13-np.abs(t))*((s<0)&(s>-AFT))*min(1,.35/res+.2); bar=aa(np.minimum(.18-np.abs(s),1.6-np.abs(t))); y_=np.maximum(ln,bar)[...,None]*.85; o=o*(1-y_)+np.float32([206,170,40])*y_
        rl=aa(np.minimum(.12-np.abs(np.abs(t)-(HALF-2.5)),np.minimum(FWD-s,s+AFT-6)))[...,None]*min(1,.3/res+.12)*.7; o=o*(1-rl)+np.float32([176,62,52])*rl
        a=a[...,None]; v=out[y0:y1,x0:x1]; v[:]=v*(1-a)+o*a
    return img if out is None else np.clip(out+.5,0,255).astype(np.uint8)
