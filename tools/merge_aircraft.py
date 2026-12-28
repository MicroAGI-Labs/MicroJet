"""merge the fragments (fdm.json, exterior.json, cockpit.json, damage.json) of an aircraft package into aircraft.json :  merge_aircraft.py aircraft/a350-900 [overrides.json]
package.json may borrow the cockpit of another aircraft:  "cockpit": {"from": "a350-900", "offset": [x, y, z]}  moves it, with its views and lamps, by that much"""
import json,sys,os
d=sys.argv[1]; L=lambda p: json.load(open(os.path.join(d,p))) if os.path.exists(os.path.join(d,p)) else {}
o=L('package.json'); e=L('model/exterior.json'); c=L('cockpit/cockpit.json'); f=L('fdm/fdm.json')
b=o.pop('cockpit',None)
if b and not c:
    q=os.path.join('..',b['from']); c=L(q+'/cockpit/cockpit.json'); O=b.get('offset',[0,0,0]); mv=lambda v: [round(x+y,5) for x,y in zip(v,O)]
    c['eye']={k:mv(v) for k,v in c['eye'].items()}; [v.update(eye=mv(v['eye'])) for v in c['views'] if 'eye' in v]; [l.update(pos=mv(l['pos'])) for l in c['lights']]
    o['models']=[m for m in o['models'] if m.get('where')!='interior']+[{'file':q+'/model/cockpit.glb','where':'interior','offset':O}]
a=dict(o); a['fdm']=f; a['models']=o.get('models') or [{"file":"model/exterior.glb","where":"exterior"},{"file":"model/cockpit.glb","where":"interior"}]
a['animations']=e.get('animations',[])+c.get('animations',[]); a['materials']={**e.get('materials',{}),**c.get('materials',{})}; a['displays']=c.get('displays',{}); a['controls']=c.get('controls',[]); a['property_defaults']={**c.get('property_defaults',{}),**o.get('property_defaults',{})}
a['views']=c.get('views',[])+e.get('views',[])+o.get('views',[]); a['lights']=e.get('lights',[])+c.get('lights',[]); a['eye']=c.get('eye') or e.get('eye')
for k in('exhaust','wingtips','vortex','gear','lods','proxy'): a[k]=e.get(k)
for g in('tug','bridge','service'):   # aircraft/common/ground
    t=L(f'model/{g}.json'); a['models']=a['models']+t.get('models',[]); a['animations']+=t.get('animations',[]); a['materials'].update(t.get('materials',{}))
if a.get('service'):
    a['service']['kinds']=L('model/service.json').get('kinds',{}); C='../common/ground/crew/'
    if os.path.exists(os.path.join(d,C+'crew.json')): a['service']['crew']=L(C+'crew.json'); a['models']=a['models']+[{'file':C+'crew.glb','where':'exterior'}]
a.update(L('effects.json'))   # wipers (area cleared on the glass)
a.update(L('damage.json'))   # what the damage model takes off the visible aircraft (nodes, cut planes, fires, scrapes)
for g,legs in(('nose',('nose',)),('main',('left','right')),('body',('body-left','body-right')),('centre',('centre',))):   # the legs of the flight model reach further down than the drawn ones (gen_fdm.py, leg_travel): the drawn ones follow, below their lowest place the torque links by a straight line
    m,q=((x.get('gear') or {}).get(g) for x in(e,f))
    if not m or not q: continue
    D=round(m['axle_extended'][2]-q['axle_extended'][2]+(e['gear'].get('travel_offset') or {}).get(g,0),4)
    if abs(D)<.02: continue
    P={f'gear/{l}/compression-m' for l in legs}
    for x in list(a['animations']):
        if str(x.get('prop')) not in P: continue
        if 'table' in x: T=x['table']; k=(T[1][1]-T[0][1])/(T[1][0]-T[0][0]); x['table']=[[0.,round(T[0][1]-k*(T[0][0]+D),4)]]*(D>0)+[[round(u+D,4),v] for u,v in T]
        else: x['offset']=round(x.get('offset',0)-D*x.get('factor',1),4)
        if x['type']=='translate': a['animations'].insert(a['animations'].index(x)+1,dict(node=x['node'],type='translate',axis=x['axis'],prop=x['prop'].replace('compression-m','pos'),table=[[0,D],[1,0]]))   # in the bay as drawn
out=os.path.join(d,'aircraft.json'); f=open(out+'.new','w'); json.dump(a,f,separators=(',',':')); f.close(); os.replace(out+'.new',out);      # in one step: a program that starts meanwhile never reads half a file
print(d,{k:(len(v) if hasattr(v,'__len__') else v) for k,v in a.items()})
