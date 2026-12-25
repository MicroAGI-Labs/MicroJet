#!/bin/sh
# Runs a script of fingers on the real iPad (cable, unlocked, app installed with tools/install_pad.sh) and shows what it reports: tools/ipad_run.sh <script> [max seconds]
#   KIND=iphone: on the iPhone. AC=<type>: another aircraft. PROF=1: time of every drawing step (slower as a whole). AUTORES=1: every change of sharpness. Pictures of the script are fetched into logs/ipad/. Takes over the screen of the iPad: ask its user first.
cd "$(dirname "$0")/.."; export KIND DEVELOPER_DIR=${DEVELOPER_DIR:-/Applications/Xcode.app/Contents/Developer}; W=build/ipadsign; mkdir -p logs/ipad
[ -f "$1" ] || { echo "no script $1"; exit 1; }
xcrun devicectl list devices --json-output $W/devices.json >/dev/null 2>&1; D=$(.venv/bin/python tools/ipad_sign.py device $W/devices.json) || { echo "STOP: $D"; exit 1; }; U=${D%% *}
ID=$(plutil -extract CFBundleIdentifier raw build/ipad/MicroJet.app/Info.plist); B=$(basename "$1"); L=logs/ipad/${B%.txt}${PROF:+_prof}.log
xcrun devicectl device copy to --device "$U" --domain-type appDataContainer --domain-identifier "$ID" --source "$1" --destination "Documents/$B" >/dev/null 2>&1 || { echo "STOP: could not copy the script"; exit 1; }
ENV="{\"SKY_STAT\":\"1\"${AC:+,\"MICROJET_AIRCRAFT\":\"$AC\"}${PROF:+,\"SKY_PROF\":\"1\"}${AUTORES:+,\"SKY_AUTORES\":\"1\"}}"
xcrun devicectl device process launch --console --terminate-existing --device "$U" -e "$ENV" "$ID" --uitest "$B" > "$L" 2>&1 & P=$!; i=0
while kill -0 $P 2>/dev/null; do sleep 1; i=$((i+1)); if [ $i -ge "${2:-150}" ]; then echo "stopped after $i s"; kill -INT $P; break; fi; done; wait $P 2>/dev/null
for s in $(awk '$2=="shot"{n=split($3,a,"/");print a[n]}' "$1"); do xcrun devicectl device copy from --device "$U" --domain-type appDataContainer --domain-identifier "$ID" --source "Documents/$s" --destination "logs/ipad/$s" >/dev/null 2>&1 && echo "picture logs/ipad/$s"; done; cat "$L"
