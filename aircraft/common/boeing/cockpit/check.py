"""Checks a finished flight deck and writes its list of controls without effect.   check.py [b737-800|b777-300er|b787-9] [-v]     (after build<type>.py; NO_EFFECT.md for the 737, NO_EFFECT_777.md ... for the others; reads aircraft/<type>/cockpit, ../INTERFACES.md and the program's sources, changes nothing else)
1. every animation, control and screen has its node or material, no control without tooltip, positions and labels fit together;
2. every property of a control is one that the sources or INTERFACES.md know; what nobody reads goes into NO_EFFECT.md;
3. every lamp of INTERFACES.md section 3 that belongs to this type is there, none hangs on an unknown name."""
import json,os,re,sys,glob
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(HERE+'/../../../..'); TY=next((a for a in sys.argv[1:] if a[0]!='-'),'b737-800'); NR=TY[1:4]; D=ROOT+f'/aircraft/{TY}/cockpit'; OUTF=os.environ.get('NO_EFFECT_OUT',HERE+('/NO_EFFECT.md' if NR=='737' else f'/NO_EFFECT_{NR}.md')); V='-v' in sys.argv; bad=[]
J=json.load(open(D+'/cockpit.json')); b=open(D+'/cockpit.glb','rb').read(); G=json.loads(b[20:20+int.from_bytes(b[12:16],'little')]); nodes={n['name'] for n in G['nodes']}; mats={m['name'] for m in G['materials']}
I=open(HERE+'/../INTERFACES.md').read()
# ---------------------------------------------------------------- names the program knows
code=''.join(open(f,errors='replace').read() for f in glob.glob(ROOT+'/src/**/*.*',recursive=True) if f.endswith(('.cpp','.mm','.h','.inc')))
code=re.sub(r'("(?:[^"\\\n]|\\.)*")|//[^\n]*|/\*.*?\*/',lambda m:m[1] or ' ',code,flags=re.S)  # without comments: once a comment in the middle of a line switched off forty lamps behind it
lit=set(re.findall(r'"((?:[^"\\\n]|\\.)*)"',code))
full={x for x in lit if re.fullmatch(r'[a-z0-9-]+(/[A-Za-z0-9_-]+)+',x)}; fmt=[]
for x in lit:
    if '/' in x and re.search(r'%[a-z0-9.]*[a-z]|\{\}|%@',x) and re.match(r'^[a-z0-9]+/',x): fmt.append(re.compile(re.sub(r'(?:\\?%[0-9.]*(?:l|ll)?[a-zA-Z@]|\\\{\\\})','([A-Za-z0-9_-]+)',re.escape(x))+r'$'))
pre={x for x in lit if re.fullmatch(r'[a-z0-9]+(/[a-z0-9-]*)*',x) and x[-1] in '/-' and len(x)>5}                          # names put together from a beginning ...
CAT=[re.compile(x) for x in(r'mcdu/[123]/(key/[A-Z0-9]+|bright)$',r'b/tcp/[123]/(key/[A-Z0-9]+|bright)$',r'controls/rmp[12]-(xfr|tune-mhz|tune-khz|lsk[123]|(rx|tx|vol)-[a-z0-9]+)$',r'controls/ovhd/fuel-('+'|'.join(q['key'] for q in json.load(open(ROOT+f'/aircraft/{TY}/fdm/fdm.json'))['fuel']['pumps'])+r')-off$',r'b/com/[123]/(act|sby|sel|mhz|khz|xfr|off|vhf-[lcr]|hf-[lr]|am|sens)$',r'b/nav/[lr]/(tune-mhz|tune-khz|xfr|test)$')]            # put together in the sources from three pieces (found by reading Panels.mm, Fmc.mm, Fuel.cpp)
PUMPLT={'b/lt/fuel-'+q['key'] for q in json.load(open(ROOT+f'/aircraft/{TY}/fdm/fdm.json'))['fuel']['pumps']}          # the program puts the name of a pump lamp together from the key of the pump
DATA=set(re.findall(r'"((?:b|controls)/[^"]+)"',open(ROOT+f'/aircraft/{TY}/fdm/fdm.json').read()))|{q[0] for a in J['animations'] if isinstance(a['prop'],dict) and len(a['prop']['sum'])>1 for q in a['prop']['sum']}|{a['prop'] for a in J['animations'] if a['type']=='visible' and a['node'].startswith(('Needle_','Bar')) and isinstance(a['prop'],str)}      # valves and pumps named in the data of the type; instruments moved by a sum with this setting, needles that a selector brings into sight
for q in('sounds/sounds.json','model/exterior.json'): DATA|=set(re.findall(r'"((?:b|controls)/[^"]+)"',open(ROOT+f'/aircraft/{TY}/'+q).read()))      # sounds and lamps outside that hang on a switch
WORD=lit|{w for x in lit for w in re.split(r'[/ ,|]+',x)}                                      # what may stand in place of a %s: a word that occurs in the sources (a name with a wrong last part is reported)
def known(p):
    """3 = the whole name is in the sources, 2 = put together there from a beginning and known parts, 1 = only in INTERFACES.md, 0 = nowhere"""
    if p in DATA or p in full or any(m and all(g in WORD or re.fullmatch(r'[0-9]+|[a-z]|[a-z0-9]+-[1-9lrc]',g) for g in m.groups()) for m in (f.match(p) for f in fmt if f.pattern.count('+')<=2)) or any(f.match(p) for f in CAT): return 3
    if re.match(r'b/(nav|com)/',p): return 1 if p in inter else 0               # radios: only the names of the list CAT
    for q in pre:
        if p.startswith(q):
            r=p[len(q):]
            if r in lit or re.fullmatch(r'\d-?[a-z-]*',r) and (r[1:] in lit or r[1:]=='' and len(q)>6): return 2
            m=re.match(r'\d-(.*)$',r)
            if m and (m[1] in lit or any(m[1][:i] in lit and m[1][i:] in lit for i in range(3,len(m[1])-1))): return 2
    return 1 if p in inter else 0
