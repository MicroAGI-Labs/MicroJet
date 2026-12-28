#!/bin/sh
# Puts the game on a real iPad: builds it for the device, signs it, installs it, copies the scenery and aircraft (5.5 GB, iPhone 2.3 GB) and starts it.
#   tools/install_pad.sh check      only looks what is there and what is missing, changes nothing
#   tools/install_pad.sh            everything      (later, after a change of the program only:  tools/install_pad.sh app)
# Needs Xcode (opened once, signed in with an Apple ID), the iPad on the cable, unlocked, "Trust" tapped, Developer Mode on.
# Signing makes entries in the user's Apple account (a development certificate, this iPad, an app id): run it only when the user has said so.
# With a free Apple ID the app opens for 7 days, then run "app" again; the data stays on the iPad.
# QUIET=1: does not start the game afterwards.  KIND=iphone: an iPhone instead of an iPad (the same app; it notices what it runs on); PLANES="a350-900 b737-800": only these aircraft.
# TEAM=<team id> and PAD_ID=<bundle id> override what is found.
set -e; cd "$(dirname "$0")/.."; export KIND; W=build/ipadsign; MODE=${1:-all}; SHIP=build/ship; [ "$KIND" = iphone ] && SHIP=build/ship/phone; mkdir -p $W
stop(){ echo "STOP: $1"; exit 1; }
export DEVELOPER_DIR=${DEVELOPER_DIR:-$(ls -d /Applications/Xcode*.app 2>/dev/null | head -1)/Contents/Developer}
[ -d "$DEVELOPER_DIR" ] || stop "Xcode is not installed. Take it from the App Store (its version must know the iPadOS on your iPad) and open it once."
xcodebuild -version >/dev/null 2>&1 || stop "Xcode has to be opened once to accept its terms and to install its parts."
xcrun --sdk iphoneos --show-sdk-path >/dev/null 2>&1 || stop "iOS support is missing: Xcode > Settings > Components > iOS."
# the iPad on the cable
xcrun devicectl list devices --json-output $W/devices.json >/dev/null 2>&1 || true
D=$(.venv/bin/python tools/ipad_sign.py device $W/devices.json) || stop "$D"
UDID=${D%% *}; echo "device: ${D#* }"
TEAM=${TEAM:-$(defaults export com.apple.dt.Xcode - 2>/dev/null | .venv/bin/python tools/ipad_sign.py team)} || true
[ -n "$TEAM" ] || stop "no Apple ID in Xcode yet: Xcode > Settings > Accounts, then +."
ID=${PAD_ID:-$(cat $W/id 2>/dev/null || echo "local.microjet.pad.$(echo "$TEAM" | tr 'A-Z' 'a-z')")};   # an id used once stays (a new one would be a second app, without the scenery)
echo "$ID" > $W/id; echo "Apple account: found"
[ -f $SHIP/MicroJet/data/world/index.bin ] || { [ "$MODE" = check ] || { mkdir -p $SHIP; tools/ship_pad.sh $SHIP/MicroJet >/dev/null; }; } || stop "scenery and aircraft are not there yet: tools/setup.sh"
[ "$MODE" = check ] && { echo "everything is there"; exit 0; }
# Xcode makes certificate and permission only for one of its own projects: a tiny app with the same id; its signature is then used for the game
sign(){ rm -rf $W/stub $W/dd; .venv/bin/python tools/ipad_sign.py project $W/stub "$ID" "$TEAM" $1
  xcodebuild -project $W/stub/Stub.xcodeproj -scheme Stub -configuration Debug -destination "id=$UDID" -derivedDataPath $W/dd -allowProvisioningUpdates -allowProvisioningDeviceRegistration build > $W/xcodebuild.log 2>&1; }
# Xcode goes on using a permission it has until that runs out, so a new install would not open any longer than the old one: one older than a day is set aside first, then Xcode fetches a new one (7 days with a free Apple ID)
PROF="$HOME/Library/Developer/Xcode/UserData/Provisioning Profiles"; OLD=$W/oldprofiles; rm -rf $OLD
aside(){ .venv/bin/python - "$PROF" "$OLD" "$ID" <<'P'
import datetime,glob,os,plistlib,shutil,subprocess,sys
d,o,i=sys.argv[1:4]
for f in glob.glob(glob.escape(d)+'/*.mobileprovision'):
    q=plistlib.loads(subprocess.run(['security','cms','-D','-i',f],capture_output=True).stdout); a=str(q.get('Entitlements',{}).get('application-identifier',''))
    if a.split('.',1)[-1]==i and datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)-q['CreationDate']>datetime.timedelta(days=1): os.makedirs(o,exist_ok=True); shutil.move(f,o)
P
}
back(){ [ ! -d $OLD ] || { mkdir -p "$PROF"; mv $OLD/*.mobileprovision "$PROF"/; rmdir $OLD; echo "no new permission from Apple (no internet?): going on with the old one"; }; }
aside; if [ -d $OLD ]; then sign memory || sign plain || back; fi
if sign memory; then echo "signature: with the larger memory limit"
elif sign plain; then echo "signature: WITHOUT the larger memory limit (this Apple ID may not use it); the iPad may close the game when memory runs out"
else grep -E "error:" $W/xcodebuild.log | sort -u | head -5; stop "Xcode could not sign (whole text: $W/xcodebuild.log)"; fi
S=$(ls -d $W/dd/Build/Products/Debug-iphoneos/Stub.app)
XCODE=1 J=${J:-4} tools/make_pad.sh; A=build/ipad/MicroJet.app
.venv/bin/python tools/ipad_sign.py plist "$S/Info.plist" $A/Info.plist "$ID"; cp "$S/embedded.mobileprovision" $A/
codesign -d --entitlements "$W/ent.plist" --xml "$S" 2>/dev/null; (cd $W && rm -f cert[0-9] && codesign -d --extract-certificates=cert "dd/Build/Products/Debug-iphoneos/Stub.app" 2>/dev/null)
H=$(shasum -a 1 $W/cert0 | cut -c1-40); rm -rf $A/_CodeSignature; codesign --force --sign "$H" --entitlements $W/ent.plist --generate-entitlement-der $A; codesign --verify --strict $A || stop "the signature is not valid"
.venv/bin/python -c "import plistlib,subprocess;print('opens until',plistlib.loads(subprocess.run(['security','cms','-D','-i','$A/embedded.mobileprovision'],capture_output=True).stdout)['ExpirationDate'],'UTC')"
xcrun devicectl device install app --device "$UDID" $A > $W/install.log 2>&1 || { tail -5 $W/install.log; stop "installing failed"; }; echo "installed"
if [ "$MODE" != app ]; then echo "copying $(du -sh $SHIP/MicroJet | cut -f1), this takes a while; keep the iPad on the cable and unlocked"
  xcrun devicectl device copy to --device "$UDID" --domain-type appDataContainer --domain-identifier "$ID" --source $SHIP/MicroJet --destination Documents/MicroJet > $W/copy.log 2>&1 || { tail -5 $W/copy.log; stop "copying failed (instead: Finder > iPad > Files, drag $SHIP/MicroJet onto MicroJet)"; }; echo "copied"; fi
[ -n "$QUIET" ] && exit 0
xcrun devicectl device process launch --terminate-existing --device "$UDID" "$ID" > $W/launch.log 2>&1 && echo "started" || { tail -3 $W/launch.log; echo "not started: on the iPad, Settings > General > VPN & Device Management > trust the developer, then open MicroJet"; }
