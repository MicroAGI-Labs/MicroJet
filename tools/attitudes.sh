#!/bin/zsh
# pitch attitude of every type on a 3 deg approach at its maximum landing weight (VLS + 5 kt, CONF FULL) against the target in specs.py:  tools/attitudes.sh
cd "${0:h}/.." || exit 1
.venv/bin/python - <<'P' | while read t w v a; do ( echo "$t $(taskpolicy -b ./build/fdm/fdm_test --dir=aircraft/$t --pitch-n1 $w $v | tail -1)   target $a" ) & done; wait
import sys; sys.path.insert(0, "aircraft/common/airbus")
from specs import SPEC
for t, p in SPEC.items(): print(t, p["vapp"][1] / 1000, p["vapp"][0] + 5, p["att"][0])
print("a350-900 207 145 3.0..4.0(FCOM)")
P