inter=set()
for t in (t for l in I.split('\n') for t in re.findall(r'`([^`]+)`',l)):                                       # `controls/rmp<1,2>-xfr` -> both names
    out=['']
    for k in re.split(r'(<[^>]*>)',t):
        o=k[1:-1].split(',') if k.startswith('<') else [k]; o=[str(i) for i in range(1,9)] if o==['n'] else [str(i) for i in range(int(o[0][0]),int(o[0][-1])+1)] if re.fullmatch(r'\d\.\.\d',o[0]) else ['l','r'] if o==['s'] else o; out=[a+q.strip() for a in out for q in o]
    inter.update(out)
# ---------------------------------------------------------------- nodes, positions, texts
def props(p): return [q[0] for q in p['sum']] if isinstance(p,dict) else [p]
for a in J['animations']:
    if a['node'] not in nodes: bad.append('animation without node '+a['node'])
seen={}
for c in J['controls']:
    n=c['node']; seen[n]=seen.get(n,0)+1
    if n not in nodes: bad.append('control without node '+n)
    if not c.get('tooltip'): bad.append('no tooltip '+n)
    v,l=c.get('values'),c.get('labels')
    if v and l and len(v)!=len(l): bad.append(f'{n}: {len(v)} values, {len(l)} labels')
    if v and not l and c['action'] in('set','toggle'): bad.append(n+': positions without labels')
    if c['action']=='drag' and not(c.get('range') or c.get('step') or c.get('axes') or c.get('brake')): bad.append(n+': drag without range or step')
bad+=[f'{n}: {k} controls on one node' for n,k in seen.items() if k>1]
for d in J['displays']['screens']:
    if 'screen_'+d['id'] not in mats: bad.append('screen without glass '+d['id'])
I4=I[re.search(r'### [^\n]*'+TY[1:].upper()+r'[^\n]*\(suite',I).start() if NR!='737' else I.index('Suite names:'):]; I4=I4[:I4.index('\n### ')] if '\n### ' in I4 else I4; S4={k:v for a,v in re.findall(r'\| (`[A-Z][^|]*) \| (\d+x\d+)',I4) for k in re.findall(r'`([A-Z][A-Z_0-9]+)`',a)}; h6=re.search(r'### [^\n]*'+TY[1:]+r'[^\n]*\nEverything[^\n]*\n\nScreens:([^\n]*)',I); S4.update({k:v for q in re.findall(r'(`[A-Z][^;]*?)(\d+x\d+)',h6[1]) for k,v in [(n,q[1]) for n in re.findall(r'`([A-Z][A-Z_0-9]+)`',q[0])]} if h6 else {}); ids={d['id']:'%dx%d'%tuple(d['size']) for d in J['displays']['screens']}
for k,v in S4.items():
    if k in ids and ids[k]!=v: bad.append(f'screen {k} {ids[k]}, agreed {v}')
moved={a['node'] for a in J['animations']}; still=[c['node'] for c in J['controls'] if c['node'] not in moved]
# ---------------------------------------------------------------- properties of the controls
rows={}
for c in J['controls']:
    q=[c['prop']]+[c[k] for k in('push','pull') if isinstance(c.get(k),str)]+([c['alt']] if isinstance(c.get('alt'),str) else [c['alt']['prop']] if isinstance(c.get('alt'),dict) else [])
    for p in q: rows.setdefault(p,[]).append(c)
none={p:cs for p,cs in rows.items() if p.startswith('b/x/') and known(p)<2 or known(p)==0}; wait={p:cs for p,cs in rows.items() if known(p)==1 and p not in none}
# ---------------------------------------------------------------- what the instruments, counters and lamps read
DATA_=set(re.findall(r'"((?:b|controls)/[^"]+)"',open(ROOT+f'/aircraft/{TY}/fdm/fdm.json').read())); reads={}
for a in J['animations']:
    for p in props(a['prop']): reads.setdefault(p,[]).append(a['node'])
