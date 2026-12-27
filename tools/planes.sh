#!/bin/sh
# repeats a random run until it hangs in an aircraft change, then writes down where every thread stands
cd "$(dirname "$0")/.."; export MICROJET_NO_AUDIO=1 MallocScribble=1 MallocPreScribble=1; [ -n "$MOUSE" ] || export MICROJET_TABLET=1
C=logs/sw/planes.txt; L=logs/hang_$1.log; .venv/bin/python -c "
import random; random.seed($1); P='a350-900 a350-1000 a330-200 a330-300 a330-800 a330-900 a340-300 a340-600 a380-800 b727-200 b737-800 b747-400 b757-200 b767-300er b777-300er b787-9'.split(); t=3
for i in range(12): print(t,'plane',random.choice(P)); t+=random.uniform(8,16)
print(t+20,'quit')" > $C
nice -n 8 ./build/${B:-chk}/microjet --uitest "$PWD/$C" > "$L" 2>&1 & P=$!; i=0; s0=0; q=0
while kill -0 $P 2>/dev/null; do sleep 2; i=$((i+2)); s=$(stat -f %z "$L"); if [ "$s" = "$s0" ]; then q=$((q+2)); else q=0; fi; s0=$s
 if [ $q -ge 75 ]; then echo "no output for $q s"; /usr/bin/sample $P 2 -file logs/hang_$1.sample >/dev/null 2>&1; kill $P; exit 1; fi; [ $i -gt 420 ] && { kill $P; exit 2; }; done; wait $P; echo "exit $?"; tail -2 "$L" | cut -c1-120
