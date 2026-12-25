"""Checks + contact sheets made only from trees_c.bin / trees_n.bin / trees.json.   python -I verify.py <tex dir> <preview dir>"""
import sys,os,json,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np;from PIL import Image
from treelib import s2l,l2s,light,tonemap,skybg
T,O=sys.argv[1:3];J=json.load(open(T+'/trees.json'));SP=J['species'];TH=.42
mc=np.memmap(T+'/trees_c.bin',np.uint8,'r');mn=np.memmap(T+'/trees_n.bin',np.uint8,'r');SZ=[(1024>>m)*(4096>>m)*4 for m in range(6)];LS=sum(SZ);assert len(mc)==len(mn)==8*LS,'size'
def lay(M,l,m):o=l*LS+sum(SZ[:m]);return np.asarray(M[o:o+SZ[m]]).reshape(1024>>m,4096>>m,4).astype(np.float32)/255
def fr(l,m,row,k):
    h,w=512>>m,256>>m;s=np.s_[row*h:(row+1)*h,k*w:(k+1)*w];c=lay(mc,l,m)[s];n=lay(mn,l,m)[s];return np.concatenate([s2l(c[...,:3]),c[...,3:]],-1),n[...,:3]*2-1,n[...,3]
def aspect(l,row):s=SP[l];return 2*s['half_width_over_height']/(s['row1_v_span_over_height'] if row else 1)
def save(n,im):Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).save(os.path.join(O,n));print('wrote',n,im.shape)
def rs(a,w,h,f=Image.BICUBIC):return np.stack([np.asarray(Image.fromarray(a[...,i]).resize((w,h),f)) for i in range(a.shape[-1])],-1)
def shade(c,n,o,bg):return light(c,n,o,bg=bg)
def pad(L,ax,v=0):
    m=max(a.shape[1-ax] for a in L);return np.concatenate([np.pad(a,((0,m-a.shape[0]),(0,0),(0,0)) if ax==1 else ((0,0),(0,m-a.shape[1]),(0,0)),constant_values=v) for a in L],ax)
def full():
    for tag,ls in (('con',range(4)),('bro',range(4,8))):
        rows=[]
        for l in ls:
            t=[]
            for row in (0,1):
                for k in (2,11):
                    c,n,o=fr(l,0,row,k);x=tonemap(shade(c,n,o,skybg(512,256,0 if row else .05)));t.append(rs(x.astype(np.float32),int(700*aspect(l,row)),700))
            rows.append(np.concatenate(t,1))
        save(f'full_{tag}.png',pad(rows,0))
def small(px,name,scale):
    """trees px pixels tall: 4x4 samples per screen pixel, trilinear mip like the GPU, alpha TEST at 0.42, averaged (what TAA converges to)"""
    rows=[]
    for l in range(8):
        t=[]
        for row in (0,1):
            for k in (0,3,6,9,12,15):
                lod=max(0,math.log2(512/px));m0=min(5,int(lod));m1=min(5,m0+1);f=min(1,lod-m0);w=max(3,int(round(px*aspect(l,row))));S=4;im=None
                a=[rs(np.concatenate([q[0],q[1],q[2][...,None]],-1).astype(np.float32),w*S,px*S,Image.BILINEAR) for q in (fr(l,m0,row,k),fr(l,m1,row,k))];q=a[0]*(1-f)+a[1]*f
                hit=(q[...,3:4]>TH).astype(np.float32);bg=skybg(px*S,w*S,.1 if not row else 1.) if not row else np.broadcast_to(np.float32([.035,.055,.02]),(px*S,w*S,3));x=light(np.concatenate([q[...,:3],hit],-1),q[...,4:7],q[...,7],bg=bg);x=x.reshape(px,S,w,S,3).mean((1,3))
                x=np.concatenate([x,np.broadcast_to(x[:1,:1],(px,2,3))*.0+(x[:,:1] if row==0 else x[:,:1])],1);t.append(tonemap(x))
        rows.append(np.concatenate(t,1).repeat(scale,0).repeat(scale,1))
    save(name,pad(rows,0))
def maps():
    rows=[]
    for l in range(8):
        t=[]
        for row in (0,1):
            c,n,o=fr(l,0,row,5);a=c[...,3:];w=int(420*aspect(l,row));H=420
            for x in (l2s(c[...,:3]*1.),l2s(c[...,:3])*a,np.repeat(a,3,-1),(n*.5+.5)*a,np.repeat(o[...,None],3,-1)*a):t.append(rs(x.astype(np.float32),w,H))
        rows.append(np.concatenate(t,1))
    save('maps_a.png',pad(rows[:4],0));save('maps_b.png',pad(rows[4:],0))
    save('mips.png',np.concatenate([np.concatenate([l2s(fr(l,m,0,5)[0][...,:3]).repeat(1<<m,0).repeat(1<<m,1)*(.35+.65*(fr(l,m,0,5)[0][...,3:]>TH).repeat(1<<m,0).repeat(1<<m,1)) for m in range(6)],1) for l in (0,2,4,6)],0)[:, :])
def strip():
    rows=[]
    for l in range(8):
        for row in (0,1):
            t=[]
            for k in range(16):c,n,o=fr(l,1,row,k);x=tonemap(shade(c,n,o,skybg(256,128,0 if row else .05)));t.append(rs(x.astype(np.float32),int(250*aspect(l,row)),250))
            rows.append(np.concatenate(t,1))
    save('azimuth_con.png',pad(rows[:8],0));save('azimuth_bro.png',pad(rows[8:],0))
