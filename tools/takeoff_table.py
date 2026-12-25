"""Joins the output of tools/takeoff_table.sh into <aircraft>/fdm/takeoff.json."""
import glob,json,sys
A,D=sys.argv[1:3]; T={}
for f in glob.glob(D+'/*.txt'):
    for l in open(f):
        p=l.split()
        if len(p)>18 and p[0]=='tofl': T[(int(p[4]),int(float(p[1])),int(float(p[2])),float(p[3]))]=dict(zip(p[5::2],map(float,p[6::2])))
C,H,I,W=(sorted({k[n] for k in T}) for n in range(4)); assert len(T)==len(C)*len(H)*len(I)*len(W),'runs are missing'
g=lambda key,nd:[[[[round(T[c,h,i,w][key],nd) for w in W] for i in I] for h in H] for c in C]
json.dump({'note':'written by tools/takeoff_table.sh: balanced field length (m) after CS-25.107-113, dry, level, no wind; gradient of the second segment with one engine out (%)','alt_ft':H,'isa':I,'mass_t':W,'len':g('len',0),'grad':g('grad',2)},open(A+'/fdm/takeoff.json','w'),separators=(',',':'))
print(len(T),'runs;',A+'/fdm/takeoff.json')
