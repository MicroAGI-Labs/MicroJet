"""Parked aircraft for the aprons (called by props.py): openly licensed models without airline names; fin and wingtips take a colour per aircraft."""
from models import *; import numpy as np
SOURCES.update({'c199ee83':('Private Jet (UNTEXTURED)','Am BORED'),'82e03e41':('A321-200','Yo Boy'),'1e0c6c5c':('A330-300','Yo Boy'),'44892d37':('Boeing 737-800','Yo Boy'),'c9a83c76':('Boeing 787-9','Yo Boy'),'17050ee3':('Air New Zealand Boeing 777 219 ER updated livery','A Random Modeler'),'cf63ac12':('A340-300','Yo Boy'),'c3be63d0':('ATR 72-600','Isidor Goo'),
 'zl1ZHdqC':('falcon50.zip','helijah'),'ee63b26a':('Learjet-55','aarohan.das'),'f0f1089f':('Cirrus SR 22','helijah'),'796b6de2':('Pc12','manilov.ap'),'dea10ede':('Cessna Final Textured','Mysticmojo')})
def clip(T,M,d):
    """the part of a triangle soup where the corner distances d are positive"""
    ins=d>=0; n=ins.sum(1); O=[T[n==3]]; Q=[M[n==3]]
    for c in(1,2):
        t=T[n==c]; e=d[n==c]; m=M[n==c]; o=ins[n==c]; k=(np.argmax(o,1) if c==1 else np.argmin(o,1)); r=np.arange(len(t)); a,b,q=t[r,k],t[r,(k+1)%3],t[r,(k+2)%3]; da,db,dq=e[r,k],e[r,(k+1)%3],e[r,(k+2)%3]; p=a+(b-a)*(da/(da-db))[:,None]; s=a+(q-a)*(da/(da-dq))[:,None]
        if c==1: O.append(np.stack([a,p,s],1)); Q.append(m)
        else: O+=[np.stack([p,b,q],1),np.stack([p,q,s],1)]; Q+=[m,m]
    return np.concatenate(O),np.concatenate(Q)
def cut(T,M,x0,x1):
    """take the slice x0..x1 out and close the gap (a fuselage plug)"""
    A,a=clip(T,M,T[...,0]-x1); B,b=clip(T,M,x0-T[...,0]); B=B.copy(); B[...,0]+=x1-x0; return np.concatenate([A,B]),np.concatenate([a,b])
def split(T,M,d,sel):
    """cut the chosen triangles along d=0 without removing anything"""
    A,a=clip(T[sel],M[sel],d[sel]); B,b=clip(T[sel],M[sel],-d[sel]); return np.concatenate([T[~sel],A,B]),np.concatenate([M[~sel],a,b])
def smooth_skin(T,M,x0,x1,ref,w,zw):
    """press raised lettering between x0 and x1 above the window row back onto the round fuselage (cross section taken at ref) and make it white"""
    from shell import depth
    g=T.mean(1); K=T[(T[...,0].max(1)>ref[0])&(T[...,0].min(1)<ref[1])]; res=50; d,_,o=depth(K,np.array([[1,0,0],[0,1,0],[0,0,1.]]),res); j=slice(int((ref[0]-o[0])*res),int((ref[1]-o[0])*res)); q=[]          # section from above and from the left
    for y in np.arange(.02,w*.8,.04): v=d[int((y-o[1])*res),j]; v=v[v>-1e8]; q.append((y,np.median(v))) if len(v) else None
    top=q[0][1]; zc=top-w; d,_,o=depth(K[(np.abs(K[...,1])<w*1.15).all(1)],np.array([[-1,0,0],[0,0,1],[0,1,0.]]),res); j=slice(int((-ref[1]-o[0])*res),int((-ref[0]-o[0])*res))
    for z in np.arange(zc-.5*w,zc+.75*w,.04): v=d[int((z-o[1])*res),j]; v=v[v>-1e8]; q.append((np.percentile(v,80),z)) if len(v) else None
    q=np.array(q); a=np.arctan2(q[:,1]-zc,q[:,0]); rr=np.hypot(q[:,0],q[:,1]-zc); r=lambda P:np.hypot(P[...,1],P[...,2]-zc); th=lambda P:np.arctan2(P[...,2]-zc,np.abs(P[...,1])); bi=np.linspace(-.3,np.pi/2,50); prof=[]
    for t in bi: k=np.abs(a-t)<.06; prof.append(np.median(rr[k]) if k.any() else np.nan)
    prof=np.array(prof); f=np.isfinite(prof); prof=np.interp(bi,bi[f],prof[f]); print('   skin: radius %.2f, centre %.2f, windows end %.2f'%(w,zc,zw),prof[::7].round(2))
    sel=(g[:,0]>x0-1)&(g[:,0]<x1+1)&(np.abs(g[:,1])<w*1.1)&(g[:,2]>zc)
    for d in(lambda T:T[...,2]-zw,lambda T:T[...,0]-x0,lambda T:x1-T[...,0]): T,M=split(T,M,d(T),sel); g=T.mean(1); sel=(g[:,0]>x0-1)&(g[:,0]<x1+1)&(np.abs(g[:,1])<w*1.1)&(g[:,2]>zc)
    on=(g[:,0]>x0)&(g[:,0]<x1)&(g[:,2]>zw)&(np.abs(g[:,1])<w*1.1)&(np.abs(r(g)-np.interp(th(g),bi,prof))<.3); R=r(T); R0=np.interp(th(T),bi,prof); k=np.where(on[:,None],R0/np.maximum(R,1e-6),1); k=1+(k-1)*np.clip((x1-T[...,0])/1.8,0,1); T=T.copy(); T[...,1]*=k; T[...,2]=(T[...,2]-zc)*k+zc; M=M.copy(); M[on]='white'; M[(g[:,0]>x0)&(g[:,0]<x1)&(g[:,2]>zw-1.6)&(np.abs(np.abs(g[:,1])-w)<.35)&(M=='paint')]='white'
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); e=np.linalg.norm(n,axis=1); g=T.mean(1)-[0,0,zc]; g[:,0]=0; out=np.abs((n*g).sum(1))/(e*np.linalg.norm(g,axis=1)+1e-9); keep=~(on&((e<2e-5)|(out<.75))); T,M=T[keep],M[keep]; g=T.mean(1); L=np.ptp(T[...,0]); x=(g[:,0]-T[...,0].min())/L; ct=np.zeros(len(T)); al=np.zeros(len(T)); import cv2                        # window panes: seen from the side they lie deeper than the skin before and behind them
    for sg in(1,-1):
        d,i,o=depth(T,np.array([[-sg,0,0],[0,0,1],[0,sg,0.]]),60); v=(d>w*.5)&(d<w*1.05); dd=np.where(v,d,0).astype(np.float32); hi=cv2.morphologyEx(dd,cv2.MORPH_CLOSE,np.ones((1,29),np.uint8)); pane=v&(hi-dd>.007)&(hi-dd<.35); np.add.at(al,i[v],1); np.add.at(ct,i[pane],1)
    M[(x>.12)&(x<.9)&(g[:,2]>zw-1.0)&(g[:,2]<zw)&(ct>.6*al)&(al>0)&(M=='white')]='window'
    return T,M
