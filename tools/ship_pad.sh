#!/bin/sh
# Collects everything the iPad app reads into one folder (default build/ship/MicroJet): scenery for the iPad, aircraft without their workshop files, packed pictures.
# Everything is packed without loss (tools/squeeze.py); the scenery is the one of tools/phone_world.py -m (runways, airports and aircraft as on the Mac, the rest coarser). KIND=iphone: the scenery for a phone, smaller still.
# PLANES="a350-900 b737-800": only these types (and what they are built on). RAW=1: nothing packed, the large scenery (22 GB, as before 28 December).
# The files are clones (APFS), so the folder takes hardly any space on this Mac. On the iPad it goes into the documents of the app (Finder > iPad > Files > MicroJet).
set -e; cd "$(dirname "$0")/.."; O=${1:-build/ship/MicroJet}; W=data/world_mid; [ "$KIND" = iphone ] && [ -f data/world_phone/index.bin ] && W=data/world_phone; [ -n "$RAW" ] && W=data/world_ipad; W=${2:-$W}
[ -f $W/index.bin ] || W=data/world_ipad
[ -f $W/index.bin ] || W=data/world_pad
[ -f $W/index.bin ] || W=data/world   # downloaded scenery is in the small format already
[ -f $W/index.bin ] || { echo "$W is not ready (tools/pack_world.sh)"; exit 1; }
rm -rf "$O.new"; mkdir -p "$O.new/data/cache"; cp -Rc $W "$O.new/data/world"; cp -Rc data/cache/tex "$O.new/data/cache/tex"; PACKED=; [ -f data/cache/sizes.txt ] && { PACKED=1; cp data/cache/sizes.txt "$O.new/data/cache/"; }   # downloaded with --small: packed already
.venv/bin/python - "$O.new" <<'P'
import json,os,re,sys,subprocess
o=sys.argv[1];skip={'.cache','src','refs','__pycache__','previews','trace'};want=set()
def add(p):   # a type and the type it is a variant of
    if p in want or not os.path.exists(f'aircraft/{p}/aircraft.json'): return
    t=open(f'aircraft/{p}/aircraft.json').read(); want.add(p); add(json.loads(t).get('base') or ''); [add(x) for x in re.findall(r'\.\./([a-z0-9-]+)/',t)]   # also a flight deck shared with another type
for p in os.environ.get('PLANES','').split(): add(p)
for d,ds,fs in os.walk('aircraft'):
    if d.count('/')==1 and d!='aircraft/common' and not os.path.exists(d+'/aircraft.json'): ds[:]=[];continue   # not finished
    if d.count('/')==1 and want and d!='aircraft/common' and d.split('/')[1] not in want: ds[:]=[];continue
    ds[:]=[x for x in ds if x not in skip]
    if d=='aircraft/common/boeing': ds[:]=[x for x in ds if x not in ('data','derivs','ground','damage','engines','cockpit')]   # numbers and programs, only for the generators
    q=[os.path.join(d,f) for f in fs if not f.endswith(('.py','.npz','.pyc','.md','.log')) and not f.startswith('.')]
    if q: os.makedirs(o+'/'+d,exist_ok=True); subprocess.check_call(['cp','-c']+q+[o+'/'+d])
P
[ -z "$RAW" ] && [ -z "$PACKED" -o -n "$PLANES" ] && .venv/bin/python tools/squeeze.py "$O.new"
rm -rf "$O.old"; [ -d "$O" ] && mv "$O" "$O.old"; mv "$O.new" "$O"; rm -rf "$O.old"; du -sh "$O" "$O"/data/world "$O"/data/cache "$O"/aircraft
