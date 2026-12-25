import json,sys
t=sys.argv[1]; a=json.load(open(f'aircraft/{t}/aircraft.json')); e=json.load(open(f'aircraft/{t}/model/exterior.json'))
key=lambda q:(q['node'],q['type'],str(q['prop'])); from collections import Counter
A=Counter(map(key,a['animations'])); E=Counter(map(key,e['animations'])); C=Counter()
import os
for f in ('cockpit/cockpit.json',): 
    p=f'aircraft/{t}/{f}'
    if os.path.exists(p): C=Counter(map(key,json.load(open(p))['animations']))
print(t,'only in the game:',[k for k in A-E-C][:12],'only in the new model:',list((E-A))[:6])
for k in ('exhaust','wingtips','vortex','gear','lods','proxy'):
    if a.get(k)!=e.get(k): print('  differs',k)
m={k:(a['materials'].get(k),v) for k,v in e['materials'].items() if a['materials'].get(k)!=v}; print('  materials',m)
la={l['name']:l for l in a['lights']}; print('  lights',[l['name'] for l in e['lights'] if la.get(l['name'])!=l]); va={v['name']:v for v in a['views']}; print('  views',[v['name'] for v in e['views'] if va.get(v['name'])!=v])