def mirror(T,M,z=0,side=1):
    """replace one half of an aircraft above z (landing gear stays) by the mirrored other half (side = the good one, 1 = left)"""
    U,u=clip(T,M,T[...,2]-z); D,d=clip(T,M,z-T[...,2]); A,a=clip(U,u,U[...,1]*side); B=A[:,::-1]*[1,-1,1]; return np.concatenate([D,A,B]),np.concatenate([d,a,a])
def press(T,M,doors,z0,z1,wmax,w=.68):
    """raised door boxes go back onto the skin next to them"""
    n=T[...,0].max(); T=T.copy(); M=M.copy(); g=T.mean(1); Y=skin(T,wmax,0,0); hs=np.arange(z0-.3,z1+.31,.1)
    for d in doors:
        c=n-d; k=(np.abs(g[:,0]-c)<w)&(g[:,2]>z0-.12)&(g[:,2]<z1+.12)&(np.abs(g[:,1])>.35*wmax)&(np.abs(g[:,1])<wmax); q=T[k]
        if not len(q): continue
        A,B=(np.array([max(Y(c+sg*o,h) for o in(w+.1,w+.2,w+.3)) for h in hs]) for sg in(-1,1)); t=np.clip((q[...,0]-c+w)/(2*w),0,1); L=np.interp(q[...,2],hs,A)*(1-t)+np.interp(q[...,2],hs,B)*t; y=np.abs(q[...,1]); q[...,1]=np.sign(q[...,1])*np.where((L>.5)&(y>L-.12),L,y); T[k]=q; M[k&(M!='paint')]='white'
    e=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); return T[e>1e-7],M[e>1e-7]
def cabin(T,M,x0,x1,zc,ref,wmax,zw,w,h,doors,zd,xt,hd=1.9):
    """new smooth upper fuselage with windows and doors; distances x0 (rear), x1 (front) and xt (start of the taper) from the nose"""
    T,M=press(T,M,doors,zd-.1,zd+hd+.3,wmax); n=T[...,0].max(); T,M=reskin(T,M,n-x0,n-x1,zc,(n-ref[1],n-ref[0]),wmax,n-xt); T,M=add_windows(T,M,[x for x in np.arange(n-x0+.35,n-x1-.2,.533) if not any(abs(x-n+d)<.9 for d in doors)],zw,w,h,wmax); return add_doors(T,M,[n-d for d in doors],zd,h=hd,wmax=wmax)
