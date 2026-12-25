"""Download swisstopo open data (swissALTI3D 2 m, SWISSIMAGE 2 m) in bulk + 0.1 m originals at airports."""
import asyncio, aiohttp, re, sys, os, json, urllib.request
sys.path.insert(0,os.path.dirname(__file__)); from common import *
S='https://ogd.swisstopo.admin.ch/services/swiseld/services/assets/%s/search?format=image/tiff;%%20application=geotiff;%%20profile=cloud-optimized&resolution=%s&srid=2056&state=current&csv=true'
def urls(col,res):
    f=os.path.join(RAW,f'{col}_{res}.csv')
    if not os.path.exists(f):
        h=json.load(urllib.request.urlopen(S%(col,res)))['href']; open(f,'wb').write(urllib.request.urlopen(h).read())
    d={}
    for u in open(f).read().split():
        m=re.search(r'_(\d{4})_(\d{4})-(\d{4})',u)
        if not m: m2=re.search(r'_(\d{4})[-\d]*_(\d{4})-(\d{4})_',u); m=m2
        if not m: continue
        k=(int(m[2]),int(m[3]))
        if k not in d or m[1]>d[k][0]: d[k]=(m[1],u)
    return {k:v[1] for k,v in d.items()}
async def worker(q,s,st):
    while True:
        try: u,p=q.get_nowait()
        except asyncio.QueueEmpty: return
        for a in range(5):
            try:
                async with s.get(u) as r:
                    if r.status==404: break
                    r.raise_for_status(); b=await r.read()
                open(p+'.t','wb').write(b); os.replace(p+'.t',p); st[0]+=1; st[1]+=len(b)
                if st[0]%2000==0: print(st[0],round(st[1]/1e9,1),'GB',flush=True)
                break
            except Exception as e: await asyncio.sleep(1+2*a); err=e
        else: print('FAIL',u,err,flush=True)
async def main():
    os.makedirs(RAW,exist_ok=True); q=asyncio.Queue()
    for col,res,sub,flt in [('ch.swisstopo.swissimage-dop10','0.1','img01',lambda e,n:in_airport(e+.5,n+.5)),
                            ('ch.swisstopo.swissimage-dop10','2.0','img2',None),('ch.swisstopo.swissalti3d','2.0','dtm2',None)]:
        d=urls(col,res); os.makedirs(os.path.join(RAW,sub),exist_ok=True); n=0
        for (e,nn),u in sorted(d.items()):
            if flt and not flt(e,nn): continue
            p=os.path.join(RAW,sub,f'{e}-{nn}.tif')
            if not os.path.exists(p): q.put_nowait((u,p)); n+=1
        print(sub,len(d),'to get',n,flush=True)
    urls('ch.swisstopo.swisssurface3d-raster','0.5'); st=[0,0]
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=40),timeout=aiohttp.ClientTimeout(total=600)) as s:
        await asyncio.gather(*[worker(q,s,st) for _ in range(40)])
    print('DONE',st,flush=True)
asyncio.run(main())
