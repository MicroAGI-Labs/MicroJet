"""nav.json (airports, runways, ILS, navaids) + light tiles data/world/lights/x_y.bin (runway/approach/PAPI/taxi lights always; street & house lights at night)"""
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); from bake import *; import csv, shapely, pyogrio
W=Transformer.from_crs(4326,2056,always_xy=True); G=Transformer.from_crs(2056,4326,always_xy=True); ft=.3048
DT=np.dtype([('p','<f4',3),('I','<f4'),('d','<f4',3),('cone','<f4'),('col','<u4'),('size','<f4'),('kind','<u4'),('pad','<f4')]); assert DT.itemsize==48
@lru_cache(64)
def dt(e,n): 
    p=f'{RAW}/dtm2/{e}-{n}.tif'; return rd(p)[0].astype(np.float32) if os.path.exists(p) else None
@lru_cache(256)
def mosh(x,y): p=f'{OUT}/mos/{x}_{y}.npz'; return np.load(p)['h'] if os.path.exists(p) else None
def zat(E,N,fine=False):
    E=np.asarray(E,float); N=np.asarray(N,float); z=np.zeros(E.shape); done=np.zeros(E.shape,bool)
    if fine:
        for k in set(zip((E//1000).astype(int).tolist(),(N//1000).astype(int).tolist())):
            a=dt(*k)
            if a is None: continue
            m=(E//1000==k[0])&(N//1000==k[1]); x=np.clip(((E[m]-k[0]*1000)/2).astype(int),0,499); y=np.clip(((k[1]*1000+1000-N[m])/2).astype(int),0,499); z[m]=a[y,x]; done[m]=a[y,x]>0
    T=tsize(7); X=((E-OE)//T).astype(int); Y=((N-ON)//T).astype(int); rest=np.where(~done)[0]
    for k in set(zip(X[rest].tolist(),Y[rest].tolist())):
        h=mosh(*k)
        if h is None: continue
        m=rest[(X[rest]==k[0])&(Y[rest]==k[1])]; u=(E[m]-OE-k[0]*T)/T*256; v=(1-(N[m]-ON-k[1]*T)/T)*256; i=np.clip(u.astype(int),0,255); j=np.clip(v.astype(int),0,255); a=u-i; b=v-j; z[m]=(h[j,i]*(1-a)+h[j,i+1]*a)*(1-b)+(h[j+1,i]*(1-a)+h[j+1,i+1]*a)*b
    return z
ILS={'LSGG':{'04':('110.90','ISW',3.0),'22':('109.90','INE',3.0)},'LSZH':{'14':('108.30','IKL',3.0),'16':('110.50','IZH',3.0),'28':('109.75','IZW',3.3),'34':('110.75','IZS',3.0)},'LSGS':{'25':('108.35','ISI',6.0)},'LSZB':{'14':('110.10','IBE',4.0)},'LFLB':{'18':('109.70','CB',4.46)},'LFSB':{'15':('111.55','BSM',3.0),'33':('109.70','BSE',3.0)},'LSZR':{'10':('111.50','ITR',4.0)},'LFLL':{'35L':('110.75','SAN',3.0),'35R':('108.95','LSN',3.0),'17L':('110.95','BRO',3.0),'17R':('111.55','LSE',3.0)},'LIMF':{'36':('109.50','ITO',3.0)}}
FIX=json.load(open(RAW+'/nav/runway_fix.json')) if os.path.exists(RAW+'/nav/runway_fix.json') else {}   # centrelines measured on the 0.1 m orthophoto by measure_runways.py
def frm(d): return (float(d),) 
def main():
    A={}; inb=lambda lo,la: 5.0<lo<10.7 and 44.9<la<48.1
    for r in csv.DictReader(open(RAW+'/nav/airports.csv',encoding='utf8')):
        lo,la=float(r['longitude_deg']),float(r['latitude_deg'])
        if inb(lo,la) and r['type'] in('large_airport','medium_airport','small_airport') : A[r['ident']]=dict(ident=r['ident'],name=r['name'],iata=r['iata_code'],lat=la,lon=lo,elev_ft=float(r['elevation_ft'] or 0),type=r['type'],city=r['municipality'],runways=[],freqs=[])
    for r in csv.DictReader(open(RAW+'/nav/airport-frequencies.csv',encoding='utf8')):
        if r['airport_ident'] in A: A[r['airport_ident']]['freqs'].append([r['type'],r['frequency_mhz']])
    L=[]  # always-on lights (E,N,z-mode...)
    def rgb(r,g,b): q=lambda v:int(round((v**.5)*255)); return q(r)|(q(g)<<8)|(q(b)<<16)
    WH,YE,GR,RE,BL=rgb(1,.93,.78),rgb(1,.72,.18),rgb(.1,1,.45),rgb(1,.06,.03),rgb(.1,.25,1); cd=1/69000.
    for r in csv.DictReader(open(RAW+'/nav/runways.csv',encoding='utf8')):
        i=r['airport_ident']
        if i not in A or r['closed']=='1' or not r['le_latitude_deg'] or not r['he_latitude_deg'] or not r['length_ft']: continue
        a=np.array(W.transform(float(r['le_longitude_deg']),float(r['le_latitude_deg']))); b=np.array(W.transform(float(r['he_longitude_deg']),float(r['he_latitude_deg'])))
        hard=any(k in r['surface'].upper() for k in('ASP','CON','PEM','BIT'))
        if f"{i}/{r['le_ident']}" in FIX: a,b=map(np.array,FIX[f"{i}/{r['le_ident']}"])
        Ln=np.linalg.norm(b-a); 
        if Ln<300: continue
        w=float(r['width_ft'] or 60)*ft; d=(b-a)/Ln; big=hard and Ln>1350; zz=zat([a[0],b[0]],[a[1],b[1]],True); ends=[]
        for (p,q,u,idn,dis) in((a,b,d,r['le_ident'],r['le_displaced_threshold_ft']),(b,a,-d,r['he_ident'],r['he_displaced_threshold_ft'])):
            dis=float(dis or 0)*ft if big else 0.; t=p+u*dis; lo,la=G.transform(*t); lo2,la2=G.transform(*q); az=math.degrees(math.atan2(math.radians(lo2-lo)*math.cos(math.radians((la+la2)/2)),math.radians(la2-la)))%360; e=dict(id=idn,e=t[0],n=t[1],z=float(zat([t[0]],[t[1]],True)[0]),lat=la,lon=lo,hdg_true=az,displaced_m=dis,length_m=float(np.linalg.norm(q-t)),end_e=q[0],end_n=q[1])
            il=ILS.get(i,{}).get(idn); e['papi']=max(3.0,il[2]) if il else 3.0
            if il: e['ils']=dict(freq=il[0],ident=il[1],gs=il[2])
            ends.append(e)
        A[i]['runways'].append(dict(width_m=w,length_m=float(Ln),surface=r['surface'],hard=hard,ends=ends))
        if not big or r['lighted']!='1': continue
        n=np.array([-d[1],d[0]]); 
        def add(P,I,c,dir=None,cone=-1.,size=.07,kind=0,pad=0.,h=.35): L.append((P[0],P[1],h,I*cd,dir,cone,c,size,kind,pad))
        hw=w/2+1.5; m=int(Ln//60)
        for k in range(m+1):
            s=k*Ln/m
            for sg in(-1,1):
                P=a+d*s+n*sg*hw
                for u,rem in((-d,Ln-s),(d,s)): add(P,9000,YE if rem<600 else WH,(*u,.05),.35)   # seen by traffic landing toward +d looks along +d : light faces -d
                add(P,120,WH)
        for k in range(1,int(Ln//15)):
            s=k*15.; P=a+d*s+n*.6
            for u,rem in((-d,Ln-s),(d,s)):
                c=RE if rem<300 else (RE if rem<900 and k%2 else WH); add(P,5000,c,(*u,.05),.86,.035,h=.05)
        for e,u in((ends[0],d),(ends[1],-d)):
            t=np.array([e['e'],e['n']]); nn=np.array([-u[1],u[0]]); q=np.array([e['end_e'],e['end_n']])
            for x in np.arange(-w/2,w/2+.1,3 if w>40 else 4): add(t+nn*x-u*1,10000,GR,(*-u,.05),.5); add(q+nn*x+u*1,2500,RE,(*-u,.05),.5)
            for x in np.arange(0,10.1,2.5):
                for sg in(-1,1): add(t+nn*sg*(w/2+x)-u*1,10000,GR,(*-u,.05),.5)
            pa=math.radians(e['papi']); dd=(300 if Ln<2300 else 420)
            for k in range(4): add(t+u*dd+nn*(w/2+15+9*k),90000,WH,(*(-u*math.cos(pa)),math.sin(pa)),.9,.22,4,math.degrees(pa)+(-.5,-.1667,.1667,.5)[3-k],.8)   # left side, outermost lowest set
            if 'ils' in e or i in('LSGG','LSZH'):
                full=i in('LSGG','LSZH','LFSB','LFLL','LIMF'); far=900 if full else 420
                for k in range(1,int(far//30)+1):
                    P=t-u*30*k; inrw=30*k<e['displaced_m']+30
                    for x in np.linspace(-2,2,5): add(P+nn*x,18000,WH,(*-u,.06),.8,.08,h=1.2 if not inrw else .04)
                    if full and k>=3: add(P,60000,WH,(*-u,.08),.7,.12,2|(120<<4),k/ (far/30)*.5,1.4 if not inrw else .04)
                    if full and k<=9:
                        for sg in(-1,1):
                            for x in(0,1.5,3): add(P+nn*sg*(9+x),6000,RE,(*-u,.06),.8,.08,h=1 if not inrw else .04)
                inrw=300<e['displaced_m']+30
                for x in np.arange(-15,15.1,2.7): add(t-u*300+nn*x,18000,WH,(*-u,.06),.8,.08,h=1.2 if not inrw else .04)
                if full:
                    inrw=150<e['displaced_m']+30
                    for x in np.arange(-10,10.1,2.5): add(t-u*150+nn*x,18000,WH,(*-u,.06),.8,.08,h=1.2 if not inrw else .04)
                    for k in range(1,31):   # touchdown zone
                        for sg in(-1,1):
                            for x in(0,1.5,3): add(t+u*30*k+nn*sg*(9+x),5000,WH,(*-u,.06),.8,.035,h=.05)
    # blue taxiway edge lights along the paved apron / taxiway polygons
    T=glob.glob(VEC+'/tlm/**/*.gpkg',recursive=True)[0]; _,_,g,f=pyogrio.raw.read(T,layer='tlm_bauten_verkehrsbaute_ply',columns=['objektart']); P=shapely.force_2d(shapely.from_wkb(g)); rw=shapely.union_all([p for p,o in zip(P,f[0]) if 'iste' in o]).buffer(4)
    for p,o in zip(P,f[0]):
        if o!='Rollfeld Hartbelag' or p.area<20000: continue
        for ln in [q.exterior for q in shapely.get_parts(p)]+[r for q in shapely.get_parts(p) for r in q.interiors]:
            s=np.arange(0,ln.length,30.); X=shapely.line_interpolate_point(ln,s); X=X[~shapely.contains(rw,X)]
            for q in X: L.append((q.x,q.y,.35,60*cd,None,-1.,BL,.12,0,0.))
    nv=[]
    for r in csv.DictReader(open(RAW+'/nav/navaids.csv',encoding='utf8')):
        lo,la=float(r['longitude_deg']),float(r['latitude_deg'])
        if inb(lo,la): k=float(r['frequency_khz'] or 0); k*=10 if 'VOR' in r['type'] and 10800<=k<11800 else 1; nv.append(dict(ident=r['ident'],name=r['name'],type=r['type'],freq=k/1000 if k>5000 else k,lat=la,lon=lo,elev_ft=float(r['elevation_ft'] or 0)))
    A={k:v for k,v in A.items() if v['runways']}; json.dump(dict(airports=list(A.values()),navaids=nv),open(OUT+'/nav.json','w')); print(len(A),'airports',len(nv),'navaids',len(L),'airport lights',flush=True)
    E=np.array([l[0] for l in L]); N=np.array([l[1] for l in L]); Z=zat(E,N,True)+np.array([l[2] for l in L]); R=np.zeros(len(L),DT); R['I']=[l[3] for l in L]; R['d']=[l[4] if l[4] else (0,0,1) for l in L]; R['cone']=[l[5] for l in L]; R['col']=[l[6] for l in L]; R['size']=[l[7] for l in L]; R['kind']=[l[8] for l in L]; R['pad']=[l[9] for l in L]
    # ---- town lights
    rng=np.random.default_rng(1); QE=[];QN=[];QZ=[];QI=[];QC=[]
    _,_,g,f=pyogrio.raw.read(T,layer='tlm_strassen_strasse',columns=['objektart','belagsart'],where="belagsart='Hart' AND objektart IN ('4m Strasse','6m Strasse','8m Strasse','10m Strasse','3m Strasse','Platz','Autobahn','Einfahrt','Ausfahrt','Autostrasse')"); GM=shapely.force_2d(shapely.from_wkb(g)); cls=f[0]
    bc=[]; 
    for path,lay in((T,'tlm_bauten_gebaeude_footprint'),(VEC+'/fr_bat.gpkg','bld')):
        _,_,g,_f=pyogrio.raw.read(path,layer=lay,columns=[]); b=shapely.bounds(shapely.from_wkb(g)); bc.append(np.stack([(b[:,0]+b[:,2])/2,(b[:,1]+b[:,3])/2,(b[:,2]-b[:,0])*(b[:,3]-b[:,1])],1))
    B=np.vstack(bc); print('buildings',len(B),flush=True); c=50.; gx,gy=int(420000/c),int(300000/c); H=np.zeros((gx,gy),np.uint8); np.add.at(H,(np.clip(((B[:,0]-2450000)/c).astype(int),0,gx-1),np.clip(((B[:,1]-1050000)/c).astype(int),0,gy-1)),1); D=cv2.blur(H.astype(np.float32),(3,3))*9
    ln=shapely.length(GM); 
    for k in range(0,len(GM),200000):
        gm=GM[k:k+200000]; l=ln[k:k+200000]; n_=np.maximum(1,(l/36).astype(int)); id=np.repeat(np.arange(len(gm)),n_); s=(np.concatenate([np.arange(v) for v in n_])+.5)*36*np.minimum(1,l[id]/(n_[id]*36)); p=shapely.line_interpolate_point(gm[id],s); x,y=shapely.get_x(p),shapely.get_y(p); den=D[np.clip(((x-2450000)/c).astype(int),0,gx-1),np.clip(((y-1050000)/c).astype(int),0,gy-1)]; o=cls[k:k+200000][id]
        mot=np.isin(o,['Autobahn','Autostrasse','Einfahrt','Ausfahrt']); m=np.where(mot,den>14,den>=3); m&=rng.random(len(m))<np.where(o=='3m Strasse',.45,.92); x,y,o=x[m],y[m],o[m]; QE.append(x);QN.append(y);QZ.append(np.full(len(x),7.)); QI.append(np.where(np.isin(o,['3m Strasse','4m Strasse']),260,600)*(.6+.8*rng.random(len(x)))*cd); t=rng.random(len(x)); wc=np.array([rgb(1,.62,.27),rgb(1,.80,.55),rgb(1,.92,.80)],np.uint32); area=((x//900)*7+(y//900)*13).astype(int)%10; QC.append(wc[np.where(area<4,0,np.where(area<8,1,2))])
    m=rng.random(len(B))<np.where(B[:,2]>800,.95,.42); b=B[m]; j=rng.normal(0,4,(len(b),2)); QE.append(b[:,0]+j[:,0]);QN.append(b[:,1]+j[:,1]);QZ.append(4+rng.random(len(b))*6);QI.append(np.where(b[:,2]>800,160,45)*(.3+1.4*rng.random(len(b)))*cd); q=rng.random(len(b)); wc=np.array([rgb(1,.68,.36),rgb(1,.82,.6),rgb(.9,.95,1)],np.uint32); QC.append(wc[np.where(q<.6,0,np.where(q<.9,1,2))])
    E2,N2=np.concatenate(QE),np.concatenate(QN); print('town lights',len(E2),flush=True); Z2=zat(E2,N2)+np.concatenate(QZ); S=np.zeros(len(E2),DT); S['I']=np.concatenate(QI); S['d'][:,2]=1; S['cone']=-1; S['col']=np.concatenate(QC); S['size']=.16
    TT=tsize(7); os.makedirs(OUT+'/lights',exist_ok=True); [os.remove(p) for p in glob.glob(OUT+'/lights/*.bin')]
    k1=((E-OE)//TT).astype(np.int64)*100000+((N-ON)//TT).astype(np.int64); k2=((E2-OE)//TT).astype(np.int64)*100000+((N2-ON)//TT).astype(np.int64); o1=np.argsort(k1,kind='stable'); o2=np.argsort(k2,kind='stable'); s1,s2=k1[o1],k2[o2]
    for k in np.union1d(k1,k2):
        x,y=int(k//100000),int(k%100000); a,b=np.searchsorted(s1,[k,k+1]); c_,d_=np.searchsorted(s2,[k,k+1]); i1,i2=o1[a:b],o2[c_:d_]; ce,cn=OE+(x+.5)*TT,ON+(y+.5)*TT; q=np.concatenate([R[i1],S[i2]]); q['p'][:,0]=np.concatenate([E[i1],E2[i2]])-ce; q['p'][:,1]=np.concatenate([N[i1],N2[i2]])-cn; q['p'][:,2]=np.concatenate([Z[i1],Z2[i2]]); 
        i2p=np.random.default_rng(0).permutation(np.arange(len(i1),len(q))); q=np.concatenate([q[:len(i1)],q[i2p]])
        with open(f'{OUT}/lights/{x}_{y}.bin','wb') as fo: fo.write(struct.pack('<4sI2d2f',b'LGT1',len(q),ce,cn,float(len(i1)),0)); fo.write(q.tobytes())
    print('tiles',len(np.union1d(k1,k2)))
main()
