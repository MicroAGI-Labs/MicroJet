#!/bin/sh
# Battery level and what flows in (+) or out (-) in watts, averaged over n samples of 5 s. usage: tools/power.sh [n]
n=${1:-3}; s=0; for i in $(seq $n); do w=$(ioreg -rn AppleSmartBattery | awk '/"InstantAmperage"/{a=$3; if(a>9e18)a-=18446744073709551616} /^ *"Voltage" =/{v=$3} END{printf "%.1f", a*v/1e6}'); s=$(echo "$s+$w" | bc); [ $i -lt $n ] && sleep 5; done
echo "$(pmset -g batt | grep -o '[0-9]*%' | head -1) $(echo "scale=1; $s/$n" | bc) W"
