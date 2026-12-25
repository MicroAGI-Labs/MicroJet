# A380 only: situations in which switches that do nothing in the common audit have something to do; then the report over all logs.
# taskpolicy -b nice sh tests/avionics380/audit_extra.sh [names]        first run: AC=a380-800 sh tests/controls/audit.sh all
export AC=a380-800 OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES; L=logs/ctl_$AC; mkdir -p $L; ONLY="$*"; ALL=""
AIR='start air 46.9 7.4 25000 240 290'; GATE='start gate LSZH 28 E43 LSGG'; AP='ap/cmd/ap1=1 ap/cmd/athr=1 controls/tla-1=0.7 controls/tla-2=0.7 controls/tla-3=0.7 controls/tla-4=0.7'; OT='controls/ois-ots-l=0 controls/ois-ots-r=0'
run(){ ALL="$ALL $1"; case " ${ONLY:-$1} " in *" $1 "*) ;; *) return;; esac; printf 'norender\n%s\nutc 12\nwx %s\ncalm\n%s\n1 ctlaudit %s\n' "$2" "$3" "$4" "$5" > $L/aud_$1.txt; tools/norun.sh $L/aud_$1.txt 900 > $L/aud_$1.log 2>&1; echo "$1 $(grep -c '^CTL' $L/aud_$1.log) $(tail -1 $L/aud_$1.log | cut -c1-80)"; }
run zoit "$AIR" Fair "" "6 3 ovhd/ $AP $OT"                                                                    # OIT shows the state of servers and data links
run zfoot "$AIR" Fair "" "6 3 foot-warmer $AP $OT"
run zvid "$AIR" Fair "" "6 3 video $AP controls/sd-page=16"                                                      # camera picture on the SD
run zdir "$AIR" Fair "" "6 3 mfd- $AP controls/mfd-l-page=7 controls/mfd-r-page=7"                                 # DIR TO
run zini "$AIR" Fair "" "6 3 mfd- $AP controls/mfd-l-page=8 controls/mfd-r-page=8"                                 # INIT
run zmsg "$GATE" Fair "" "4 3 mfd-key @Kc_l_DIR=1 @Kc_l_ENT=1"                                                     # a message to clear: DIR TO is refused on the ground
run zchr "$AIR" Fair "" "6 6 clock $AP @Pb_ClockChr=1"
run zup "$AIR" Fair "" "6 3 mfd-key $AP controls/mfd-l-page=1 controls/mfd-r-page=1 @Kc_l_down=1 @Kc_r_down=1"
run zvd "$AIR" Fair "" "6 3 vd-azim $AP"
run zsrc "$AIR" Fair "" "6 14 -sw $AP controls/ovhd/adr-1-off=1 controls/ovhd/adr-2-off=1 controls/ir-1=0 controls/ir-2=0"
run zjet "$AIR" Fair "fuel 200000" "6 14 jett $AP controls/ovhd/jett-arm=1 controls/ovhd/jett-active=1"
run zjet2 "$AIR" Fair "fuel 200000" "6 14 jett-ac $AP controls/ovhd/jett-arm=1"
run zfuel "$AIR" Fair "fuel 200000" "6 20 fuel $AP"
run zfuel2 "$AIR" Fair "fuel 200000" "6 20 xfeed $AP controls/fuel-xfeed=1"
run zelm "$AIR" Fair "" "8 14 elmu $AP fail/gen-1=1 fail/gen-2=1 fail/gen-3=1"
sed "s/alrt clrd storm/&$ALL/" tests/controls/report.py | .venv/bin/python - dead | cut -c1-160