def fin_foot(T,M):
    """fin below the painted part: emblems there are taken off and the clean fin goes down into the fuselage"""
    from shell import depth
    L=np.ptp(T[...,0]); g=T.mean(1); F=T[(M=='paint')&(np.abs(g[:,1])<.012*L)]; z0=F[...,2].min(); z1=F[...,2].max(); low=F[F[...,2].max(1)<z0+.2*(z1-z0)]; h=z0+.12*(z1-z0); e=lambda z:(lambda q:(q[:,0].min(),q[:,0].max()))(F.reshape(-1,3)[np.abs(F.reshape(-1,3)[:,2]-z)<.04*(z1-z0)])
    (a0,b0),(a1,b1)=e(z0+.06*(z1-z0)),e(z0+.3*(z1-z0)); sa,sb=(a1-a0)/(.24*(z1-z0)),(b1-b0)/(.24*(z1-z0)); d,_,o=depth(T[(np.abs(g[:,1])<1.6)],np.eye(3),30); Z=lambda x:np.median([d[int((y-o[1])*30),int((x-o[0])*30)] for y in(-.06,0,.06)])
    xa,xb=b0+1.6,max(a0-.35,T[...,0].min()+.4); P=np.polyfit([xb,xa],[min(Z(xb),Z(xa)),Z(xa)],1); line=lambda T:T[...,2]-np.polyval(P,T[...,0])-.05; zone=lambda T:(lambda g:(g[:,0]>a0-.3)&(g[:,0]<b0+1.5)&(np.abs(g[:,1])<.022*L)&(g[:,2]<z0+.06))(T.mean(1))
    T,M=split(T,M,line(T),zone(T)&(line(T).min(1)<0)&(line(T).max(1)>0)); k=zone(T)&(line(T).mean(1)>0); print('   fin foot: line',np.round(np.polyval(P,[xb,xa]),2),'paint from',round(z0,2),'removed',int(k.sum())); T,M=T[~k],M[~k]
    zb=min(np.polyval(P,[a0,b0]))-.25; X=np.array([0,.015,.05,.12,.25,.4,.6,.8,1.]); Y=5*.10*(.2969*np.sqrt(X)-.126*X-.3516*X**2+.2843*X**3-.1036*X**4); O=[]; S=[]
    for z in np.linspace(zb,z0+.04,4): a,b=a0+sa*(z-z0),b0+sb*(z-z0); S.append([[(b-(b-a)*x,q*y*(b-a),z) for x,y in zip(X,Y)] for q in(1,-1)])
    for A,B in zip(S[:-1],S[1:]):
        for q in(0,1):
            for i in range(len(X)-1): v=(A[q][i],A[q][i+1],B[q][i+1],B[q][i]); v=v[::-1] if q==0 else v; O+=[v[:3],(v[0],v[2],v[3])]
    return np.concatenate([T,np.array(O,float)]),np.concatenate([M,np.array(['white']*len(O),dtype=object)])
def new_fin(T,M):
    """replace a fin with raised logos by a clean one of the same outline"""
    from shell import depth
    g=T.mean(1); lo,hi=T.reshape(-1,3).min(0),T.reshape(-1,3).max(0); L=hi[0]-lo[0]; f=(M=='paint')&(np.abs(g[:,1])<.012*L); F=T[f]; z0=F[...,2].min(); z1=F[...,2].max(); d,_,o=depth(F,np.array([[1,0,0],[0,0,1],[0,-1,0.]]),50); S=[]
    for z in np.concatenate([np.linspace(z0+.03,z1-.25,14),[z1-.12,z1-.03]]):
        r=np.where(d[np.clip(int((z-o[1])*50),0,d.shape[0]-1)]>-1e8)[0]; S.append((o[0]+r[0]/50,o[0]+(r[-1]+1)/50,z if len(S) else z0-.05)) if len(r)>2 else None
    X=np.array([0,.015,.05,.12,.25,.4,.6,.8,1.]); Y=5*.10*(.2969*np.sqrt(X)-.126*X-.3516*X**2+.2843*X**3-.1036*X**4); O=[]; P=[[[(b-(b-a)*x,s*y*(b-a)*(.35 if k==len(S)-1 else 1),z) for x,y in zip(X,Y)] for s in(1,-1)] for k,(a,b,z) in enumerate(S)]
    for A,B in zip(P[:-1],P[1:]):
        for s in(0,1):
            for i in range(len(X)-1): q=(A[s][i],A[s][i+1],B[s][i+1],B[s][i]); q=q[::-1] if s==0 else q; O+=[q[:3],(q[0],q[2],q[3])]
    A=P[-1]
    for i in range(len(X)-1): q=(A[0][i],A[0][i+1],A[1][i+1],A[1][i]); O+=[q[:3],(q[0],q[2],q[3])]
    O=np.array(O,float); return np.concatenate([T[~f],O]),np.concatenate([M[~f],np.array(['paint']*len(O),dtype=object)])
def soup(f,fwd,length,drop=(),white=()):
    """model -> triangles with flat colours; brand colours become white, fin and wingtips 'paint'"""
    s=Src(f).frame(fwd,length,drop); T=[];M=[];Z=[]
    for nm,m,P,N,U,I in s.G:
        inf,p=s.info(m); c=s.mean(m,U,I); q=c.max(1)-c.min(1); k=[('window' if inf.get('alphaMode')=='BLEND' else 'white' if any(w in m for w in white) or q_>.16 and c_.max()>.12 else 'white' if c_.min()>.7 else nearest(c_,('rubber','void','red','orange','yellow','blue','brown','lamp'))) for c_,q_ in zip(c,q)]; T.append(P[I]); M+=k; Z.append((q>.16)&(c.max(1)>.12))
    T=np.concatenate(T); Z=np.concatenate(Z); s.brand=T[Z&(T[...,0].min(1)>T[...,0].max()-.115*np.ptp(T[...,0]))]; M=np.array(M,dtype=object); g=T.mean(1); hs=np.abs(T[...,1]).max(); L=np.ptp(T[...,0]); lo=T[...,0].min(); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n=np.abs(n)/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
    top=np.percentile(T[(np.abs(g[:,0]-lo-L*.6)<L*.1)&(np.abs(g[:,1])<1)][...,2],99.5); zf=top+.012*L
    T,M=split(T,M,T[...,2]-zf,(g[:,0]<lo+.3*L)&(np.abs(g[:,1])<.03*L)); g=T.mean(1); T,M=split(T,M,np.abs(T[...,1])-.955*hs,np.abs(g[:,1])>.8*hs); g=T.mean(1); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n=np.abs(n)/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
    M[(np.abs(g[:,1])<.012*L)&(g[:,2]>zf)&(g[:,0]<lo+.3*L)&(M!='window')]='paint'; M[(np.abs(g[:,1])>.955*hs)&(M!='window')]='paint'; return s,T,M
