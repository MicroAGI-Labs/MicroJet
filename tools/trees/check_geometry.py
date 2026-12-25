"""Independent contract check: project the species' mesh points with v=(cos t,sin t), right=(v.y,-v.x) and correlate with the baked alpha.  python -I check_geometry.py <data/raw/tree> <tex dir>"""
import sys,os,json,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from species import *
g=GPU(sys.argv[1],1);J=json.load(open(sys.argv[2]+'/trees.json'));M=np.memmap(sys.argv[2]+'/trees_c.bin',np.uint8,'r');LS=sum((1024>>m)*(4096>>m)*4 for m in range(6))
def corr(a,b):a=a-a.mean();b=b-b.mean();return float((a*b).sum()/math.sqrt((a*a).sum()*(b*b).sum()))
for l,(nm,f) in enumerate(ORDER):
    s=f(g);P=np.concatenate([p for p,k in g.points(s['parts'],397)]);P=P[P[:,2]>=0];H=finish(g,s)['H'];j=J['species'][l];W=j['half_width_over_height']*H;A=np.asarray(M[l*LS:l*LS+4096*1024*4]).reshape(1024,4096,4)[...,3]/255.;res=[]
    for row in (0,1):
        def sil(k,mir=1,vb=None):
            t=2*math.pi*k/16;v=np.array([math.cos(t),math.sin(t)]);x=mir*(P[:,0]*v[1]-P[:,1]*v[0]);y=P[:,2]/H if row==0 else ((P[:,:2]@v)*math.sin(math.radians(40))+P[:,2]*math.cos(math.radians(40)))/(j['row1_v_span_over_height']*H)+j['row1_v_base']
            h,_,_=np.histogram2d(1-y,x/W*.5+.5,bins=(64,32),range=((0,1),(0,1)));return np.minimum(h/max(np.percentile(h[h>0],40),1),1.)
        for k in (0,3,6,13):
            a=A[row*512:(row+1)*512,k*256:(k+1)*256].reshape(64,8,32,8).mean((1,3));c=[corr(a,sil(q)) for q in range(16)];res.append((int(np.argmax(c))==k,round(c[k],3),round(corr(a,sil(k,-1)),3)))
    print(nm,'best frame correct:',all(r[0] for r in res),'corr right',min(r[1] for r in res),'vs mirrored',max(r[2] for r in res))
