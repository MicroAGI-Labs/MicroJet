"""Bake data/world/tex/trees_c.bin, trees_n.bin, trees.json.   python -I bake.py <data/raw/tree> <out dir> [SS]"""
import sys,os,json,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from species import *
TH=.42;NM=6
def down(a):return (a[:,0::2,0::2]+a[:,1::2,0::2]+a[:,0::2,1::2]+a[:,1::2,1::2])*.25
def dilate(x,w):
    """push-pull fill per frame: x (n,h,w,c) valid where w>0 -> every texel gets the colour of the nearest foliage (pyramid)"""
    X=[x*w[...,None]];Wt=[w]
    while min(X[-1].shape[1:3])>1:X.append(down(X[-1]));Wt.append(down(Wt[-1][...,None])[...,0])
    f=X[-1]/np.maximum(Wt[-1],1e-9)[...,None] # coarsest level: frame average
    for l in range(len(X)-2,-1,-1):
        u=f.repeat(2,1).repeat(2,2);h,wd=u.shape[1:3];p=np.pad(u,((0,0),(1,1),(1,1),(0,0)),'edge');u=(p[:,1:-1,1:-1]*4+(p[:,:-2,1:-1]+p[:,2:,1:-1]+p[:,1:-1,:-2]+p[:,1:-1,2:])*2+p[:,:-2,:-2]+p[:,:-2,2:]+p[:,2:,:-2]+p[:,2:,2:])/16
        k=np.clip(Wt[l]*(16 if l else 1e6),0,1)[...,None];f=np.where(Wt[l][...,None]>1e-7,X[l]/np.maximum(Wt[l],1e-9)[...,None],0)*k+u*(1-k)
    return f
def cover(a,t):
    """per-frame threshold t* with frac(alpha > t*) == t; alpha is then remapped piecewise-linearly 0->0, t*->TH, 1->1 (keeps solid crowns solid, unlike a plain gain)"""
    n=a.shape[0];g=np.ones(n,np.float32);s=np.sort(a.reshape(n,-1),1);N=s.shape[1]
    for i in range(n):k=min(max(int(round(t[i]*N)),1),N-1);g[i]=(s[i,N-k]+s[i,N-k-1])*.5
    return np.clip(g,.02,.97)
