"""Range-read COG overviews: SWISSIMAGE at 0.8/0.4 m, swissSURFACE3D at 2 m."""
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); from common import *; import importlib.util, re
from concurrent.futures import ProcessPoolExecutor, as_completed
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MERGE_CONSECUTIVE_RANGES='YES',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_MAX_RETRY='5',GDAL_HTTP_RETRY_DELAY='1',GDAL_INGESTED_BYTES_AT_OPEN='65536',GDAL_HTTP_VERSION='2')
def lst(col,res):
    d={}
    for u in open(os.path.join(RAW,f'{col}_{res}.csv')).read().split():
        m=re.search(r'_(\d{4})_(\d{4})-(\d{4})',u)
        if not m: continue
        k=(int(m[2]),int(m[3]))
        if k not in d or m[1]>d[k][0]: d[k]=(m[1],u)
    return {k:v[1] for k,v in d.items()}
def job(a):
    kind,u,p,n=a
    import rasterio, numpy as np
    from PIL import Image
    for t in range(4):
        try:
            with rasterio.open('/vsicurl/'+u) as d:
                if kind=='img':
                    im=d.read([1,2,3],out_shape=(3,n,n)); Image.fromarray(im.transpose(1,2,0)).save(p+'.t',format='JPEG',quality=94,subsampling=0)
                else:
                    z=d.read(1,out_shape=(n,n)).astype(np.float32); np.save(p+'.t.npy',np.clip(np.where(z<-100,np.nan,z),-100,5000).astype(np.float16) if 0 else z); os.replace(p+'.t.npy',p+'.t')
            os.replace(p+'.t',p); return 1
        except Exception as e: err=e
    print('FAIL',u,err,flush=True); return 0
if __name__=='__main__':
    jobs=[]
    im=lst('ch.swisstopo.swissimage-dop10','0.1'); ds=lst('ch.swisstopo.swisssurface3d-raster','0.5')
    os.makedirs(RAW+'/img08',exist_ok=True); os.makedirs(RAW+'/dsm2',exist_ok=True)
    for (e,n),u in im.items():
        f=in_fine(e+.5,n+.5)
        if f or in_corridor(e+.5,n+.5): jobs.append((0 if f else 1,('img',u,f'{RAW}/img08/{e}-{n}.jpg',2500 if f else 1250)))
    for (e,n),u in ds.items(): jobs.append((1 if in_corridor(e+.5,n+.5) else 2,('dsm',u,f'{RAW}/dsm2/{e}-{n}.npy',500)))
    jobs=[j for _,j in sorted(jobs,key=lambda j:j[0]) if not os.path.exists(j[2])]
    print(len(jobs),'jobs',flush=True); ok=0
    with ProcessPoolExecutor(64) as ex:
        for i,r in enumerate(ex.map(job,jobs,chunksize=8)):
            ok+=r
            if i%2000==0: print(i,ok,flush=True)
    print('DONE',ok,len(jobs),flush=True)
