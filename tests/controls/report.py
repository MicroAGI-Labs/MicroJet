import json,re,collections,sys,os
AC=os.environ.get('AC','a350-900'); LG='logs' if AC=='a350-900' else 'logs/ctl_'+AC
CK=os.path.normpath('aircraft/'+AC+'/cockpit/cockpit.json')
if not os.path.exists(CK): CK='aircraft/a350-900/cockpit/cockpit.json'   # the A350-1000 has the flight deck of the A350-900
c=json.load(open(CK)); ex=json.load(open('aircraft/'+AC+'/model/exterior.json')); ef=json.load(open('aircraft/'+AC+'/effects.json'))
def props(o,skip=()):
    r=set()
    def w(x):
        if isinstance(x,dict): [w(v) for k,v in x.items()]
        elif isinstance(x,list): [w(v) for v in x]
        elif isinstance(x,str) and '/' in x: r.add(x)
    w(o); return r
VL=props(c['materials'])|props(c['lights'])|props(ex['materials'])|props(ex['lights'])|props(ef)
MV=collections.defaultdict(set)      # parts that a value moves; a knob that only turns itself does not count
for an in list(c.get('animations',[]))+list(ex.get('animations',[])):
    for q in props(an): MV[q].add(an.get('node'))
def moves(node,prop):
    base=re.sub(r'^(Pb|Sw|Gd|Knob|Lv|Wh)_','',node); own={x['node'] for x in c['controls'] if x.get('prop')==prop}
    return any(n and n not in own and base not in n for n in MV.get(prop,()))
import glob
snd=''.join(open(f,errors='ignore').read() for f in glob.glob('src/audio/*')); rend=''.join(open(f,errors='ignore').read() for f in glob.glob('src/render/*.mm')+glob.glob('src/app/*.mm') if 'main.mm' not in f)
R=collections.OrderedDict()
import os
for x in [q for q in 'gate rwy crz app fire1 fire2 fire3 fire_e3 fire_e4 bat press rmpa hyd defog trim evac oxy nws alrt clrd storm bfire1 bfire2 bfire3 bfire4 bfireapu bjett1 bjett2 bjett3 bpress bevac bgear bflap bgs bterr bbank baltf bwx balrt'.split() if os.path.exists(f'{LG}/aud_{q}.log')]:
    for l in open(f'{LG}/aud_{x}.log'):
        if not l.startswith('CTL|'): continue
        _,node,prop,act,n,sc,o=l.rstrip('\n').split('|',6); e=R.setdefault((node,prop),dict(tip='',ch={},sc=set(),raw={}))
        good=[]
        for m in re.finditer(r"(\S+)=(\S+?)>(\S+)",o):
            k,a,b=m.groups()
            if k.startswith('count/') or k.startswith('ui/'): continue
            if a.startswith("'"): good.append(k+'='+a+'>'+b); continue
            try: a,b=float(a),float(b)
            except: continue
            if abs(b-a)>1e-6*max(abs(a),abs(b)): good.append(f'{k}={a:g}>{b:g}')
        if good: e['ch'].setdefault(x,[]).append(act+': '+' '.join(good[:5]))
        if sc.strip(): e['sc'].add(sc.strip())
tip={x['node']:x.get('tooltip','') for x in c['controls']}
dead=[]; vis=[]; ok=[]
for (node,prop),e in R.items():
    v=prop in VL; s='"'+prop+'"' in snd; r='"'+prop+'"' in rend or moves(node,prop)
    (ok if e['ch'] or e['sc'] else vis if v or s or r else dead).append((node,prop,e,v,s,r))
print('controls',len(R),'work',len(ok),'only light/sound/view',len(vis),'dead',len(dead))
m=sys.argv[1] if len(sys.argv)>1 else 'dead'
for node,prop,e,v,s,r in dict(dead=dead,vis=vis,ok=ok)[m]: print(node,'|',prop,'|',tip.get(node),'|',('L' if v else '')+('S' if s else '')+('R' if r else ''),'|',' // '.join(f'{k}: '+' ; '.join(q)[:150] for k,q in e['ch'].items())[:330],'|',' '.join(sorted(e['sc']))[:60])
