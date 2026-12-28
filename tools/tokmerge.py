"""Merges a file with git conflicts word by word (the lines of this project are long: two changes in one line are rarely a contradiction).
   .venv/bin/python tools/tokmerge.py <working copy> <file> [ours|theirs]     writes the merged file; prints what both sides changed at the same place (then the named side wins, default: stop)"""
import sys,re,subprocess,difflib
W,F=sys.argv[1:3]; win=sys.argv[3] if len(sys.argv)>3 else None
def show(n): return subprocess.run(['git','-C',W,'show',f':{n}:{F}'],capture_output=True,text=True,check=True).stdout
def lines(s): return s.splitlines(True)
def tok(s): return re.findall(r'\d+\.\d+|\.\d+|\w+|\s+|[^\w\s]',s)
base,a,b=show(1),show(2),show(3); clash=[]
def edits(x,y,junk=None): return [(i,j,y[k:l]) for op,i,j,k,l in difflib.SequenceMatcher(None,x,y,autojunk=False).get_opcodes() if op!='equal']
def merge(x,ea,eb,deep):
    out=[]; p=0; ea=[(*e,'a') for e in ea]; eb=[(*e,'b') for e in eb]; L=sorted(ea+eb,key=lambda e:(e[0],e[1])); k=0
    while k<len(L):
        g=[L[k]]; hi=L[k][1]; k+=1
        while k<len(L) and (L[k][0]<hi or (L[k][0]==g[-1][0])): g.append(L[k]); hi=max(hi,L[k][1]); k+=1
        lo=g[0][0]; out+=x[p:lo]; p=hi
        def side(s):
            r=[]; q=lo
            for i,j,y,t in g:
                if t==s: r+=x[q:i]+list(y); q=j
            return r+x[q:hi]
        A,B=side('a'),side('b'); O=x[lo:hi]
        if A==B or B==O: out+=A
        elif A==O: out+=B
        elif deep: tx,ta,tb=(tok(''.join(z)) for z in (O,A,B)); out+=merge(tx,edits(tx,ta),edits(tx,tb),False)
        elif not O: out+=A+B; clash.append(('both added',''.join(A),''.join(B)))
        else: clash.append(('contradiction',''.join(O),''.join(A),''.join(B))); out+=A if win!='theirs' else B
    return out+x[p:]
r=''.join(merge(lines(base),edits(lines(base),lines(a)),edits(lines(base),lines(b)),True))
for c in clash: print('  '+c[0]+': '+' || '.join(z[:200].replace('\n','\\n') for z in c[1:]))
if any(c[0]=='contradiction' for c in clash) and not win: print('not written'); sys.exit(1)
open(f'{W}/{F}','w').write(r); print('merged',F)
