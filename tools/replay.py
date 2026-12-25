#!/usr/bin/env python3
"""Lays the model's answer over real flight recorder data: tools/replay.py [jnb lhr] [--mass kg] [--png out.png]
Recordings: tests/fdm/recorded/*.json (inputs and curves read off official investigation reports, source in each file)."""
import json, subprocess, sys, os, numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def run(name, mass=0, dir=None):
    j=json.load(open(f'{R}/tests/fdm/recorded/{name}.json')); d=dir or f'aircraft/{j["aircraft"]}'
    if not os.path.isdir(f'{R}/{d}'): d='aircraft/a350-900'
    o=subprocess.run([f'{R}/build/fdm/fdm_test',f'--dir={d}','--replay',f'{R}/tests/fdm/recorded/{name}.json']+([str(mass)] if mass else []),capture_output=True,text=True,cwd=R).stdout.split('\n')
    i=[k for k,l in enumerate(o) if l.startswith('t cas')][0]; h=o[i].split(); a=np.array([[float(x) for x in l.split()] for l in o[i+1:] if l.strip()])
    return j,{k:a[:,n] for n,k in enumerate(h)}
def draw(sets, png):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    keys=['cas','ra','nz','n1','pitch','elev','roll','p','rudder','beta','drift','gust']; f,ax=plt.subplots(len(keys),len(sets),figsize=(8.5*len(sets),21),squeeze=False)
    for c,(j,m) in enumerate(sets):
        T=np.arange(len(j['rec']['cas']))*j['dt']
        for r,k in enumerate(keys):
            q=ax[r][c]; q.grid(alpha=.4); q.set_ylabel(k); q.set_xlim(j.get('start_s',0),j['use_to_s'])
            if k in j['rec']: q.plot(T,j['rec'][k],'k',lw=1.6,label='recorded')
            q.plot(m['t'],m[k],'r',lw=1.1,label='model')
            for u,s in (('pitch',{'pitch':18,'elev':-18}),('roll',{'p':15,'roll':15}),('yaw',{'rudder':30})):
                if u in j['in'] and k in s: q.plot(T,np.array(j['in'][u])*s[k],color='tab:blue',lw=.6,alpha=.6)
        ax[0][c].set_title(j['name'],fontsize=9); ax[0][c].legend(fontsize=7)
    plt.tight_layout(); plt.savefig(png,dpi=62)
if __name__=='__main__':
    a=sys.argv[1:]; mass=0; png=None
    if '--mass' in a: i=a.index('--mass'); mass=float(a[i+1]); del a[i:i+2]
    if '--png' in a: i=a.index('--png'); png=a[i+1]; del a[i:i+2]
    S=[run(n,mass) for n in (a or ['jnb','lhr'])]
    for j,m in S:
        print(j['name'])
        for k,a0,a1,lim in j['check']:
            T=np.arange(a0,a1,j['dt']); d=np.interp(T,m['t'],m[k])-np.interp(T,np.arange(len(j['rec'][k]))*j['dt'],j['rec'][k]); print(f'  {k:7s} {a0:g}-{a1:g} s  mean {d.mean():8.2f}  rms {np.sqrt((d*d).mean()):8.2f}  limit {lim:g}')
    if png: draw(S,png)
