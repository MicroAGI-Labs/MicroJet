#!/bin/zsh
# Versioned copy of everything that belongs to the flight models (sources, generators, numbers, tests; no pictures), for work on the physics in several places at once:
#   tools/fx_make.sh            makes build/fx/base (a git repository with branch main) from the present files
#   tools/fx_make.sh w1 [w2 ..] makes working copies build/fx/w1 ... on branches of the same names, ready to build (build/fdm in each)
cd "${0:h}/.."; P=$PWD; B=$P/build/fx/base
if [[ $# = 0 ]]; then
  [[ -d $B/.git ]] && { echo "exists already: $B"; exit 1; }
  mkdir -p $B; { find src tests -type f -size -4000k; find tools -maxdepth 1 -type f; find aircraft -type f \( -name "*.json" -o -name "*.xml" -o -name "*.csv" -o -name "*.py" -o -name "*.md" -o -name "*.npz" -o -name "*.txt" -o -name "*.dat" \) -size -3000k; echo CLAUDE.md; find docs -name "*.md"; } | grep -v "__pycache__\|/shots/" > $P/build/fx/files.txt
  tar -cf - -T $P/build/fx/files.txt | tar -xf - -C $B; cd $B; printf 'build\ndata\nthird_party\n.venv\nlogs\n__pycache__\nassets\nshots\n' > .gitignore; git init -q -b main; git add -A; git -c user.name=fx -c user.email=fx@localhost commit -q -m "present state"; git log --oneline | head -1; git ls-files | wc -l; exit
fi
for w in $*; do cd $B; git worktree add -q -b $w ../$w; cd ../$w; for l in data third_party .venv assets; do ln -s $P/$l $l; done; mkdir -p build logs; ln -s $P/build/jsbsim build/jsbsim; ln -s $P/build/shadertest build/shadertest; $P/.venv/bin/cmake -S tests/fdm -B build/fdm -G Ninja -DCMAKE_MAKE_PROGRAM=$P/.venv/bin/ninja > logs/cmake.log 2>&1 || tail -3 logs/cmake.log; echo "$w ready"; done
