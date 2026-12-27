#!/bin/sh
# random autopilot flights with the flight model alone (no graphics): tools/fuzz.sh [type] [flights] [first seed]; four at a time (X=fdmb: test build of the Boeings), ends with the rules that were broken
cd "$(dirname "$0")/.." || exit 1; a=${1:-a350-900}; n=${2:-400}; s=${3:-1}; q=$((n / 4)); d=logs/fuzz; mkdir -p $d
for k in 0 1 2 3; do nice -n 12 ./build/${X:-fdm}/fdm_test --dir=aircraft/$a --fuzz $q $((s + k * q)) > $d/$a.$k 2>&1 & done; wait
cat $d/$a.0 $d/$a.1 $d/$a.2 $d/$a.3 | awk '/^== /{k=$0; sub(/: [0-9]+$/,"",k); n=$0; sub(/.*: /,"",n); c[k]+=n; cur=k; next} /random flights/{f+=$1; h+=$4; m+=$6; next} /rules broken/{r+=$1; next} {if(length(e[cur])<1500) e[cur]=e[cur] $0 "\n"} END{printf "%d random flights, %d hours, %d actions, %d rules broken\n",f,h,m,r; for(k in c) printf "%s: %d\n%s",k,c[k],e[k]}'
