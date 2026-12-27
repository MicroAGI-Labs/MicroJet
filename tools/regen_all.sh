#!/bin/zsh
# makes all 18 flight models anew from their generators and merges them into aircraft.json; prints only what failed
cd "${0:h}/.."; mkdir -p logs; PY=.venv/bin/python
nice $PY aircraft/a350-900/fdm/tools/gen_model.py > logs/gen_a359.txt 2>&1 || echo "gen a350-900 FAILED"
for t in a330-200 a330-300 a330-800 a330-900 a340-200 a340-300 a340-500 a340-600 a380-800; do nice $PY aircraft/common/airbus/gen_fdm.py $t > logs/gen_$t.txt 2>&1 || echo "gen $t FAILED" & done; wait
nice $PY aircraft/common/airbus/gen_a351.py > logs/gen_a351.txt 2>&1 || echo "gen a351 FAILED"
for t in b727-200 b737-800 b777-300er b787-9 b757-200 b767-300er b747-400; do nice $PY aircraft/common/boeing/gen_fdm.py $t > logs/gen_$t.txt 2>&1 || echo "gen $t FAILED" & done; wait
for d in aircraft/*/fdm/fdm.json; do $PY tools/merge_aircraft.py ${d:h:h} > /dev/null || echo "merge ${d:h:h} FAILED"; done