for m,q in J['materials'].items():
    if q.get('emissive_prop'): reads.setdefault(q['emissive_prop'],[]).append('material '+m)
def written(p):
    """somebody may set the property: a control of this deck, its name (or a pattern for it) in the sources, the data of the type, the program's list of pressed buttons"""
    if p in rows or p in DATA_ or p in PUMPLT or p in full or p.startswith(('controls/press/','cockpit/')): return True
    own=DATA-DATA_; k=p in own; DATA.discard(p); r=known(p)>=2; DATA.update([p] if k else []); return r
silent={p:n for p,n in reads.items() if not written(p)}
RG=os.environ.get('RANGES')                                                    # file of a flight with SKY_RANGES=<file>: which properties never appeared, which never moved
if RG:
    run={}
    for l in open(RG):
        w=l.split()
        if len(w)>=3:
            try: lo,hi=float(w[-2]),float(w[-1])
            except ValueError: continue
            o=run.get(w[0],(lo,hi)); run[w[0]]=(min(lo,o[0]),max(hi,o[1]))
# ---------------------------------------------------------------- lamps
lamps={p for a in J['animations'] if a['type']=='visible' for p in props(a['prop']) if p.startswith('b/lt/')}|{m['emissive_prop'] for m in J['materials'].values() if str(m.get('emissive_prop','')).startswith('b/lt/')}
sec=I[I.index('## 3.'):I.index('## 4.')].split('\n',1)[1]; want=set()
for w in re.split(r'[\s·]+',sec):
    if not re.fullmatch(r'[a-z][a-z0-9/-]*',w): continue
    if re.search(r'-n$',w): want|={w[:-1]+'1',w[:-1]+'2'}
    elif '/' in w: h=w[:-3]; want|={h+'1',h+'2'}
    else: want.add(w)
zero={n+(m or '') for n,m in re.findall(r'\bLK?\("([a-z0-9-]+)",\s*(?:\w+,\s*)?0\)()',code)}; want={w for w in want if w in lit or re.sub(r'-\d$','',w) in lit}; have={p[5:] for p in lamps}; base=lambda p: re.sub(r'-\d$','',p)
dark=sorted(p for p in have if 'b/lt/'+p not in PUMPLT and (base(p) in zero or p in zero or not(p in lit or base(p) in lit or 'b/lt/'+p in lit or 'b/lt/'+base(p)+'-' in lit)))
# ---------------------------------------------------------------- report
tip=lambda c: c['tooltip'].split(':')[0].replace(' (guard)','')
def table(d): return ''.join(f'| {"; ".join(dict.fromkeys(tip(c) for c in cs))} | `{p}` |\n' for p,cs in sorted(d.items(),key=lambda x: tip(x[1][0])))
open(OUTF,'w').write(f"""# {TY[1:].upper() if NR!='737' else '737-800'}: controls that only keep their position
Written by `check.py` from `cockpit.json`, `INTERFACES.md` and the sources in `src/`. They move, click and show their position (they stay where they are when a new flight begins, until the reset in `src/` covers `b/...`), but nothing in the flight model, the screens or the sound reads their property. As soon as a source file reads the name, the row disappears with the next run.

## Without counterpart in the simulator ({len(none)})
| Control | Property |
|---|---|
{table(none)}
## Agreed in INTERFACES.md, not yet read by the program ({len(wait)})
| Control | Property |
|---|---|
{table(wait)}
## Lamps on the panels that no source file switches on ({len(dark)})
They light in the lamp test only: {', '.join('`'+p+'`' for p in dark)}
""")
print(f'{len(J["controls"])} controls on {len(rows)} properties, {len(J["animations"])} animations, {len(nodes)} nodes, {len(ids)} screens, {len(lamps)} lamps'); print(f'without effect: {len(none)}, agreed but not read yet: {len(wait)}, dark lamps: {len(dark)}')
print('lamps the program knows without a place on this flight deck (other types, screens):',' '.join(sorted(want-have))); print('controls without own movement:',' '.join(still))
if V: print('none',*sorted(none),'\nwait',*sorted(wait),'\ndark',*dark)
odd=sorted(p for p in (*none,*wait) if not p.startswith('b/x/'))
if odd: print('names outside b/x/ that nothing in src/ reads (typing mistake, or a wish to the program):',' '.join(odd))
if silent: print('read by instruments or lamps, but nothing in src/ writes it (the needle stands still, the lamp stays dark):',' '.join(f'{p} ({", ".join(n[:2])})' for p,n in sorted(silent.items())))
if RG: print('never seen in the flight:',' '.join(f'{p} ({n[0]})' for p,n in sorted(reads.items()) if p not in run and not p.startswith(('controls/press/','cockpit/')))); print('the same value all the time (without lamps and controls):',' '.join(f'{p}={run[p][0]:g}' for p in sorted(reads) if p in run and run[p][0]==run[p][1] and p not in rows and not p.startswith(('b/lt/','controls/press/','cockpit/'))))
print('\n'.join(bad) or 'no faults'); sys.exit(bool(bad))
