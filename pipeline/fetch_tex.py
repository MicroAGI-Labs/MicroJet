"""Poly Haven CC0 ground textures -> data/world/tex/detail_c.bin / detail_n.bin (1024^2 x 8 layers RGBA8, with mips) + mean linear albedo."""
import requests,io,os,sys,numpy as np; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
H={'User-Agent':'texture-fetch/1.0'}; L=[['aerial_grass_rock','rocky_terrain_02','leafy_grass','grass_path_2'],['rock_face','cliff_side','rock_face_03','aerial_rocks_02'],['ganges_river_pebbles','gravel_floor','rocky_trail','rocks_ground_02'],['asphalt_02','asphalt_01','aerial_asphalt_01'],['concrete_floor_worn_001','concrete_floor_02','concrete_floor'],['snow_02','snow_01','snow_03'],['forest_leaves_02','forrest_ground_01','forest_ground_04'],['brown_mud_leaves_01','brown_mud','dirt_floor']]
O='data/world/tex'; R='data/raw/tex'; os.makedirs(O,exist_ok=True); os.makedirs(R,exist_ok=True)
def get(id):
    j=requests.get('https://api.polyhaven.com/files/'+id,headers=H,timeout=30)
    if j.status_code!=200: return None
    j=j.json(); r=[]
    for k in (('Diffuse','diff','Color'),('nor_gl',),('Rough','rough')):
        m=next((x for x in k if x in j),None)
        if not m: return None
        q=j[m].get('2k',j[m].get('1k')); u=(q.get('jpg') or q.get('png'))['url']; p=f'{R}/{id}_{m}.img'
        if not os.path.exists(p): open(p,'wb').write(requests.get(u,headers=H,timeout=120).content)
        r.append(Image.open(p))
    return r
def lin(a): a=a/255.; return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def srgb(a): return np.clip(np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,None)**(1/2.4)-.055)*255+.5,0,255).astype(np.uint8)
C=[];N=[];M=[]
for i,c in enumerate(L):
    for id in c:
        try: t=get(id)
        except Exception as e: print(id,e); t=None
        if t: break
    print(i,id if t else 'MISSING',flush=True)
    d,n,r=[x.convert('RGB').resize((1024,1024),Image.LANCZOS) for x in (t[0],t[1])]+[t[2].convert('L').resize((1024,1024),Image.LANCZOS)] if t else 1/0
    C.append(np.asarray(d)); q=np.asarray(n); N.append(np.dstack([q[...,0],q[...,1],np.asarray(r)])); M.append(lin(C[-1].astype(float)).reshape(-1,3).mean(0))
# layer 7 of the normal array : tileable water waves from a directional spectrum
rng=np.random.default_rng(3); n=1024; k=np.fft.fftfreq(n)*n; kx,ky=np.meshgrid(k,k); kk=np.hypot(kx,ky)+1e-9; S=np.exp(-(3.0/kk)**2)*kk**-3.1*(0.25+0.75*np.clip((kx*.8+ky*.6)/kk,0,1)**2); S[kk>300]=0
h=np.fft.ifft2(np.sqrt(S)*np.exp(2j*np.pi*rng.random((n,n)))).real; gx=(np.roll(h,-1,1)-np.roll(h,1,1)); gy=-(np.roll(h,-1,0)-np.roll(h,1,0)); s=np.hypot(gx,gy).std()*3.2; nx=np.clip(gx/s,-1,1); ny=np.clip(gy/s,-1,1)
N[7]=np.dstack([(nx*.5+.5)*255,(ny*.5+.5)*255,np.full((n,n),20)]).astype(np.uint8)
def dump(p,A,s):
    with open(p,'wb') as f:
        for a in A:
            x=a.astype(np.float64); x=lin(x) if s else x
            while True:
                b=srgb(x) if s else np.clip(x+.5,0,255).astype(np.uint8); f.write(np.dstack([b,np.full(b.shape[:2],255,np.uint8)]).tobytes())
                if len(x)==1: break
                x=(x[::2,::2]+x[1::2,::2]+x[::2,1::2]+x[1::2,1::2])/4
dump(O+'/detail_c.bin',C,True); dump(O+'/detail_n.bin',N,False); np.array([[*m,1] for m in M],np.float32).tofile(O+'/detail_mean.bin'); print(np.round(M,3))