def far(T,M,sides=10,ns=13,gear=True):
    """clean distant model of an airliner: round sections, wings, fin, engines and wheels measured from the full one"""
    from shell import depth
    res=20; V=T.reshape(-1,3); lo,hi=V.min(0),V.max(0); L=hi[0]-lo[0]; hs=hi[1]; top,_,to=depth(T,np.eye(3),res); bot,_,bo=depth(T,np.array([[1,0,0],[0,-1,0],[0,0,-1.]]),res); sil=top>-1e8; O=[]
    def col(x,y,b=False):
        if not(np.isfinite(x) and np.isfinite(y)): return np.nan
        i=int(np.clip((( -y if b else y)-(bo if b else to)[1])*res,0,top.shape[0]-1)); j=int(np.clip((x-to[0])*res,0,top.shape[1]-1)); z=(bot if b else top)[i,j]; return (-z if b else z) if abs(z)<1e8 else np.nan
    def quad(a,b,c,d,m): O.append((m,(a,b,c))); O.append((m,(a,c,d)))
    mid=[V[(np.abs(V[:,0]-x)<L*.02)&(np.abs(V[:,1])<L*.05)] for x in(lo[0]+L*.72,)][0]; R=np.nanmedian([col(lo[0]+L*q,0)-col(lo[0]+L*q,0,True) for q in(.68,.72,.76,.8)])/2; W=np.nanpercentile([max(abs(y) for y in np.arange(-R*1.4,R*1.4,.05) if np.isfinite(col(lo[0]+L*q,y))) for q in(.72,.76,.8)],50)
    X=lo[0]+L*np.array([0,.03,.08,.15,.22,.30,.45,.62,.80,.90,.945,.975,.995])[::1 if ns>9 else 2]; sec=[]
    for x in X:
        xs=x
        while x<lo[0]+.1*L and not np.isfinite(col(max(x,lo[0]+.1),0,True)): x+=.1
        zt=(lambda q:min(q)+.05*R if q else np.nan)([v for v in(col(max(x,lo[0]+.1),y) for y in(-.3*R,-.42*R,.3*R,.42*R)) if np.isfinite(v)]) if x<lo[0]+.32*L else col(min(x,hi[0]-.05),0); zb=col(np.clip(x,lo[0]+.1,hi[0]-.05),0,True); zb=zb if np.isfinite(zb) else zt-.2; zt=zt if np.isfinite(zt) and zt>zb+.1 else zb+.3*R; k=(zt-zb)/2
        if lo[0]+.35*L<x<lo[0]+.7*L: zb=zt-2*R; k=R
        k=min(k,R*1.02); w=min(W,k*W/R); w=w if x>lo[0]+.3*L else min(w,k*1.0); sec.append([(xs,w*np.cos(t),zt-k+k*np.sin(t)) for t in np.linspace(0,2*np.pi,sides,endpoint=False)+np.pi/sides])
    for a,b in zip(sec[:-1],sec[1:]):
        for i in range(sides): n=(i+1)%sides; quad(a[i],b[i],b[n],a[n],'white')
    for s_,f in((sec[0],1),(sec[-1],-1)):
        c=tuple(np.mean(s_,0)+np.array([0 if f>0 else .005*L,0,0]))
        for i in range(sides): n=(i+1)%sides; O.append(('white',(c,s_[i],s_[n]) if f>0 else (c,s_[n],s_[i])))
    yc=np.arange(sil.shape[0])/res+to[1]
    def chord(y,xa,xb):
        i=int((y-to[1])*res); r=np.where(sil[np.clip(i,0,sil.shape[0]-1),max(0,int((xa-to[0])*res)):int((xb-to[0])*res)])[0]; return (xa+r[0]/res,xa+(r[-1]+1)/res) if len(r)>2 else None
    def surf(ys,xa,xb,m,tk):
        S=[]
        for y in ys:
            c=chord(y,xa,xb)
            if c is None: continue
            z=np.nanmedian([col(c[0]+(c[1]-c[0])*q,y) for q in(.45,.55,.65)]); t=(c[1]-c[0])*tk; S.append((c,y,z,t))
        if S: c,y,z,t=S[0]; S[0:0]=[((c[0],c[1]+.12*(c[1]-c[0]) if y>W else c[1]),W*.3,z-.05*(c[1]-c[0]),t)]
        for sg in(1,-1):
            P=[[(c[0],sg*y,z-t*.6),(c[0]+(c[1]-c[0])*.55,sg*y,z),(c[1],sg*y,z-t*.7),(c[0]+(c[1]-c[0])*.55,sg*y,z-t)] for c,y,z,t in S]
            for a,b in zip(P[:-1],P[1:]):
                for i in range(4): n=(i+1)%4; q=(a[i],a[n],b[n],b[i]); quad(*(q if sg>0 else q[::-1]),m)
            if P: q=P[-1]; quad(*(q if sg<0 else q[::-1]),m)
    surf([max(W*1.3,hs*.15),hs*.24,hs*.36,hs*.6,hs*.93],lo[0]+.3*L,lo[0]+.72*L,'white',.10); ht=max(y for y in np.arange(W,hs*.6,.1) if chord(y,lo[0],lo[0]+.2*L)); surf([W*.35,ht*.6,ht*.97],lo[0],lo[0]+.2*L,'white',.08)
    e=.0; side=T[(np.abs(T[...,1])<.012*L).all(1)&(T[...,0]<lo[0]+.33*L).all(1)]; d,_,so=depth(side,np.array([[1,0,0],[0,0,1],[0,-1,0.]]),res); st=[]
    zt=col(lo[0]+.32*L,0); 
    for z in(zt-.03*L*.3,zt+.012*L,zt+(hi[2]-zt)*.5,hi[2]-.12):
        r=np.where(d[np.clip(int((z-so[1])*res),0,d.shape[0]-1)]>-1e8)[0]
        if len(r)>2: st.append((so[0]+r[0]/res,so[0]+(r[-1]+1)/res,z))
    if len(st)>1: st[0]=(st[0][0],min(st[0][1],st[1][1]+.04*L),st[0][2])
    for a,b in zip(st[:-1],st[1:]):
        for sg in(1,-1):
            t=lambda s:.05*(s[1]-s[0]); A=[(a[0],0,a[2]),(a[0]+.6*(a[1]-a[0]),sg*t(a),a[2]),(a[1],0,a[2])]; B=[(b[0],0,b[2]),(b[0]+.6*(b[1]-b[0]),sg*t(b),b[2]),(b[1],0,b[2])]
            for i in(0,1): q=(A[i],A[i+1],B[i+1],B[i]); quad(*(q if sg<0 else q[::-1]),'paint' if a[2]>zt else 'white')
    # engines: parts hanging below the wing
    G=V[(V[:,1]>W+.35)&(V[:,0]>lo[0]+.4*L)&(V[:,0]<lo[0]+.8*L)]; zw=np.array([np.nanmin([col(x,y) for x in np.linspace(lo[0]+.4*L,lo[0]+.7*L,25) if np.isfinite(col(x,y))]+[99]) for y in np.linspace(W,hs,60)]); G=G[(G[:,2]<np.interp(G[:,1],np.linspace(W,hs,60),zw)-.03*R-.35)&(G[:,2]>.02*L*.35+.25)]; ys=np.sort(G[G[:,0]>lo[0]+.5*L][:,1]); gr=[q for q in np.split(ys,np.where(np.diff(ys)>.45)[0]+1) if len(q)>150 and np.ptp(q)>1.2] if len(ys) else []
    gr=[q for i,q in enumerate(gr) if not any(abs((q[0]+q[-1])-(p[0]+p[-1]))<8 and len(p)>len(q) for j,p in enumerate(gr) if j!=i)]
    for q in gr:
        E=G[(G[:,1]>=q[0])&(G[:,1]<=q[-1])]; y=(q[0]+q[-1])/2; f=E[E[:,0]>np.percentile(E[:,0],35)]; r=min(np.ptp(q)/2,1.95); zb=np.percentile(f[:,2],1); z=zb+r; x1=np.percentile(E[:,0],99.8); x0=max(np.percentile(E[:,0],2),x1-4.2*r); n=max(6,sides-2)
        for sg in(1,-1):
            C=[[(x,sg*y+rr*np.cos(t),z+rr*np.sin(t)) for t in np.linspace(0,2*np.pi,n,endpoint=False)] for x,rr in((x0,r*.55),(x0+(x1-x0)*.45,r*.98),(x1,r*.9))]
            for a,b in zip(C[:-1],C[1:]):
                for i in range(n): k=(i+1)%n; quad(a[i],b[i],b[k],a[k],'white')
            for i in range(1,n-1): O.append(('plastic',(C[2][0],C[2][i],C[2][i+1])))
    if gear:                                                                     # legs and wheels from what touches the ground
        g=V[V[:,2]<.35]; 
        for a in range(6):
            if len(g)<4: break
            c=g[0]; k=(np.abs(g[:,0]-c[0])<2.8)&(np.abs(g[:,1]-c[1])<1.6); q=g[k]; g=g[~k]; p0,p1=q.min(0),q.max(0); h=np.percentile(V[(np.abs(V[:,0]-p0[0])<3)&(np.abs(V[:,1])<R*.3)][:,2],2) if abs(c[1])<.8 else R*.9; w=min(1.2,.3*(hi[2]*.1)+.35)
            x0,y0,x1,y1=p0[0],p0[1],p1[0],p1[1]; b=[(x0-.25,y0),(x1+.25,y0),(x1+.25,y1),(x0-.25,y1)]
            for i in range(4): n=(i+1)%4; quad((*b[i],0),(*b[n],0),(*b[n],w),(*b[i],w),'rubber')
            quad(*[(*q_,w) for q_ in b],'rubber'); xm,ym=(x0+x1)/2,(y0+y1)/2; e=.16
            quad((xm-e,ym,w*.5),(xm+e,ym,w*.5),(xm+e,ym,max(h,w)+.6),(xm-e,ym,max(h,w)+.6),'silver'); quad((xm,ym-e,w*.5),(xm,ym+e,w*.5),(xm,ym+e,max(h,w)+.6),(xm,ym-e,max(h,w)+.6),'silver')
    return np.array([x[1] for x in O],float),np.array([x[0] for x in O],dtype=object)
