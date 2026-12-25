"""Contact sheet of every raw source tree (one azimuth pair, side + 40 deg)."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from treelib import *
root=sys.argv[1];out=sys.argv[2];L=[x.split(':') for x in sys.argv[3:]];g=GPU(root,4);tiles=[]
for a,n in L:
    pr=g.prims(a,n);parts=[Part(p,np.eye(4),target=(p['mean'] if p['kind']=='leaf' else (1,1,1)),var=(1,1,0,1)) for p in pr];P=np.concatenate([p for p,k in g.points(parts)]);H=P[:,2].max();W=np.hypot(P[:,0],P[:,1]).max();LP=np.concatenate([p for p,k in g.points(parts) if k=='leaf']);cc=(LP.max(0)+LP.min(0))/2;cr=(LP.max(0)-LP.min(0))/2
    R=max(H,2*W)*.75;g.ao_maps(parts,R,H/2);W2=max(W,H/2/2);row=[]
    for r,(y0,y1) in ((0,(0,H*1.02)),(1,(-W2*.7,H*.77+W2*.7))):
        for k in (0,4):A,B,_=g.frame(parts,k,r,W2,y0,y1,cc,cr,R,.012);row.append(tonemap(light(A,B[...,:3],B[...,3],bg=skybg(FH,FW))))
    print(a,n,'H %.2f W %.2f'%(H,W),[ (p['name'],p.get('mean')) for p in pr if p['kind']=='leaf'],flush=True);tiles.append(np.concatenate(row,1))
im=np.concatenate(tiles,0) if len(tiles)<4 else np.concatenate([np.concatenate(tiles[i:i+2],1) for i in range(0,len(tiles)//2*2,2)],0)
Image.fromarray((im*255).astype(np.uint8)).save(out)