def forest(name,row,view,mix,W=1500,H=850,seed=1):
    """painter's composite of thousands of impostors; row 1: 40 deg aerial view; row 0: eye level"""
    rng=np.random.default_rng(seed);im=np.broadcast_to(np.float32([.03,.045,.016]) if row else np.float32([.5,.65,.9]),(H,W,3)).astype(np.float32).copy();cache={};N=[]
    if row:
        ph=view;sp=ph*.24;ys=np.arange(-20,H+ph*1.3,sp*.64)
        for y in ys:
            for x in np.arange(-ph,W+ph,sp):N.append((y+rng.normal(0,sp*.25),x+rng.normal(0,sp*.3),ph*rng.uniform(.72,1.12)))
    else:
        im[int(H*.55):]=np.float32([.06,.10,.03])
        for i in range(900):d=rng.uniform(1,9)**1.0;N.append((H*.55+H*.62/d-0,rng.uniform(-100,W+100),H*1.0/d*rng.uniform(.75,1.1)))
    N.sort(key=lambda t:t[0])
    for y,x,ph in N:
        l=int(rng.choice(len(mix),p=np.array(mix)/sum(mix)));s=SP[l]
        if l==7:ph*=.4
        k=int(rng.integers(16));h=max(3,int(round(ph*(s['row1_v_span_over_height'] if row else 1))));w=max(3,int(round(h*aspect(l,row))));lod=max(0,min(5,round(math.log2(512/h)-.3)));q=(l,lod,k,h//4*4,w//2*2)
        if q not in cache:c,n,o=fr(l,lod,row,k);cache[q]=(rs(np.concatenate([light(c,n,o),c[...,3:]],-1).astype(np.float32),max(q[4],2),max(q[3],4),Image.BILINEAR))
        g=cache[q];h,w=g.shape[:2];y0=int(y-h+(s['row1_v_base']*h if row else 0));x0=int(x-w/2);a0,b0=max(0,-y0),max(0,-x0);a1,b1=min(h,H-y0),min(w,W-x0)
        if a1<=a0 or b1<=b0:continue
        t=g[a0:a1,b0:b1];A=np.clip((t[...,3:]-TH)*4+.5,0,1);tint=np.float32(rng.normal(1,.09))*np.float32([rng.normal(1,.05),1,rng.normal(1,.04)]);R=im[y0+a0:y0+a1,x0+b0:x0+b1];C=t[...,:3]*tint
        if not row:fz=1-math.exp(-(H/ph)*.06);C=C*(1-fz)+np.float32([.5,.65,.9])*fz
        R[:]=R*(1-A)+C*A
    save(name,tonemap(im))
def checks():
    ok=True
    for l in range(8):
        s=SP[l]
        for row in (0,1):
            C0=[fr(l,0,row,k) for k in range(16)];cov=np.array([(c[0][...,3]>TH).mean() for c in C0]);err=0
            for m in range(1,6):err=max(err,max(abs((fr(l,m,row,k)[0][...,3]>TH).mean()-cov[k])/cov[k] for k in range(16)))
            lum=np.array([(tonemap(light(*c))*(c[0][...,3:]>TH)).sum()/3/(c[0][...,3]>TH).sum() for c in C0]);iou=np.array([((C0[k][0][...,3]>TH)&(C0[(k+1)%16][0][...,3]>TH)).sum()/((C0[k][0][...,3]>TH)|(C0[(k+1)%16][0][...,3]>TH)).sum() for k in range(16)])
            alb=np.concatenate([c[0][c[0][...,3]>TH][:,:3] for c in C0]).mean(0);ed=max(max(c[0][:,0,3].max(),c[0][:,-1,3].max(),c[0][0,:,3].max()) for c in C0);nl=np.mean([np.linalg.norm(c[1],axis=-1).mean() for c in C0]);cz=lay(mc,l,0)[row*512:(row+1)*512];tr=cz[...,3]==0;dk=float((cz[...,:3].max(-1)[tr]<.03).mean())
            ao=np.concatenate([c[2][c[0][...,3]>TH] for c in C0]);nn=np.concatenate([c[1][c[0][...,3]>TH] for c in C0]).mean(0);j=np.abs(np.diff(np.r_[lum,lum[0]])).max()/lum.mean()
            print(f"{s['name']:12s} row{row} cov {cov.mean():.3f} (frame spread {np.ptp(cov)/cov.mean():.3f}) mip cov err {err:.4f} | neighbour: IoU min {iou.min():.2f}, lit-luminance jump max {j:.3f} | albedo {np.round(alb,4)} | edge alpha {ed:.2f} | black transparent texels {dk:.4f} | |n| {nl:.2f} mean n {np.round(nn,2)} | ao {np.round(np.percentile(ao,[2,50,98]),2)}")
if __name__=='__main__':
    what=sys.argv[3:] or ['checks','full','small','maps','strip','forest']
    if 'checks' in what:checks()
    if 'full' in what:full()
    if 'small' in what:small(32,'px32.png',4);small(12,'px12.png',8)
    if 'maps' in what:maps()
    if 'strip' in what:strip()
    if 'forest' in what:forest('forest_air.png',1,150,[5,2,1,1,2,4,.6,.8]);forest('forest_air_far.png',1,46,[5,2,1,1,2,4,.6,.8]);forest('forest_ground.png',0,0,[4,2,1,1,1.5,2,1,1.5])
