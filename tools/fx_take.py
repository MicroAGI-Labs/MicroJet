"""Brings what changed in the merged working copy build/fx/m since a commit into the project:  .venv/bin/python tools/fx_take.py <commit that the project has> [write]
Only files whose version in the project is exactly that of the commit are replaced; others are merged line by line, and named when that fails. (tools/fx_copy.py compares with the first commit instead.)"""
import os,subprocess,sys,tempfile
C='build/fx/m'; base=sys.argv[1]; W=len(sys.argv)>2 and sys.argv[2]=='write'
def git(*a): return subprocess.run(['git','-C',C,*a],capture_output=True).stdout
n=dict(copied=0,same=0,merged=0,deleted=0); bad=[]
for l in git('diff','--no-renames','--name-status',base,'HEAD').decode().splitlines():
    s,f=l.split('\t',1)
    if f in('.gitignore','.gpu.lock') or os.path.islink(os.path.join(C,f)): continue
    have=open(f,'rb').read() if os.path.isfile(f) else None; old=git('show',base+':'+f) if s!='A' else None
    if s=='D':
        if have is not None and have==old: n['deleted']+=1; print('delete',f); W and os.remove(f)
        elif have is not None: bad.append(f+' (deleted there, changed here)')
        continue
    new=git('show','HEAD:'+f)
    if have==new: n['same']+=1; continue
    if have is not None and have!=old:
        if old is None: bad.append(f+' (new on both sides)'); continue
        with tempfile.TemporaryDirectory() as t:
            p=[os.path.join(t,x) for x in 'abc']
            for q,d in zip(p,(have,old,new)): open(q,'wb').write(d)
            r=subprocess.run(['git','merge-file','-p',*p],capture_output=True)
        if r.returncode: bad.append(f); continue
        new=r.stdout; n['merged']+=1; print('merge',f)
    else: n['copied']+=1
    if W:
        os.makedirs(os.path.dirname(f) or '.',exist_ok=True); m=os.stat(f).st_mode&0o777 if have is not None else os.stat(os.path.join(C,f)).st_mode&0o777
        open(f,'wb').write(new); os.chmod(f,m)
print(n); print('BY HAND:',bad) if bad else None
