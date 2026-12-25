"""Seamless detail textures for the cockpit trims: grained plastic, leather, seat fabric, sheepskin, carpet, perforated grille, brushed metal.
Each set = <name>_c.jpg (base colour) <name>_n.png (normal, +Y up glTF) <name>_r.jpg (occlusion/roughness/metal)."""
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, map_coordinates
rng=np.random.default_rng(350)
def noise(n,s,seed=None): r=rng if seed is None else np.random.default_rng(seed); a=gf(r.standard_normal((n,n)),s,mode='wrap'); return (a-a.mean())/a.std()
def normal(h,k):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; n=np.dstack([-dx,dy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True); return Image.fromarray(np.uint8(np.clip(n*.5+.5,0,1)*255))
def worley(n,k,seed=1,j=.9):
    r=np.random.default_rng(seed); g=np.arange(k); X,Y=np.meshgrid(g,g); p=np.stack([X,Y],-1)+.5+(r.random((k,k,2))-.5)*j; yy,xx=np.mgrid[0:n,0:n]*k/n; cx,cy=xx.astype(int),yy.astype(int); D=[]
    for a in(-1,0,1):
        for b in(-1,0,1): q=p[(cy+a)%k,(cx+b)%k]; ox=(cx+b)//k*k; oy=(cy+a)//k*k; D.append(np.hypot(q[...,0]+ox-xx,q[...,1]+oy-yy))
    D=np.sort(np.array(D),0); return D[0],D[1]
def save(d,name,col,h,nk,rough,ao=None,metal=0.,q=93):
    os.makedirs(d,exist_ok=True); col=np.asarray(col,float); col=np.broadcast_to(col,h.shape+(3,)); Image.fromarray(np.uint8(np.clip(col,0,1)*255)).save(f'{d}/{name}_c.jpg',quality=q); normal(h,nk).save(f'{d}/{name}_n.png',optimize=True)
    ao=np.ones_like(h) if ao is None else ao; r=np.broadcast_to(rough,h.shape); m=np.broadcast_to(metal,h.shape); Image.fromarray(np.uint8(np.clip(np.dstack([ao,r,m]),0,1)*255)).save(f'{d}/{name}_r.jpg',quality=92)
def build(d,n=1024):
    big=noise(n,60); mid=noise(n,14); fine=noise(n,1.1); fg=noise(n,2.4)
    # grained ABS/PC trim: rounded pebble cells (tile = 90 mm)
    a,b=worley(n,96,3); peb=np.clip((b-a)*2.2,0,1)**.55; h=peb*.8+fine*.05; sm=np.clip(big*.5+mid*.35,-1.6,1.6)
    v=1+sm*.005-(1-peb)*.05; save(d,'plastic',np.dstack([v]*3)*.86,h,.55,np.clip(.56+sm*.012+(1-peb)*.1,0,1))
    # leather (tile = 180 mm): irregular cells + creases
    a,b=worley(n,70,5,1.); a2,b2=worley(n,31,8,1.); c=np.clip((b-a)*2.6,0,1)**.5; c2=np.clip((b2-a2)*3.4,0,1)**.4; w=np.clip(1-np.abs(noise(n,20))*7,0,1)*.35; h=c*.7+c2*.5-w+fine*.03; v=.84+sm*.03-(1-c)*.07-w*.06; save(d,'leather',np.dstack([v]*3),h,.9,np.clip(.47+sm*.02+(1-c)*.16,0,1))
    # woven seat fabric (tile = 60 mm): plain weave of melange yarn, 40 threads
    yy,xx=np.mgrid[0:n,0:n]/n; k=40; u=xx*k; w=yy*k; wob=.10*noise(n,9); u=u+wob; w=w+.10*noise(n,9); cu,cw=np.floor(u).astype(int)%k,np.floor(w).astype(int)%k; fu,fw=u%1-.5,w%1-.5; over=((cu+cw)%2==0)
    hu=np.sqrt(np.clip(1-(fu/.5)**2,0,1))*(.55+.45*np.cos(fw*np.pi)); hw=np.sqrt(np.clip(1-(fw/.5)**2,0,1))*(.55+.45*np.cos(fu*np.pi)); h=np.where(over,hu,hw)+.10*np.sin((u*1.5+w*6)*2*np.pi)*over+.10*np.sin((w*1.5+u*6)*2*np.pi)*~over
    r2=np.random.default_rng(9); tu=r2.random((k,8))[cu,(w*8/k).astype(int)%8]; tw=r2.random((k,8))[cw,(u*8/k).astype(int)%8]; mel=np.where(over,tu,tw); v=(.62+.38*h)*(.86+.24*mel+.05*fine+.05*sm); save(d,'fabric',np.dstack([v*.98,v,v*1.03])*.92,h,3.2,.86+.08*(1-h),.5+.5*np.clip(h,0,1))
    # sheepskin-like pile (tile = 120 mm): curly tufts
    s=noise(n,7); s2=noise(n,7); wx,wy=xx*n+16*s,yy*n+16*s2; base=noise(n,2.2); cur=map_coordinates(base,[wy%n,wx%n],order=1,mode='wrap'); t=noise(n,16); h=.55*cur+.9*t; h=(h-h.min())/np.ptp(h); fib=map_coordinates(noise(n,.9),[(wy*1.)%n,(wx*.35)%n],order=1,mode='wrap'); v=.45+.62*h+.05*fib; save(d,'sheep',np.dstack([v,v*.985,v*.95]),h+.02*fib,9.,.95,np.clip(.35+.9*h,0,1))
    # floor carpet (tile = 150 mm)
    a,b=worley(n,110,12); h=np.clip(1-a*1.3,0,1)+.12*fine; v=.55+.5*h+.05*sm; save(d,'carpet',np.dstack([v]*3)*.9,h,2.6,.93,np.clip(.4+.6*h,0,1))
    # perforated grille (tile = 24 mm, 8x8 staggered holes)
    k=8; gx=xx*k; gy=yy*k; gx=gx+.5*(np.floor(gy)%2); r=np.hypot(gx%1-.5,gy%1-.5); ho=1/(1+np.exp((r-.30)*60)); save(d,'grille',np.dstack([(1-.93*ho)*.86]*3),-ho,2.2,.5+.4*ho,1-.85*ho)
    # brushed / anodised metal (tile = 100 mm)
    br=gf(rng.standard_normal((n,n)),(.6,40),mode='wrap'); br/=br.std(); save(d,'brushed',np.dstack([.9+.03*br]*3),br*.12,.5,np.clip(.33+.05*br+.03*sm,0,1),metal=1.)
    # rubber mat with pyramid studs (tile = 80 mm) ; smudge map
    k=10; hx=np.abs((xx*k)%1-.5); hy=np.abs((yy*k)%1-.5); h=np.clip(1-2.6*np.maximum(hx,hy),0,.6)/.6; save(d,'studs',np.dstack([.8+.12*h+.02*sm]*3),h,3.,.62+.2*(1-h),.6+.4*h)
if __name__=='__main__':
    import sys; build(sys.argv[1])