def add_windows(T,M,xs,z,w,h,wmax=3.2):
    """dark oval panes on both sides, lying on the skin"""
    from shell import depth
    O=[]; a=np.linspace(0,2*np.pi,10,endpoint=False)+.31
    for sg in(1,-1):
        d,_,o=depth(T[(np.abs(T[...,1])<wmax).all(1)],np.array([[-sg,0,0],[0,0,1],[0,sg,0.]]),50)
        def Y(x,z): v=d[int(np.clip((z-o[1])*50,0,d.shape[0]-1)),int(np.clip((-sg*x-o[0])*50,0,d.shape[1]-1))]; return v+.012
        for x in xs:
            p=[(x+w/2*np.sign(np.cos(t))*abs(np.cos(t))**.7,z+h/2*np.sign(np.sin(t))*abs(np.sin(t))**.7) for t in a]; q=[(u,sg*Y(u,v),v) for u,v in p]
            if min(sg*k[1] for k in q)<.5: continue
            for i in range(1,len(q)-1): O.append((q[0],q[i],q[i+1]) if sg<0 else (q[0],q[i+1],q[i]))
    return np.concatenate([T,np.array(O,float)]),np.concatenate([M,np.array(['window']*len(O),dtype=object)])
def add_gear(T,M,legs):
    """legs: (x, y, wheel radius, wheels side by side, attachment height)"""
    O=[]; Q=[]; n=16; A=np.linspace(0,2*np.pi,n,endpoint=False)
    def cyl(p,q,r,m,caps=True):
        p,q=np.array(p,float),np.array(q,float); d=(q-p)/np.linalg.norm(q-p); u=np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0]); u/=np.linalg.norm(u); v=np.cross(d,u); a=[p+r*(np.cos(t)*u+np.sin(t)*v) for t in A]; b=[q+r*(np.cos(t)*u+np.sin(t)*v) for t in A]
        for i in range(n):
            j=(i+1)%n; O.extend([(a[i],a[j],b[j]),(a[i],b[j],b[i])]); Q.extend([m]*2)
            if caps: O.extend([(p,a[j],a[i]),(q,b[i],b[j])]); Q.extend([m]*2)
    for x,y,r,k,z in legs:
        o=.17 if k==2 else 0; cyl((x,y,r),(x,y,z),.055,'silver'); cyl((x,y-.24,r),(x,y+.24,r),.04,'silver')
        for s in((-1,1) if k==2 else (0,)): c=y+s*o; cyl((x,c-.085,r),(x,c+.085,r),r,'rubber'); cyl((x,c-.09,r),(x,c+.09,r),r*.52,'silver')
    return np.concatenate([T,np.array(O,float)]),np.concatenate([M,np.array(Q,dtype=object)])
