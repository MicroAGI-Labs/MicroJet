# every cockpit control in every situation where it matters; prints what stays without an effect.  Another aircraft: AC=a380-800 sh tests/controls/audit.sh all
export AC=${AC:-a350-900}; L=logs; [ $AC = a350-900 ] || L=logs/ctl_$AC; mkdir -p $L; export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES
AIR='start air 46.9 7.4 25000 240 290'; LOW='start air 46.9 7.4 9000 240 230'; GATE='start gate LSZH 28 E43 LSGG'; AP='ap/cmd/ap1=1 ap/cmd/athr=1 controls/tla-1=0.7 controls/tla-2=0.7'; case $AC in a34*|a380*) AP="$AP controls/tla-3=0.7 controls/tla-4=0.7";; esac
run(){ printf 'norender\n%s\nutc 12\nwx %s\ncalm\n1 ctlaudit %s\n' "$2" "$3" "$4" > $L/aud_$1.txt; tools/norun.sh $L/aud_$1.txt 1200 > $L/aud_$1.log 2>&1; echo "$1 $(grep -c '^CTL' $L/aud_$1.log) $(tail -1 $L/aud_$1.log | cut -c1-80)"; }
if [ "$1" = boeing ]; then      # special situations of the Boeings; first: AC=<type> SKY_ALL_AIRCRAFT=1 sh tests/controls/audit.sh base
NE=2; case $AC in b727*) NE=3;; b747*) NE=4;; esac; case $AC in b747*) AP="$AP controls/tla-3=0.7 controls/tla-4=0.7";; b727*) AP="$AP controls/tla-3=0.7";; esac
n=1; while [ $n -le $NE ]; do run bfire$n "$AIR" Fair "14 14 agent-eng-$n $AP fail/fire-$n=1 controls/ovhd/fire-eng-$n=1"; n=$((n+1)); done
run bfireapu "$GATE" Fair "20 14 agent-apu fail/apu-fire=1 controls/ovhd/fire-apu=1"
run bjett1 "$AIR" Fair "8 14 jett $AP controls/ovhd/jett-arm=1"
run bjett2 "$AIR" Fair "8 14 jett $AP controls/ovhd/jett-active=1"
run bjett3 "$AIR" Fair "8 40 remain $AP controls/ovhd/jett-arm=1 controls/ovhd/jett-active=1"
run bpress "$AIR" Fair "14 30 cab- $AP controls/ovhd/cab-alt-man=1 controls/ovhd/cab-vs-man=1"
run bevac "$GATE" Fair "4 4 horn controls/ovhd/evac=1"
run bgear "start final LSZH 14 1.2" Fair "5 9 ear controls/gear=0 controls/flaps=2"
run bflap "start final LSZH 14 0.8" Fair "5 7 lap controls/gear=1 controls/flaps=1"
run bgs "start final LSZH 14 2" Fair "8 10 gs-off controls/pitch=-0.25"
run bterr "start air 46.66 7.83 9000 124 280" Fair "24 14 terr"
run bbank "$AIR" Fair "8 10 bank $AP ap/cmd/b-hdgsel=1 ap/cmd/hdg-pull=1 ap/target-hdg-deg=60"
run baltf "$LOW" Fair "4 14 alt controls/alt-flaps-arm=1"
run bwx "$AIR" Thunderstorm "8 6 wx $AP controls/efis-l-wx=1 controls/efis-r-wx=1 @traffic=6"
run balrt "$AIR" Fair "12 14 $AP fail/hyd-green=1 fail/gen-1=1"
fi
if [ "$1" = special ] || [ "$1" = all ]; then
run fire1 "$AIR" Fair "14 14 agent-eng-1 $AP fail/fire-1=1 @Pb_Fire_ENG1=1"
run fire2 "$AIR" Fair "14 14 agent-eng-2 $AP fail/fire-2=1 @Pb_Fire_ENG2=1"
case $AC in a34*|a380*) for n in 3 4; do run fire_e$n "$AIR" Fair "14 14 agent-eng-$n $AP fail/fire-$n=1 @Pb_Fire_ENG$n=1"; done;; esac
run fire3 "$GATE" Fair "20 14 agent-apu fail/apu-fire=1 @Pb_Fire_APU=1"
run bat "$GATE dark" Fair "4 14 bat- controls/ovhd/bat-1-off=0 controls/ovhd/bat-2-off=0 controls/ovhd/bat-e1-off=0 controls/ovhd/bat-e2-off=0"
run press "$AIR" Fair "14 30 cab- $AP controls/ovhd/cab-alt-man=1 controls/ovhd/cab-vs-man=1"
run rmpa "$GATE" Fair "4 3 rmp @Rmp1_HF=1 @Rmp1_K1=1 @Rmp2_HF=1 @Rmp2_K1=1"
run hyd "$AIR" Fair "8 14 hyd- $AP controls/ovhd/hyd-g-eng1-off=1 controls/ovhd/hyd-g-eng2-off=1 controls/ovhd/hyd-y-eng1-off=1 controls/ovhd/hyd-y-eng2-off=1"
run defog "$GATE" Winter "60 60 defog"
run trim "$AIR" Fair "8 8 rudder-trim $AP controls/rudder-trim-deg=5"
run evac "$GATE" Fair "4 4 horn controls/ovhd/evac=1"
run oxy "$AIR" Fair "30 30 oxy $AP fail/decompression=1"
run alt1 "$AIR" Fair "8 4 target-alt $AP"
run alt2 "$AIR" Fair "8 4 target-alt $AP @Knob_FcuAltRing=1"
run nws "start ground 47.4582 8.5555 1416 275 12" Fair "3 6 nws controls/rudder=0.8"
fi
if [ "$1" = alert ] || [ "$1" = all ]; then
run alrt "$AIR" Fair "12 14 $AP fail/hyd-green=1 fail/gen-1=1"
run clrd "$AIR" Fair "20 14 ecam $AP fail/gen-1=1 fail/pack-2=1 @Pb_Clr=1 @Pb_Clr=1"
run storm "$AIR" Thunderstorm "8 14 $AP controls/efis-l-wx=1 controls/efis-r-wx=1 controls/surv-wxr-auto=1 @traffic=6"
fi
if [ "$1" = base ] || [ "$1" = all ]; then
run gate "$GATE" Fair "20 14" &
run rwy "start runway LSZH 28 LSGG" Fair "6 14" &
run crz "$AIR" Fair "8 14 $AP" &
run app "start final LSZH 14 9" Fair "8 14 $AP" &
wait
fi
.venv/bin/python tests/controls/report.py dead | cut -c1-160
