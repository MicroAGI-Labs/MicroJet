"""Brings the merged working copy of the flight models (build/fx/m) back into the project:  .venv/bin/python tools/fx_copy.py [write]
Without 'write' it only lists. Copies what changed since the copies were made (tools/fx_make.sh), deletes what was removed there; a file that also changed in the project is merged with 'git merge-file' and reported if that does not work."""
import hashlib,os,shutil,subprocess,sys,tempfile
C='build/fx/m'; W=len(sys.argv)>1 and sys.argv[1]=='write'
def git(*a,b=False): return subprocess.run(['git','-C',C,*a],capture_output=True,text=not b).stdout
base=git('rev-list','--max-parents=0','HEAD').split()[-1]; n=dict(copied=0,same=0,deleted=0,merged=0); bad=[]
def blob(d): return hashlib.sha1(b'blob %d\0'%len(d)+d).hexdigest()
old={}
for l in git('ls-tree','-r',base).splitlines():
    m,f=l.split('\t',1); mode,t,h=m.split(); old[f]=(mode,h)
for l in git('diff','--no-renames','--name-status',base,'HEAD').splitlines():
    s,f=l.split('\t',1); q=os.path.join(C,f)
    if f=='.gitignore' or os.path.islink(q): continue
    have=open(f,'rb').read() if os.path.isfile(f) else None
    if s=='D':
        if have is not None: n['deleted']+=1; print('delete',f); W and os.remove(f)
        continue
    new=open(q,'rb').read()
    if have==new: n['same']+=1; continue
    if have is not None and f in old and blob(have)!=old[f][1]:
        with tempfile.TemporaryDirectory() as t:
            a,b,c=(os.path.join(t,x) for x in 'abc'); open(a,'wb').write(have); open(b,'wb').write(git('show',base+':'+f,b=True)); open(c,'wb').write(new)
            r=subprocess.run(['git','merge-file','-p',a,b,c],capture_output=True)
            if r.returncode: bad.append(f); continue
            new=r.stdout; n['merged']+=1; print('merge',f)
            if new==have: continue
    elif have is not None and f not in old: bad.append(f+' (new on both sides)'); continue
    n['copied']+=1
    if W: os.makedirs(os.path.dirname(f) or '.',exist_ok=True); open(f,'wb').write(new); os.chmod(f,os.stat(q).st_mode&0o777)
print(n); print('BY HAND:',bad) if bad else None