def glaze(T,M,frame='plastic',x0=11.4):
    """everything enclosed by the dark window frame of the cockpit becomes glass"""
    import cv2; from shell import basis
    G=T.mean(1); F=(M==frame)&(G[:,0]>x0); M=M.copy()
    for sg in(1,-1):
        R=basis((.72,.62*sg,.32)); V=T@R.T; o=V[F].reshape(-1,3).min(0)[:2]-.05; w,h=(np.ceil((V[F].reshape(-1,3).max(0)[:2]+.05-o)*200)).astype(int); im=np.zeros((h,w),np.uint8); q=F&(G[:,1]*sg>-.12)
        for t in V[q]: cv2.fillPoly(im,[np.round((t[:,:2]-o)*200).astype(np.int32)],255)
        im=cv2.morphologyEx(im,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)); c,_=cv2.findContours(im,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); im[:]=0; cv2.drawContours(im,c,-1,255,-1)
        p=((G@R.T)[:,:2]-o)*200; ix=np.round(p).astype(int); ok=(ix>=0).all(1)&(ix[:,0]<w)&(ix[:,1]<h)&(G[:,0]>x0)&(G[:,1]*sg>-.02)&(M=='white')&(G[:,2]>1.7); k=np.where(ok)[0]; M[k[im[ix[k,1],ix[k,0]]>0]]='window'
    return M
def skin(T,z,x0,x1,res=40):
    """side of the fuselage: function (x, z) -> |y|"""
    from shell import depth
    d,_,o=depth(T[(np.abs(T[...,1])<z).all(1)],np.array([[-1,0,0],[0,0,1],[0,1,0.]]),res)
    return lambda x,h:d[int(np.clip((h-o[1])*res,0,d.shape[0]-1)),int(np.clip((-x-o[0])*res,0,d.shape[1]-1))]
