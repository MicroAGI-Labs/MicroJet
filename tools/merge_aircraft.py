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
out=os.path.join(d,'aircraft.json'); f=open(out+'.new','w'); json.dump(a,f,separators=(',',':')); f.close(); os.replace(out+'.new',out);      # in one step: a program that starts meanwhile never reads half a file
print(d,{k:(len(v) if hasattr(v,'__len__') else v) for k,v in a.items()})
