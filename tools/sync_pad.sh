#!/bin/sh
# Updates the aircraft and scenery files on the iPad: only what has changed since the last time is copied (build/ship/MicroJet is the record of what is there); files no longer used are deleted by the app at its next start.
# usage: [KIND=iphone] tools/sync_pad.sh [look]      then tools/install_pad.sh app for a changed program
set -e; cd "$(dirname "$0")/.."; export DEVELOPER_DIR=${DEVELOPER_DIR:-/Applications/Xcode.app/Contents/Developer}; export KIND; W=build/ipadsign; S=build/ship; [ "$KIND" = iphone ] && S=build/ship/phone; TO=${TO:-MicroJet}
tools/ship_pad.sh $S/new >/dev/null; rm -rf $S/push
.venv/bin/python - $S <<'P'
import filecmp,os,subprocess,sys
S=sys.argv[1]; a,b,p=S+'/MicroJet',S+'/new',S+'/push'
def tree(r): return {os.path.relpath(os.path.join(d,x),r):os.path.getsize(os.path.join(d,x)) for d,_,f in os.walk(r) for x in f}
A,B=tree(a),tree(b); go=[k for k,s in B.items() if A.get(k)!=s or (not k.startswith('data/world/pak') and not filecmp.cmp(f'{a}/{k}',f'{b}/{k}',False))]; gone=[k for k in A if k not in B]
os.makedirs(p)
for k in go: os.makedirs(os.path.dirname(f'{p}/{k}'),exist_ok=True); subprocess.check_call(['cp','-c',f'{b}/{k}',f'{p}/{k}'])
if gone: open(p+'/obsolete.txt','w').write('\n'.join(gone)+'\n')
print(f'{len(go)} files to copy, {sum(B[k] for k in go)/1e6:.0f} MB; {len(gone)} no longer used')
P
[ "$1" = look ] && { rm -rf $S/push $S/new; exit 0; }
xcrun devicectl list devices --json-output $W/devices.json >/dev/null 2>&1; D=$(.venv/bin/python tools/ipad_sign.py device $W/devices.json) || { echo "STOP: $D"; exit 1; }; U=${D%% *}
xcrun devicectl device copy to --device "$U" --domain-type appDataContainer --domain-identifier "$(cat $W/id)" --source $S/push --destination "Documents/$TO" > $W/copy.log 2>&1 || { tail -5 $W/copy.log; echo "STOP: copying failed"; exit 1; }
rm -rf $S/old; mv $S/MicroJet $S/old; mv $S/new $S/MicroJet; rm -rf $S/old $S/push; echo "the device has the new files"