def reskin(T,M,x0,x1,zc,ref,wmax,xt=None):
    """replace the upper part (above zc) of a round fuselage between x0 and x1 by a clean smooth one; section measured at ref"""
    from shell import depth
    K=T[(T[...,0].max(1)>ref[0])&(T[...,0].min(1)<ref[1])&(np.abs(T[...,1])<wmax).all(1)]; d,_,o=depth(K,np.array([[1,0,0],[0,1,0],[0,0,1.]]),50); i=int(((ref[0]+ref[1])/2-o[0])*50); top=np.median(d[int(-o[1]*50),i-5:i+5]); Y=skin(K,wmax,*ref); w=np.median([Y(x,zc+.05) for x in np.linspace(*ref,9)]); h=top-zc
    q=[]                                                                                            # superellipse through the measured half width and height
    P=[(z,np.median([Y(x,z) for x in np.linspace(*ref,9)])) for z in np.linspace(zc+.2*h,zc+.93*h,12)]; n=min(np.arange(1.6,2.6,.02),key=lambda n:sum((w*(1-((z-zc)/h)**n)**(1/n)-y)**2 for z,y in P)); a=np.linspace(0,np.pi,41); c,s=np.cos(a),np.sin(a); sec=np.stack([w*np.sign(c)*np.abs(c)**(2/n),zc+h*np.abs(s)**(2/n)],1)
    print('   section: half width %.2f, height %.2f above %.2f, exponent %.2f'%(w,h,zc,n))
    Q_=T[(np.abs(T[...,1])<wmax).all(1)&(T[...,0].min(1)>ref[1]-4)]; d2,_,o2=depth(Q_,np.array([[1,0,0],[0,1,0],[0,0,1.]]),40); Y2=skin(Q_,wmax,0,0)
    if xt is not None: Q3=T[(np.abs(T[...,1])<wmax).all(1)&(T[...,0].max(1)<ref[0]+3)]; d3,_,o3=depth(Q3,np.array([[1,0,0],[0,1,0],[0,0,1.]]),40); Y3=skin(Q3,wmax,0,0)
    def sec_at(x):                                                                                  # narrower towards the nose
        if xt is not None and x<xt:                                                                 # and towards the tail (measurements in an open gap are left out)
            q=[Y3(x+e,zc+.05) for e in np.linspace(-.4,.4,17)]; q=[v for v in q if v>0]; w2=np.median(q) if q else w; q=d3[int(-o3[1]*40),max(0,int((x-.4-o3[0])*40)):int((x+.4-o3[0])*40)]; q=q[q>zc]; h2=np.median(q)-zc if len(q) else h
            return np.stack([sec[:,0]*min(1,w2/w),zc+(sec[:,1]-zc)*min(1,h2/h)],1)
        if x<x1-6: return sec
        w2=np.median([Y2(x+e,zc+.05) for e in(-.05,0,.05)]); h2=np.median(d2[int(-o2[1]*40),int((x-o2[0])*40)-1:int((x-o2[0])*40)+2])-zc; return np.stack([sec[:,0]*min(1,w2/w),zc+(sec[:,1]-zc)*min(1,h2/h)],1)
    G=lambda T:T.mean(1); on=lambda T:(np.abs(T[...,1])<wmax).all(1)&(G(T)[:,2]<top+.05)
    for pl in(x0,x1): s_=on(T)&(T[...,0].min(1)<pl)&(T[...,0].max(1)>pl); T,M=split(T,M,T[...,0]-pl,s_)
    s_=on(T)&(G(T)[:,0]>x0)&(G(T)[:,0]<x1)&(T[...,2].min(1)<zc)&(T[...,2].max(1)>zc); T,M=split(T,M,T[...,2]-zc,s_); g=G(T); T_,M_=T[~(on(T)&(g[:,0]>x0)&(g[:,0]<x1)&(g[:,2]>zc))],M[~(on(T)&(g[:,0]>x0)&(g[:,0]<x1)&(g[:,2]>zc))]
    O=[]; X=np.concatenate([np.linspace(x0,x1-6,20 if xt is None else 34),np.linspace(x1-6,x1,13)[1:]]); X[-1]-=.01; SC=[sec_at(x) for x in X]
    for u,v,a_,b_ in zip(X[:-1],X[1:],SC[:-1],SC[1:]):
        for i in range(len(sec)-1): A,B,C,D=(u,*a_[i]),(v,*b_[i]),(v,*b_[i+1]),(u,*a_[i+1]); O+=[(A,B,C),(A,C,D)]
    O=np.array(O,float); nn=np.cross(O[:,1]-O[:,0],O[:,2]-O[:,0]); out=(nn[:,1]*O.mean(1)[:,1]+nn[:,2]*(O.mean(1)[:,2]-zc))<0; O[out]=O[out][:,::-1]
    return np.concatenate([T_,O]),np.concatenate([M_,np.array(['white']*len(O),dtype=object)])
def add_doors(T,M,xs,z0,w=1.07,h=1.9,t=.03,wmax=3.8):
    """thin grey door outlines on both sides"""
    Y=skin(T,wmax,0,0); O=[]
    for sg in(1,-1):
        def bar(x0,x1,z0,z1):
            n=max(1,int(round((z1-z0)/.12))); Z=np.linspace(z0,z1,n+1)
            for a,b in zip(Z[:-1],Z[1:]):
                xm=(x0+x1)/2; ya,yb=Y(xm,a)+.012,Y(xm,b)+.012
                if min(ya,yb)<.3: continue
                A,B,C,D=(x0,sg*ya,a),(x1,sg*ya,a),(x1,sg*yb,b),(x0,sg*yb,b); O.extend([(A,C,B),(A,D,C)] if sg>0 else [(A,B,C),(A,C,D)])
        for x in xs:
            for q in((x-w/2,x-w/2+t,z0,z0+h),(x+w/2-t,x+w/2,z0,z0+h),(x-w/2,x+w/2,z0,z0+t),(x-w/2,x+w/2,z0+h-t,z0+h)): bar(*q)
    return np.concatenate([T,np.array(O,float)]),np.concatenate([M,np.array(['grey']*len(O),dtype=object)])
