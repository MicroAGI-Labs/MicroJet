"""Which lamps of the flight deck are lit all the time in a normal flight:  lit.py <type> <ranges file>   (SKY_RANGES=<file> makes a script run write the smallest and largest value of each property)"""
import json,sys
t,f=sys.argv[1:3]; a=json.load(open(f'aircraft/{t}/aircraft.json')); R={}
for l in open(f):
    p=l.split()
    if len(p)>=3:
        try: lo,hi=float(p[1]),float(p[2])
        except ValueError: continue
        o=R.get(p[0]); R[p[0]]=(min(lo,o[0]),max(hi,o[1])) if o else (lo,hi)
D=a.get('property_defaults',{})
def rng(p):
    if isinstance(p,str): v=D.get(p,0); return R.get(p,(v,v)) if not isinstance(v,str) else (0,0)
    if isinstance(p,dict) and 'sum' in p:
        lo=hi=p.get('add',0)
        for n,k in p['sum']:
            x,y=rng(n); lo+=min(x*k,y*k); hi+=max(x*k,y*k)
        return lo,hi
    return 0,0
out=[]
for x in a['animations']:
    if x['type']!='visible' or not x['node'].startswith('Lit_'): continue
    lo,hi=rng(x['prop']); m,M=x.get('min',.5),x.get('max',1e9)
    if lo>=m and hi<=M: out.append((x['node'],x['prop'] if isinstance(x['prop'],str) else '+'.join(q[0] for q in x['prop']['sum'])))
print(t,len(out),'lamps lit all the time'); [print('  ',n,p) for n,p in out]
