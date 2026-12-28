#!/bin/zsh
# Merges branches of tools/fx_make.sh into the working copy build/fx/m: conflicts in made files are left to the generators, the others are merged word by word (tools/tokmerge.py)
cd "${0:h}/.."; W=build/fx/m; G=(git -C $W -c user.name=fx -c user.email=fx@localhost)
for b in $*; do echo "== $b"; $G merge -q --no-edit $b > logs/fx_merge.log 2>&1
  git -C $W diff --name-only --diff-filter=U | while read f; do case $f in *aircraft.json|*/fdm/fdm.json|*/fdm/*.xml|*/published.json|*/takeoff.json|*/fdm/engines/*|*/fdm/SOURCES.md) [[ $f = *a350-900/fdm/fdm.json || $f = *a350-900/fdm/SOURCES.md ]] || { git -C $W checkout -q --theirs -- $f; git -C $W add $f; echo "  made file, theirs: $f"; continue; };; esac
    if .venv/bin/python tools/tokmerge.py $W $f; then git -C $W add $f; else echo "  OPEN $f"; fi; done
  U=$(git -C $W diff --name-only --diff-filter=U); [[ -n $U ]] && { echo "left: $U"; exit 1; }; [[ -f $(git -C $W rev-parse --git-path MERGE_HEAD) ]] && $G commit -q --no-edit; git -C $W log --oneline | head -1; done
