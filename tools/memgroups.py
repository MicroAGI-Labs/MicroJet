#!/usr/bin/env python3
# Groups the regions listed by vmmap (logs/mem_vmmap.txt, made by tools/mem.sh) by kind and size.
import re,collections,sys
U={'K':1/1024,'M':1,'G':1024};G=collections.defaultdict(collections.Counter)
for l in open(sys.argv[1] if len(sys.argv)>1 else 'logs/mem_vmmap.txt'):
    m=re.search(r'^(.*?)\s+(?:[0-9a-f]+-[0-9a-f]+|unmapped-unmapped)\s+\[\s*([\d.]+)([KMG])\s+([\d.]+)([KMG])\s+([\d.]+)([KMG])\s+([\d.]+)([KMG])\]',l)
    if m:G[m[1].strip()][round(float(m[6])*U[m[7]]+float(m[8])*U[m[9]],1)]+=1
for n,c in sorted(G.items(),key=lambda x:-sum(k*v for k,v in x[1].items())):
    t=sum(k*v for k,v in c.items())
    if t>5:print(f'{n}: {t:.0f} MB in {sum(c.values())}:',' '.join(f'{v}x{k}' for k,v in sorted(c.items(),key=lambda x:-x[0]*x[1])[:16]))
