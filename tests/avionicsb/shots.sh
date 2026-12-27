#!/bin/sh
# Pictures of the Boeing screens without a window, sound or graphics chip: tests/avionicsb/shots.sh [situation|all] [screen|all] [property=value ...]
# writes shots/bo/disp/<situation>_<screen>.png and prints how long drawing takes; KEYS="1:LEGS,1:L2,1:L1,1:EXEC" presses keys of the CDUs first, TEXT=1 prints their lines, SUITE=b737ng, AC=b737-800; SUITE=b777, b787, b747, b757 or b727 for those types, with AC=b767-300er the 767 (pictures in shots/bo/disp/b777 ...)
# tests/avionicsb/shots.sh pages = every mode of the navigation display, the systems page and every page of the CDU (nd_*.png, sys.png, cdu_*.png)
# situations: gate start takeoff climb cruise descent ils engfail stall windshear failed
cd "$(dirname "$0")/../.." || exit 1; [ "$SUITE" = b757 ] && AC="${AC:-b757-200}" && case $AC in b767*) BASE=--base=tests/avionicsb/bus767.txt; OUT="${OUT:-shots/bo/disp/b767}";; *) BASE=--base=tests/avionicsb/bus757.txt; OUT="${OUT:-shots/bo/disp/b757}";; esac; [ "$SUITE" = b727 ] && AC="${AC:-b727-200}" && BASE=--base=tests/avionicsb/bus727.txt && OUT="${OUT:-shots/bo/disp/b727}"; [ "$SUITE" = b747 ] && AC="${AC:-b747-400}" && BASE=--base=tests/avionicsb/bus747.txt && OUT="${OUT:-shots/bo/disp/b747}"; [ "$SUITE" = b777 ] && AC="${AC:-b777-300er}" && BASE=--base=tests/avionicsb/bus777.txt && OUT="${OUT:-shots/bo/disp/b777}"; [ "$SUITE" = b787 ] && AC="${AC:-b787-9}" && BASE=--base=tests/avionicsb/bus787.txt && OUT="${OUT:-shots/bo/disp/b787}"; O="${OUT:-shots/bo/disp}"; mkdir -p "$O" build/avb logs
[ -f build/avb/build.ninja ] || .venv/bin/cmake -S tests/avionicsb -B build/avb -G Ninja -DCMAKE_MAKE_PROGRAM="$PWD/.venv/bin/ninja" > logs/avb_cmake.log 2>&1 || { tail -5 logs/avb_cmake.log; exit 1; }
nice .venv/bin/ninja -C build/avb -j4 > logs/avb_build.log 2>&1 || { grep -E 'error|FAILED' logs/avb_build.log | head -20; echo "BUILD FAILED"; exit 1; }
T=./build/avb/avionicsb_test
if [ "$1" = pages ]; then
  X=build/avb/one; mkdir -p "$X"; e() { o=$1; s=$2; c=$3; k=$4; shift 4; nice $T "$X" "$s" "$c" $BASE --suite="${SUITE:-b737ng}" --dir="aircraft/${AC:-b737-800}" --keys="$k" "$@" > /dev/null && cp "$X/${s}_$c.png" "$O/$o.png"; }
  if [ "$SUITE" = b727 ]; then
    e dme_none cruise DME_L "" pos/lat-deg=20; for q in climb:IDENT:1:INITREF,1:L6,1:L1 gate:TAKEOFF:1:L6,1:L4 gate:THRUSTLIM:1:THRLIM climb:LEGS:1:LEGS ils:APPREF:1:INITREF; do s=${q%%:*}; n=${q#*:}; k=${n#*:}; n=${n%%:*}; e "cdu_$n" "$s" CDU_1 "$k"; done; ls "$O" | wc -l; exit 0
  fi
  if [ "$SUITE" = b757 ]; then
    for q in eng:1 stat:2 elec:3 air:6 perf:9; do e "lo_${q%:*}" climb DU_LO "" b/mfd/c=${q#*:}; e "lo_fail_${q%:*}" engfail DU_LO "" b/mfd/c=${q#*:}; done; e lo_start start DU_LO "" b/mfd/c=1; e eicas_compact engfail DU_UP "" sys/elec/ac-2=0; e sei climb SEI "" b/sei/on=1; e adi_fastslow climb ADI_L "" cfg/eadi-tape=0
    l=controls/efis-l; e hsi_ils ils HSI_L "" $l-mode=0; e hsi_ils_full ils HSI_L "" $l-mode=0 b/efis/l/ctr=1; e hsi_vor climb HSI_L "" $l-mode=1 $l-brg1=1 $l-brg2=-1; e hsi_vor_full climb HSI_L "" $l-mode=1 $l-brg1=1 b/efis/l/ctr=1; e hsi_plan climb HSI_L 1:LEGS $l-mode=4 $l-range=80; e hsi_terr descent HSI_L "" $l-terr=1 $l-range=40; e hsi_wx cruise HSI_L "" $l-wx=1 $l-range=40
    while read -r s n k; do e "cdu_$n" "$s" CDU_1 "$k"; done <<'L'
climb IDENT 1:INITREF,1:L6,1:L1
gate INDEX 1:L6
gate PERF 1:L6,1:L3
gate THRUSTLIM 1:THRLIM
climb THRUSTLIM_AIR 1:THRLIM
gate TAKEOFF 1:L6,1:L4
climb RTE 1:RTE
climb LEGS 1:LEGS
climb DIRINTC 1:DIRINTC
climb DIRECT 1:DIRINTC,1:F,1:R,1:I,1:L6
climb CLB 1:CLB
cruise CRZ 1:CRZ
descent DES 1:DES
cruise PROG 1:PROG
ils APPREF 1:INITREF
L
    ls "$O" | wc -l; exit 0
  fi
  if [ "$SUITE" = b747 ]; then
    i=0; for n in eng stat elec hyd fuel air door gear; do i=$((i + 1)); e "lo_$n" climb DU_LO "" b/mfd/c=$i; e "lo_fail_$n" engfail DU_LO "" b/mfd/c=$i; done; e eicas_compact engfail DU_UP "" b/du/lwr-l=2
  fi
  if [ "$SUITE" = b787 ]; then
    i=1; for n in stat elec hyd fuel air door gear fctl; do i=$((i + 1)); e "mfd_$n" climb DU_LO "" b/mfd/3=$i; e "mfd_fail_$n" engfail DU_LO "" b/mfd/3=$i; done
    e info_chkl gate DU_LO "" b/mfd/3=16 b/mfd/4=11; e comm climb DU_LO "" b/mfd/3=12 b/mfd/4=13; e eicas_second engfail DU_IL "" b/eicas/second=1; e nd_wide cruise DU_IR "" b/mfd/5=13 b/mfd/6=13; e nd_terr descent DU_IL "" controls/efis-l-terr=1
    for i in 0 1 2 3 4 5; do e "tcp_$i" climb TCP_1 "" b/tcp/1/page=$i; done; e hud_flare ils HUD_L "" pos/ra-ft=34 pos/agl-m=12 nav/ils/dist-nm=.3 "ap/ann/vert='FLARE" pos/alt-ind-ft=1450; e hud_upset stall HUD_R "" att/pitch-deg=38 att/roll-deg=62
    ls "$O" | wc -l; exit 0
  fi
  l=controls/efis-l; e nd_app ils DU_IL "" $l-mode=0; e nd_app_ctr ils DU_IL "" $l-mode=0 b/efis/l/ctr=1; e nd_vor climb DU_IL "" $l-mode=1 $l-brg1=1 $l-brg2=-1; e nd_vor_ctr climb DU_IL "" $l-mode=1 $l-brg1=1 b/efis/l/ctr=1; e nd_pln climb DU_IL 1:LEGS $l-mode=4 $l-range=80
  e nd_map_ctr cruise DU_IL "" b/efis/l/ctr=1 $l-range=80; e nd_terr descent DU_IL "" $l-terr=1 $l-range=40; e nd_wx cruise DU_IL "" $l-wx=1 $l-range=40; e sys climb DU_LO "" b/mfd/sys=1; e eng_lower climb DU_LO "" b/mfd/eng=1
  if [ "$SUITE" = b777 ] || [ "$SUITE" = b747 ]; then
    [ "$SUITE" = b747 ] || for z in 1; do i=0; for n in eng stat elec hyd fuel air door gear fctl cam chkl comm; do i=$((i + 1)); e "mfd_$n" climb DU_LO "" b/mfd/c=$i; e "mfd_fail_$n" engfail DU_LO "" b/mfd/c=$i; done; e eicas_compact engfail DU_UP "" b/eicas/compact=1; done; e nd_true cruise DU_IL "" controls/true-mag=1; e pfd_true cruise DU_OL "" controls/true-mag=1 b/efis/l/fpv=1
    while read -r s n k; do e "cdu_$n" "$s" CDU_1 "$k"; done <<'L'
climb IDENT 1:INITREF,1:L6,1:L1
climb INDEX 1:INITREF,1:L6
gate POSINIT 1:L6,1:L2
gate PERF 1:L6,1:L3
gate THRUSTLIM 1:L6,1:L4
climb THRUSTLIM_AIR 1:INITREF,1:L6,1:L4
gate TAKEOFF 1:L6,1:L5
gate TAKEOFF2 1:L6,1:L5,1:NEXT
climb RTE 1:RTE
climb DEPARR 1:DEPARR
climb LEGS 1:LEGS
climb LEGS_MOD 1:LEGS,1:L2,1:L1
climb HOLD 1:HOLD,1:F,1:R,1:I,1:L6
climb VNAV_CLB 1:VNAV
climb VNAV_CRZ 1:VNAV,1:NEXT
descent VNAV_DES 1:VNAV
cruise PROG 1:PROG
climb FIX 1:FIX,1:F,1:R,1:I,1:L1
ils APPREF 1:INITREF
ils NAVRAD 1:NAVRAD
cruise ALTN 1:ALTN
climb FMCCOMM 1:FMCCOMM
climb MENU 1:MENU
L
    ls "$O" | grep -cE '^(nd|cdu|mfd|eicas|pfd)_'; exit 0
  fi
  while read -r s n k; do e "cdu_$n" "$s" CDU_1 "$k"; done <<'L'
climb IDENT 1:INITREF,1:L6,1:L1
gate POSINIT 1:L6,1:L2
gate PERF 1:L6,1:L3
gate N1LIMIT 1:N1LIMIT
gate TAKEOFF 1:L6,1:L4
climb RTE 1:RTE
climb RTE2 1:RTE,1:NEXT
climb DEPARR 1:DEPARR
climb ARR 1:DEPARR,1:R2
climb LEGS 1:LEGS
climb LEGS_MOD 1:LEGS,1:L2,1:L1
climb HOLD 1:HOLD,1:F,1:R,1:I,1:L6
climb CLB 1:CLB
cruise CRZ 1:CRZ
descent DES 1:DES
cruise PROG 1:PROG
cruise PROG2 1:PROG,1:NEXT
climb FIX 1:FIX,1:F,1:R,1:I,1:L1,1:1,1:8,1:0,1:SLASH,1:2,1:0,1:L2
ils APPREF 1:INITREF
climb NAVDATA 1:INITREF,1:L6,1:R1,1:W,1:I,1:L,1:L1
climb NAVSTAT 1:PROG,1:R6
cruise ALTN 1:INITREF,1:L6,1:R2
climb MENU 1:MENU
L
  ls "$O" | grep -cE '^(nd|cdu|sys|eng)_?'; exit 0
fi
S="${1:-all}"; C="${2:-all}"; [ $# -gt 0 ] && shift; [ $# -gt 0 ] && shift
nice $T "$O" "$S" "$C" $BASE --suite="${SUITE:-b737ng}" --dir="aircraft/${AC:-b737-800}" --keys="$KEYS" ${TEXT:+--text} "$@"
