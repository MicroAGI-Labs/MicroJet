#!/bin/zsh
# tunes take-off and landing lengths of the family types to the charts of the airport manuals (three at a time, low-power cores; about 10 min each):  tools/family_fit.sh [type ...]
cd "${0:h}/.." || exit 1; cp build/fdm/fdm_test build/fdm/fdm_test_fit; export FDM_TEST=build/fdm/fdm_test_fit
one() { p=cdhl,slip,tmach; [[ $1 == a340* || $1 == a380* ]] && p=cdhl,slip,tmach,clto; .venv/bin/python aircraft/common/airbus/fit_type.py $1 --par $p --rounds ${ROUNDS:-2} --jobs 5 --write > logs/fit_$1.txt 2>&1; echo "$1 $(tail -1 logs/fit_$1.txt | cut -c1-200)"; }
L=("$@"); (( $#L )) || L=(a340-300 a340-600 a380-800 a330-300 a330-900 a330-200 a340-200 a340-500 a330-800)
for i in 1 2 3; do ( for ((k = i; k <= $#L; k += 3)); do one $L[k]; done ) & done; wait
