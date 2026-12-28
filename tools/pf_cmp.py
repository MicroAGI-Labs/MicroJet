# mean step times of several runs side by side: pf_cmp.py <name=file,file…> <name=file,…>   (files written by PROF=1 tools/pad.sh)
# the chip lowers its clock when it has less to do: the middle ratio of all steps to the first column is taken as the clock
import sys,re,statistics
def load(fs):
    T={}
    for f in fs.split(','):
        sec=0
        for l in open(f):
            m=re.match(r'\s*([\d.]+) ms\s+(?:max\s+[\d.]+\s+)?(.*)',l)
            if m: T.setdefault((sec,m[2].strip().replace('sky: haze','haze')),[]).append(float(m[1]))
            if 'all before' in l: sec+=1
    return {k:sum(v)/len(v) for k,v in T.items()}
S=[a.split('=',1) for a in sys.argv[1:]];D=[load(f) for _,f in S]
print(' '*4+'  '.join(f'{n:>7s}' for n,_ in S))
for sec in sorted({k[0] for k in D[0]}):
    K=[k for k in D[0] if k[0]==sec and all(k in d for d in D)]; q=[statistics.median(d[k]/D[0][k] for k in K if D[0][k]>.1) for d in D]
    for k in K:
        r=[d[k]/x for d,x in zip(D,q)]
        if max(r)>=.05: print(f'{sec:2d}  '+'  '.join(f'{x:7.2f}' for x in r)+f'  {k[1]}')
    print('    clock '+' '.join(f'{x:.2f}' for x in q)+'\n')
