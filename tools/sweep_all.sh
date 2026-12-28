#!/bin/zsh
# Measures all 18 flight models (weights, flaps, heights, speeds) into a folder, one file per type:  tools/sweep_all.sh <folder> [types...]   ~2 min per type, J at a time (default 4); compare with tools/sweep_cmp.py
cd "${0:h}/.."; O=$1; shift; mkdir -p $O; L=($*); [[ ${#L} = 0 ]] && L=(a330-200 a330-300 a330-800 a330-900 a340-200 a340-300 a340-500 a340-600 a350-900 a350-1000 a380-800 b727-200 b737-800 b747-400 b757-200 b767-300er b777-300er b787-9)
for t in $L; do while [[ $(jobs -r | wc -l) -ge ${J:-4} ]]; do sleep .5; done; (nice -n 12 ${FDMT:-build/fdm/fdm_test} --dir=aircraft/$t --sweep 2>/dev/null > $O/$t.txt.part; mv $O/$t.txt.part $O/$t.txt) & done; wait; wc -l $O/*.txt | tail -1
