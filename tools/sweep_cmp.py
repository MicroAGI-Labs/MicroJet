"""What a change of the flight models did: compares two folders with results of 'fdm_test --sweep' (one file per type, made by tools/sweep_all.sh).
   .venv/bin/python tools/sweep_cmp.py <before> <after> [type,type|all] [group,group|all] [smallest change in %, default 3]
Lines are matched by group, quantity and condition; numbers inside the condition (weights, speeds) may differ. One line per quantity: how many conditions changed, the largest change with both values."""
import sys,re,os,collections
A,B=sys.argv[1:3]; T=sys.argv[3] if len(sys.argv)>3 else 'all'; G=sys.argv[4] if len(sys.argv)>4 else 'all'; lim=float(sys.argv[5]) if len(sys.argv)>5 else 3
def load(f):
    D=collections.OrderedDict(); n=collections.Counter()
    for l in open(f,errors='replace'):
        p=l.rstrip('\n').split('|')
        if len(p)!=5: continue
        k=(p[0],p[1],re.sub(r'\([^)]*\)','',re.sub(r'\d+(\.\d+)? ?(kt|ft/min|ft|t|m|deg)\b','#',p[2])).strip()); n[k]+=1
        try: v=float(p[3])
        except ValueError: v=float('nan')
        D[k+(n[k],)]=(v,p[4],p[2])
    return D
types=[f[:-4] for f in sorted(os.listdir(B)) if f.endswith('.txt') and os.path.exists(f'{A}/{f}')] if T=='all' else T.split(',')
for t in types:
    a,b=load(f'{A}/{t}.txt'),load(f'{B}/{t}.txt'); S=collections.OrderedDict(); lost=[k for k in a if k not in b]; new=[k for k in b if k not in a]
    for k in b:
        if k not in a or (G!='all' and k[0] not in G.split(',')): continue
        x,y=a[k][0],b[k][0]; q=S.setdefault(k[:2],[0,0,None]); q[1]+=1
        if x!=x and y!=y: continue
        d=100 if (x!=x)!=(y!=y) else 100*abs(y-x)/max(abs(x),abs(y),1e-9); small={'deg':.15,'kt':.6,'s':.15,'-':.004,'%':.15,'of full':.02}.get(b[k][1],0)
        if d>=lim and not abs(y-x)<small: q[0]+=1; q[2]=max(q[2] or (0,),(d,x,y,b[k][1],b[k][2]),key=lambda z:z[0])
    print(f'\n== {t}: {len(b)} lines, {len(lost)} gone, {len(new)} new')
    for (g,q),(n,m,w) in S.items():
        if n: print(f'  {g:8s} {q[:58]:58s} {n:3d}/{m:<3d} {w[1]:9.4g} -> {w[2]:9.4g} {w[3]:8s} {w[4][:80]}')