def details(T,M,r=.7,rn=.53):
    """dark cockpit glass and tyres where the source model has only grey ones"""
    from shell import wheels_of
    G=T.mean(1); M=M.copy(); n=T[...,0].max(); f=np.isin(M,['grey','silver','plastic']); L=np.ptp(T[...,0]); c=(G[:,0]>n-.085*L)&(G[:,0]<n-.02*L); zc=np.percentile(G[c&(M=='white')][:,2],45)
    if not(c&(M=='window')).any(): M[c&f&(G[:,2]>zc)]='window'
    W=wheels_of(T,r); X=sorted({round(x,2) for x,_ in W}) or []
    for x in X: q=rn if x>max(X)-.5 and len(X)>1 else r; d=np.hypot(G[:,0]-x,G[:,2]-q); M[f&(d<q*1.05)&(d>q*.60)&(G[:,2]<2*q*1.03)]='rubber'
    print('   wheels at',X,'glass',int((c&(M=='window')).sum())); return M
def patch(T,M,B):
    """raised emblems B (triangles) at the nose: taken off, the hole closed with a smooth surface fitted to the skin around"""
    import cv2; from shell import depth
    if not len(B): return T,M
    r=100; key=lambda t:np.round(t.mean(1)*2000).astype(np.int64); b=set(map(tuple,key(B))); keep=np.array([tuple(k) not in b for k in key(T)]); print('   emblem triangles',(~keep).sum()); T,M=T[keep],M[keep]; O=[]
    for sg in(1,-1):
        E=B[B.mean(1)[:,1]*sg>0]
        if not len(E): continue
        R=np.array([[-sg,0,0],[0,0,1],[0,sg,0.]]); V=E@R.T; o=V.reshape(-1,3).min(0)[:2]-.7; w,h=np.ceil((V.reshape(-1,3).max(0)[:2]+.7-o)*r).astype(int); m=np.zeros((h,w),np.uint8)
        for t in V: cv2.fillPoly(m,[np.round((t[:,:2]-o)*r).astype(np.int32)],255)
        near=T[(np.abs(T.mean(1)[:,0]-E[...,0].mean())<4)]; d,_,_=depth(near,R,r,o,(w,h)); D=lambda c:cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*c+1,2*c+1)))>0; ring=D(45)&~D(4)&(d>.2); y,x=np.where(ring); y,x=y[::7],x[::7]; z=d[y,x]; W,H=w/2,h/2
        F=lambda x,y:np.stack([((x-W)/W)**i*((y-H)/H)**j for i in range(5) for j in range(5-i)],-1); g=np.ones(len(z),bool)
        for _ in range(5): c=np.linalg.lstsq(F(x[g],y[g]),z[g],rcond=None)[0]; e=np.abs(F(x,y)@c-z); g=e<max(.006,np.median(e[g])*3)
        print('   patch',sg,(w,h),'fit error mm',round(float(np.median(e[g]))*1000,1),'used',round(float(g.mean()),2)); st=5; P=D(9); X,Y=np.meshgrid(np.arange(0,w,st),np.arange(0,h,st)); Zf=(F(X.astype(float),Y.astype(float))@c)+.005; Q=np.stack([X/r+o[0],Y/r+o[1],Zf],-1)@R
        for i in range(X.shape[0]-1):
            for j in range(X.shape[1]-1):
                if P[Y[i,j]:Y[i,j]+st+1,X[i,j]:X[i,j]+st+1].any(): A,B_,C,D_=Q[i,j],Q[i,j+1],Q[i+1,j+1],Q[i+1,j]; O+=[(A,B_,C),(A,C,D_)]
    O=np.array(O,float); return np.concatenate([T,O]),np.concatenate([M,np.array(['white']*len(O),dtype=object)])
def panes(T,M):
    """recessed cockpit windows become glass"""
    import cv2; from shell import depth,basis
    M=M.copy(); G=T.mean(1); n=T[...,0].max(); L=np.ptp(T[...,0]); q=np.where(G[:,0]>n-.12*L)[0]; K=lambda c:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(c,c)); zc=(T[q][...,2].max()+T[q][...,2].min())/2; hit=np.zeros(len(q),bool)
    for v in((.8,.55,.22),(.8,-.55,.22),(.95,0,.3),(.45,.85,.2),(.45,-.85,.2)):
        R=basis(v); d,_,o=depth(T[q],R,50); m=d>-1e8; e=d.copy(); e[~m]=d[m].min(); r=cv2.morphologyEx(e.astype(np.float32),cv2.MORPH_CLOSE,K(51))-e; r=(cv2.erode(m.astype(np.uint8),K(27))>0)&(r>.007); r=cv2.morphologyEx(r.astype(np.uint8),cv2.MORPH_OPEN,K(9)); V=G[q]@R.T; x,y=((V[:,:2]-o)*50).astype(int).T; ok=(np.abs(V[:,2]-d[y,x])<.05)&(r[y,x]>0); hit|=ok
    hit&=(G[q][:,0]<n-.02*L)&(G[q][:,0]>n-min(.085*L,4.3))&(M[q]!='paint')&(G[q][:,2]>zc); A=np.linalg.norm(np.cross(T[q][:,1]-T[q][:,0],T[q][:,2]-T[q][:,0]),axis=1)*hit; z=G[q][:,2]; b=np.arange(zc,z.max(),.05); c=b[np.argmax([A[np.abs(z-u)<.35].sum() for u in b])]; hit&=np.abs(z-c)<.42; M[q[hit]]='window'; print('   cockpit glass',hit.sum()); return M
