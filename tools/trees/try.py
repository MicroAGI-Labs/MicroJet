"""quick look: python try.py <root> <out.png> <SS> name ... ; frames az 0,5 row0 and az 0,5 row1 at true aspect"""
import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from species import *
g=GPU(sys.argv[1],int(sys.argv[3]));rows=[]
for nm in sys.argv[4:]:
    t=time.time();s=finish(g,dict(ORDER)[nm](g));t1=time.time();g.ao_maps(s['parts'],s['R'],s['H']/2);im=[];st=[]
    for r,(y0,y1) in ((0,(0,s['H'])),(1,(s['y0'],s['y1']))):
        for k in (0,5):
            A,B,L=g.frame(s['parts'],k,r,s['W'],y0,y1,s['cc'],s['cr'],s['R'],.008);w=(A[...,3]*L).ravel();st.append((A[...,:3].reshape(-1,3)*w[:,None]).sum(0)/w.sum());ao=B[...,3][A[...,3]>.4];st.append(np.percentile(ao,[2,20,50,80,98]))
            c=tonemap(light(A,B[...,:3],np.clip(B[...,3]*1.9,.15,1),bg=skybg(FH,FW,0 if r else .06)));hh=760;ww=int(round(hh*2*s['W']/(y1-y0)));im.append(np.asarray(Image.fromarray((c*255).astype(np.uint8)).resize((max(ww,8),hh),Image.LANCZOS)))
    print(nm,'H %.2f W %.2f W/H %.3f tris %.1fM build %.1fs render %.1fs'%(s['H'],s['W'],s['W']/s['H'],sum(len(p.prim['I']) for p in s['parts'])/3e6,t1-t,time.time()-t1),'alb',np.round(st[0],4),'ao',np.round(st[1],2),'alb40',np.round(st[4],4),'ao40',np.round(st[5],2),flush=True)
    rows.append(np.concatenate(im,1))
w=max(r.shape[1] for r in rows);Image.fromarray(np.concatenate([np.pad(r,((0,0),(0,w-r.shape[1]),(0,0))) for r in rows],0)).save(sys.argv[2])
