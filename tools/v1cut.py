# How far the co-pilot lets the aircraft slide to the side after an engine failure at V1, on the runway and at 35 ft: tools/v1cut.py <empty folder> <engine | last> <types ...>   (WIND="wind 65 20", V=1: second by second). Certification allows 9.1 m on the runway (CS-25.149)
import subprocess,re,math,os,sys
from concurrent.futures import ThreadPoolExecutor
S=sys.argv[1]; EN=sys.argv[2]; BIN=os.environ.get('MICROJET_BIN','')
H="norender\nfps 60\nutc 11\nwx Fair\n%s\nstart runway LSZH 16\n1 copilot 1\n"%os.environ.get('WIND','calm')
K=['vel/ias-kt','spd/v1','pos/ra-ft','pos/world-x','pos/world-y','att/roll-deg','att/hdg-true-deg','surf/rudder','controls/yaw','sys/wow','spd/v2','sim/crash']
def run(ac,ev):
    f=f'{S}/{ac}_{os.getpid()}.txt'; ev=sorted(ev,key=lambda x:x[0]); open(f,'w').write(H+''.join(f"{t:.2f} {c}\n" for t,c in ev)); e=dict(os.environ,AC=ac)
    o=subprocess.run(['tools/norun.sh',f,'100'],capture_output=True,text=True,env=e).stdout; R=[]
    for l in o.split('\n'):
        d=dict(re.findall(r'(\S+)=(-?[\d.e+-]+)',l)); m=re.match(r'\s*([\d.]+)\s',l)
        if m and K[0] in d: R.append([float(m[1])]+[float(d.get(k,'nan')) for k in K])
    return R
L='log '+' '.join(K)
def one(ac):
    r=run(ac,[(5+i*.25,L) for i in range(280)]+[(76,'end')]); v=next((x for x in r if x[2]>20 and x[1]>=x[2]),None)
    if not v: return ac+' no V1'
    tv=v[0]; r=run(ac,[(5,L),(tv-3,L),(tv,f'set fail/engine-{EN if EN!="last" else {"a380":"4","a340":"4","b747":"4","b727":"3"}.get(ac[:4],"2")} 1')]+[(tv+i*.1,L) for i in range(600)]+[(tv+61,'end')])
    a,b=r[0],r[1]; ex,ny=b[4]-a[4],b[5]-a[5]; n=math.hypot(ex,ny); ex/=n; ny/=n; y=lambda x:(x[4]-b[4])*ny-(x[5]-b[5])*ex
    q=[x for x in r if x[0]>=tv]; k=next((i for i,x in enumerate(q) if x[3]>4 and x[10]!=1),len(q)-1); g=[y(x) for x in q[:k]]; p=next((x for x in q if x[3]>=35),q[-1])
    if os.environ.get('V'):
        for x in q[::10]: print('  +%4.1f s %3.0f kt %4.0f ft y %6.1f roll %5.1f hdg %6.1f rud %5.1f ped %5.2f'%(x[0]-tv,x[1],x[3],y(x),x[6],x[7],x[8],x[9]))
    roll=max(abs(x[6]) for x in q); return '%-12s V1 %3.0f  runway %5.1f m   35 ft %6.1f m   largest bank %4.1f   after 60 s %5.0f ft %3.0f kt (V2 %3.0f)%s'%(ac,v[2],max(map(abs,g)) if g else 0,y(p),roll,q[-1][3],q[-1][1],q[-1][11],'  CRASH' if q[-1][12]>.5 else '')
with ThreadPoolExecutor(6) as ex:
    for l in ex.map(one,sys.argv[3:]): print(l,flush=True)
