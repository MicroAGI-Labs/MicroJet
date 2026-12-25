import sys; sys.path.insert(0,'pipeline'); from bake import *
S='/private/tmp/claude-501/s/881873329659/scratchpad/'
from pyproj import Transformer; T=Transformer.from_crs(4326,2056,always_xy=True)
def strip(name,a,b,width=100,res=.5,extra=150,k=1900,kinds='img01',ends=None):
    a=np.array(a,float); b=np.array(b,float); L=np.linalg.norm(b-a); d=(b-a)/L; n=np.array([-d[1],d[0]]); w=int((L+2*extra)/res); h=int(width/res); X=np.arange(w)*res-extra; Y=width/2-np.arange(h)*res
    E=a[0]+X[None]*d[0]+Y[:,None]*n[0]; N=a[1]+X[None]*d[1]+Y[:,None]*n[1]; out=np.zeros((h,w,3),np.uint8)
    for e in range(int(E.min()//1000),int(E.max()//1000)+1):
        for q in range(int(N.min()//1000),int(N.max()//1000)+1):
            for kd,px in ((kinds,10000),('img08',1250),('img2',500)):
                if (e,q) in have()[kd]: break
            else: continue
            im=km_img(kd,e,q,px); s=px/1000; m=(E//1000==e)&(N//1000==q); x=((E[m]-e*1000)*s).astype(int); y=((q*1000+1000-N[m])*s).astype(int); out[m]=im[np.clip(y,0,px-1),np.clip(x,0,px-1)]
    if ends: out=np.hstack([out[:,:int(ends/res)],out[:,-int(ends/res):]])
    w=out.shape[1]; rows=[out[:,i*k:(i+1)*k] for i in range(int(np.ceil(w/k)))]; rows=[np.pad(r,((0,6),(0,k-r.shape[1]),(0,0))) for r in rows]; cv2.imwrite(S+name+'.png',np.vstack(rows)[:,:,::-1]); print(name,'a',a.round(2),'b',b.round(2),'L',round(L,1),'px',w)
if __name__=='__main__':
    R=[('z16',(8.53595,47.475601),(8.55673,47.4454)),('z14',(8.53473,47.483101),(8.56446,47.4613)),('z10',(8.537469863891602,47.458900451660156),(8.570449829101562,47.456600189208984)),('sir',(7.314575,46.216698),(7.339386,46.221981))]
    ims=[]
    for n,a,b in R: strip(n,T.transform(*a),T.transform(*b),width=80,ends=475)
    ims=[cv2.imread(S+n+'.png') for n,_,_ in R]; cv2.imwrite(S+'rw.png',np.vstack(ims))
