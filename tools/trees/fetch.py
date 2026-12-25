"""Fetch Poly Haven CC0 tree models (glTF 2k + separate alpha maps) into data/raw/tree/<id>/. Data only; nothing is executed."""
import sys,os,json,urllib.request,hashlib,concurrent.futures as cf
UA={'User-Agent':'texture-fetch/1.0'};ROOT=os.path.abspath(sys.argv[1]);IDS=sys.argv[2:]
def get(u):return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120)
def dl(job):
    u,p,size,md5=job
    if not u.startswith('https://dl.polyhaven.org/'):raise SystemExit('unexpected host '+u)
    if os.path.exists(p) and os.path.getsize(p)==size:return p,'cached'
    os.makedirs(os.path.dirname(p),exist_ok=True);h=hashlib.md5()
    with get(u) as r,open(p+'.part','wb') as f:
        while b:=r.read(1<<20):f.write(b);h.update(b)
    if md5 and h.hexdigest()!=md5:raise SystemExit('md5 mismatch '+p)
    os.replace(p+'.part',p);return p,size
jobs=[]
for i in IDS:
    d=json.load(get('https://api.polyhaven.com/files/'+i));base=os.path.join(ROOT,i)
    def safe(rel):
        q=os.path.normpath(os.path.join(base,rel))
        if not q.startswith(base+os.sep):raise SystemExit('bad path '+rel)
        return q
    g=d['gltf']['2k']['gltf'];jobs.append((g['url'],safe(i+'.gltf'),g['size'],g['md5']))
    for rel,v in g['include'].items():jobs.append((v['url'],safe(rel),v['size'],v['md5']))
    for k in d:
        if k.lower().endswith('alpha') and '2k' in d[k]:
            v=d[k]['2k']['png'];jobs.append((v['url'],safe('textures/'+k.lower()+'.png'),v['size'],v['md5']))
print(len(jobs),'files',sum(j[2] for j in jobs)/1e6,'MB',flush=True)
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(dl,jobs):print(*r,flush=True)
