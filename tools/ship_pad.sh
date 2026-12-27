#!/bin/sh
# Collects everything the iPad app reads into one folder (default build/ship/MicroJet): scenery for the iPad, aircraft without their workshop files, packed pictures.
# The files are clones (APFS), so the folder takes hardly any space on this Mac. On the iPad it goes into the documents of the app (Finder > iPad > Files > MicroJet).
set -e; cd "$(dirname "$0")/.."; O=${1:-build/ship/MicroJet}; W=data/world_ipad; [ "$KIND" = iphone ] && [ -f data/world_phone/index.bin ] && W=data/world_phone; W=${2:-$W}
[ -f $W/index.bin ] || W=data/world_pad
[ -f $W/index.bin ] || W=data/world   # downloaded scenery is in the small format already
[ -f $W/index.bin ] || { echo "$W is not ready (tools/pack_world.sh)"; exit 1; }
rm -rf "$O.new"; mkdir -p "$O.new/data/cache"; cp -Rc $W "$O.new/data/world"; cp -Rc data/cache/tex "$O.new/data/cache/tex"
.venv/bin/python - "$O.new" <<'P'
import os,sys,subprocess
o=sys.argv[1];skip={'.cache','src','refs','__pycache__','previews','trace'}
for d,ds,fs in os.walk('aircraft'):
    if d.count('/')==1 and d!='aircraft/common' and not os.path.exists(d+'/aircraft.json'): ds[:]=[];continue   # not finished
    ds[:]=[x for x in ds if x not in skip]
    if d=='aircraft/common/boeing': ds[:]=[x for x in ds if x not in ('data','derivs','ground','damage','engines','cockpit')]   # numbers and programs, only for the generators
    q=[os.path.join(d,f) for f in fs if not f.endswith(('.py','.npz','.pyc','.md','.log')) and not f.startswith('.')]
    if q: os.makedirs(o+'/'+d,exist_ok=True); subprocess.check_call(['cp','-c']+q+[o+'/'+d])
P
rm -rf "$O.old"; [ -d "$O" ] && mv "$O" "$O.old"; mv "$O.new" "$O"; rm -rf "$O.old"; du -sh "$O" "$O"/data/world "$O"/data/cache "$O"/aircraft