def remap(a,t):t=t[:,None,None];return np.clip(np.where(a<=t,a*TH/t,TH+(a-t)*(1-TH)/(1-t)),0,1)
def q8(x):return np.clip(np.round(x*255),0,255).astype(np.uint8)
def tile(a):n,h,w,c=a.shape;return a.reshape(2,NF,h,w,c).transpose(0,2,1,3,4).reshape(2*h,NF*w,c) # rows of frames -> 4096x1024 layer
if __name__=='__main__':
    root,out=sys.argv[1:3];ss=int(sys.argv[3]) if len(sys.argv)>3 else 8;g=GPU(root,ss);os.makedirs(out,exist_ok=True);meta=[];fc=open(os.path.join(out,'trees_c.bin.part'),'wb');fn=open(os.path.join(out,'trees_n.bin.part'),'wb')
    for li,(nm,fun) in enumerate(ORDER):
        t0=time.time();s=finish(g,fun(g));g.ao_maps(s['parts'],s['R'],s['H']/2);A=np.zeros((32,FH,FW,4),np.float32);B=A.copy();L=np.zeros((32,FH,FW),np.float32)
        for row,(y0,y1) in ((0,(0,s['H'])),(1,(s['y0'],s['y1']))):
            for k in range(NF):A[row*NF+k],B[row*NF+k],L[row*NF+k]=g.frame(s['parts'],k,row,s['W'],y0,y1,s['cc'],s['cr'],s['R'],.007)
        a=A[...,3];w=a*np.clip(L*1.6-.6,0,1);mean=(A[...,:3]*w[...,None]).sum((0,1,2))/w.sum();gain=s['target']/mean;A[...,:3]*=1+(gain-1).astype(np.float32)*L[...,None] # foliage mean -> target albedo; bark untouched
        ao=B[...,3];p0,p1=np.percentile(ao[a>TH][::7],[4,96]);B[...,3]=np.where(a>0,.25+.75*np.clip((ao-p0)/(p1-p0),0,1)**.9,0)
        cv=a.mean((1,2));ct=(a>TH).mean((1,2));border=[float(a[:,:,0].max()),float(a[:,:,-1].max()),float(a[:16,0].max()),float(a[16:,0].max()),float(a[16:,-1].max())]
        rgb=dilate(A[...,:3],a);nr=dilate(B[...,:3],a);nr/=np.maximum(np.linalg.norm(nr,axis=-1,keepdims=True),1e-5);oc=dilate(B[...,3:],a);raw=a.copy();tk=a*np.clip(1-L*1.5,0,1);tk[:,:int(FH*.45)]=0 # bark below the crown: kept visible in coarse mips
        for m in range(NM):
            if m:
                wt=raw+1e-5;d=down(wt[...,None]);rgb=down(rgb*wt[...,None])/d;nr=down(nr*wt[...,None])/d;oc=down(oc*wt[...,None])/d;raw=down(raw[...,None])[...,0];tk=down(tk[...,None])[...,0]
                q=np.pad(tk,((0,0),(0,0),(1,1)));keep=(tk>.09)&(tk>=q[:,:,:-2])&(tk>q[:,:,2:])&(raw<.75) # thin stems: the strongest texel of each row survives the alpha test
                gg=cover(np.where(keep,0,raw),np.maximum(ct-keep.mean((1,2)),.02));al=np.where(keep,np.maximum(raw,.66),remap(raw,gg))
                e=np.where(raw>2e-3,1.,0.);rg,nn,o2=(dilate(z,e*raw+1e-9*0) for z in (rgb,nr,oc)) # texels without foliage take the surrounding foliage colour
            else:al,rg,nn,o2=raw,rgb,nr,oc
            nn=nn/np.maximum(np.linalg.norm(nn,axis=-1,keepdims=True),1e-5);C=tile(np.concatenate([q8(l2s(rg)),q8(al)[...,None]],-1));N=tile(np.concatenate([q8(nn*.5+.5),q8(o2)],-1));assert C.shape==(1024>>m,4096>>m,4);fc.write(C.tobytes());fn.write(N.tobytes())
        meta.append({'name':nm,'layer':li,'source':'Poly Haven (CC0): '+s['source'],'kind':s['kind'],'half_width_over_height':round(s['W']/s['H'],5),'row1_v_base':round(-s['y0']/(s['y1']-s['y0']),5),'row1_v_span_over_height':round((s['y1']-s['y0'])/s['H'],5),'natural_height_m':s['natural'],'mean_foliage_albedo_linear':[round(float(x),4) for x in s['target']],'mean_coverage':[round(float(cv[:16].mean()),3),round(float(cv[16:].mean()),3)]})
        print(nm,meta[-1],'gain',np.round(gain,2),'ao',round(float(p0),2),round(float(p1),2),'cov/thr',np.round(cv[[0,16]],3),np.round(ct[[0,16]],3),'cov spread',np.round(np.ptp(cv[:16])/cv[:16].mean(),3),'border alpha L R top0 top1 bot1',np.round(border,2),'%.1fs'%(time.time()-t0),flush=True)
    fc.close();fn.close();[os.replace(os.path.join(out,f+'.part'),os.path.join(out,f)) for f in ('trees_c.bin','trees_n.bin')]
    json.dump({'format':{'layers':8,'width':4096,'height':1024,'frames':16,'frame_width':256,'frame_height':512,'rows':['elevation 0 deg','camera looking down 40 deg'],'mips':6,'order':'layer0 mip0..mip5, layer1 mip0..mip5, ...','alpha_threshold':TH,
        'trees_c':'RGBA8: sRGB base colour, coverage','trees_n':'RGBA8: normal*0.5+0.5 (x frame right, y world up, z horizontal toward viewer), ambient occlusion',
        'frame_index':'round(fract(atan2(v.y,v.x)/2pi)*16) mod 16, v = camera->tree in tree space, right = (v.y,-v.x,0)','row0':'orthographic, frame spans x in [-W,W], z in [0,H], image bottom = trunk base',
        'row1':'same x span; image up axis u = v_h*sin40 + z*cos40 (orthographic). row1_v_base = height of the trunk base above the frame BOTTOM as a fraction of the frame height (texture v from the top = 1-row1_v_base); row1_v_span_over_height = frame vertical extent measured along u, divided by tree height H',
        'note':'row 0 has the trunk at its bottom edge, directly above row 1: clamp v half a (mip) texel inside the row'},'species':meta},open(os.path.join(out,'trees.json'),'w'),indent=1)
