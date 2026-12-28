"""After tools/fx_merge.sh: is every change of every branch really in the merged copy?  .venv/bin/python tools/fx_check.py <copy> <base> <branch...>
Each changed place (words, with some context on both sides) of a branch must appear word for word; prints those that do not (another branch changed the same place, or the merge went wrong): look at each."""
import sys,re,subprocess,difflib
W,base,*B=sys.argv[1:]
def sh(*a): return subprocess.run(['git','-C',W,*a],capture_output=True,text=True).stdout
def tok(s): return re.findall(r'\d+\.\d+|\.\d+|\w+|[^\w\s]',s)
SKIP=re.compile(r'aircraft/[ab][^/]*/(aircraft|fdm|package|damage|effects|ground|checklists)|aircraft/[ab]\d[^/]*/fdm/(?!tools|fdm.json).*|\.xml$|takeoff.json|engines/|published.json|lattice|\.glb')
for b in B:
    for f in sh('diff','--name-only',base,b).split('\n'):
        if not f or (SKIP.search(f) and 'a350-900/fdm/fdm.json' not in f): continue
        old,new=sh('show',f'{base}:{f}'),sh('show',f'{b}:{f}')
        try: cur=' '.join(tok(open(f'{W}/{f}').read()))
        except FileNotFoundError: print(b,f,'MISSING'); continue
        A,N=old.splitlines(),new.splitlines()
        for op,i,j,k,l in difflib.SequenceMatcher(None,A,N,autojunk=False).get_opcodes():
            if op=='equal': continue
            x,y=tok('\n'.join(A[i:j])),tok('\n'.join(N[k:l]))
            if ' '.join(y) in cur: continue
            for o,p,q,r,s in difflib.SequenceMatcher(None,x,y,autojunk=False).get_opcodes():
                if o=='equal': continue
                c=' '.join(y[max(0,r-4):s+4])
                if c not in cur: print(f'{b} {f}:{k+1}  {" ".join(x[max(0,p-4):q+4])[:260]}\n        => {c[:420]}')
