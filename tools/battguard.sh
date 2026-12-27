#!/bin/zsh
# pauses the physics batch jobs while the battery is nearly empty (a small charger cannot feed the Mac under full load): battguard.sh <stop at %> <go on at %>
lo=${1:-6}; hi=${2:-10}; held=0; pat='build/fdm/fdm_|build/fdmb/fdm_'
trap 'pkill -CONT -f "$pat"; exit 0' TERM INT EXIT
while true; do
  c=$(pmset -g batt | grep -o '[0-9]*%' | head -1 | tr -d %)
  if [ -n "$c" ]; then
    if [ $held = 0 ] && [ "$c" -le $lo ]; then held=1; echo "$(date +%H:%M) paused at $c %"; fi
    if [ $held = 1 ] && [ "$c" -ge $hi ]; then held=0; echo "$(date +%H:%M) going on at $c %"; pkill -CONT -f "$pat"; fi
    [ $held = 1 ] && pkill -STOP -f "$pat"
    [ $held = 0 ] && [ "$c" -lt 40 ] && for p in $(pgrep -f "$pat"); do taskpolicy -b -p $p 2>/dev/null; done      # below 40 %: at low clock (background), several times less energy for the same work
  fi
  sleep 20
done
