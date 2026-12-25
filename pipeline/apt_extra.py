"""Lists the airports outside the 0.1 m photo areas -> raw/nav/apt_extra.json. Ends are the pavement ends, disp = distance to the threshold. Run after bake_nav.py, before the fetch_* scripts and the bake."""
import json,sys,math,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from common import *
d=json.load(open(OUT+'/nav.json')); G={'ch':[],'fr':[],'paint':[]}
CH={'LSZB','LSME','LSMP','LSMD','LSZA','LSZR','LSMM','LSMA','LSZC','LSZS'}; FR={'LFSB','LFSX','LFSM','LFQW','LFGB','LFLB','LFLP','LFQM','LFSP','LFLE'}
for a in d['airports']:
    for r in a['runways']:
        if not r['hard'] or r['length_m']<900: continue
        p,q=r['ends']; e,n=(p['e']+q['e'])/2,(p['n']+q['n'])/2
        if not(2450500<e<2868900 and 980500<n<1398900): continue
        k='ch' if a['ident'] in CH else 'fr' if a['ident'] in FR else 'paint' if a['ident'][:2] in('LI','ED') else None
        if not k: continue
        L=math.hypot(q['e']-p['e'],q['n']-p['n']); ux,uy=(q['e']-p['e'])/L,(q['n']-p['n'])/L; dp,dq=[x.get('displaced_m',0) or 0 for x in(p,q)]
        G[k].append(dict(apt=a['ident'],w=max(r['width_m'],18),surf=str(r['surface']),ends=[dict(id=p['id'],e=p['e']-ux*dp,n=p['n']-uy*dp,disp=dp),dict(id=q['id'],e=q['e']+ux*dq,n=q['n']+uy*dq,disp=dq)]))
json.dump(G,open(RAW+'/nav/apt_extra.json','w')); print({k:len(v) for k,v in G.items()})
