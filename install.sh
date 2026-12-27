#!/bin/bash
# Installs MicroJet: https://github.com/MicroAGI-Labs/MicroJet
#   curl -fsSL https://raw.githubusercontent.com/MicroAGI-Labs/MicroJet/main/install.sh | bash
#   ... | bash -s -- --small           2.3 GB instead of 11: every aircraft in full, sharp runways, simple land everywhere else (also what goes on a phone)
#   ... | bash -s -- --alps            the whole scenery (28 GB more detail: all of Switzerland and its neighbours) instead of Zurich and Geneva
#   ... | bash -s -- --dir ~/Games/MicroJet      another folder (default: ~/MicroJet)
# Nothing is written outside that folder. Run it again to continue an interrupted download or to update. To remove the game, delete the folder.
set -euo pipefail
BASE=${MICROJET_BASE:-https://github.com/MicroAGI-Labs/MicroJet/releases/latest/download}; DIR=$HOME/MicroJet; WORLD=; ONLY=
while [ $# -gt 0 ]; do case $1 in --alps) WORLD=alps ;; --small) WORLD=small ;; --starter) WORLD=starter ;; --dir) DIR=$2; shift ;; --assets-only) ONLY=1 ;; *) echo "unknown option $1"; exit 2 ;; esac; shift; done
stop() { echo "MicroJet: $1" >&2; exit 1; }
[ "$(uname -s)" = Darwin ] || stop "this game runs on macOS only."
[ "$(uname -m)" = arm64 ] || stop "this game needs a Mac with Apple silicon (M1 or newer)."
[ "$(sw_vers -productVersion | cut -d. -f1)" -ge 15 ] || stop "this game needs macOS 15 or newer."
mkdir -p "$DIR/.download"; cd "$DIR"; curl -fsSL "$BASE/parts.txt" -o .download/parts.txt || stop "the list of files could not be loaded. Is there an internet connection?"
touch .download/done; [ -n "$WORLD" ] || { WORLD=starter; grep -q '^small-' .download/done && WORLD=small; }                          # without an option: what is there already
want() { awk -v w="$WORLD" -v o="$ONLY" '($1 ~ "^core-" && w != "small") || $1 ~ "^" w "-" || ($1 ~ "^app" && o == "") {print}' .download/parts.txt; }
grep -q "^$WORLD-" .download/parts.txt || stop "this scenery cannot be downloaded yet. Run the command without --alps for Zurich and Geneva."
todo=$(want | while read -r n s h; do grep -qxF "$n $h" .download/done || echo "$n $s $h"; done)
if [ "$WORLD" = starter ] && grep -q '^alps-' .download/done; then echo "The whole scenery is installed already; it stays."; todo=$(echo "$todo" | grep -v '^starter-' || true); fi
if [ "$WORLD" = small ] && grep -q '^core-' .download/done; then echo "A larger version is installed already; it stays."; todo=$(echo "$todo" | grep -v '^small-' || true); fi
[ -n "$todo" ] || { echo "MicroJet is complete and up to date in $DIR"; [ -n "$ONLY" ] || open MicroJet.app; exit 0; }
sum=$(echo "$todo" | awk '{s+=$2} END{printf "%.1f", s/1e9}'); free=$(df -k . | awk 'NR==2{printf "%d", $4/1e6}'); need=$(echo "$todo" | awk '{s+=$2; if($1~/xz$/)s+=$2*3} END{printf "%d", s/1e9+3}')
echo "MicroJet goes to $DIR"; echo "To download: $sum GB. Free on this disk: $free GB."; [ "$free" -gt "$need" ] || stop "about $need GB of free space are needed."
if [ "$WORLD" != small ] && grep -q '^small-' .download/done; then rm -rf data/world data/cache/sizes.txt; find aircraft data/cache -name '*.lz' -delete; sed -i '' '/^small-/d' .download/done; fi   # the larger version replaces the small one
if [ "$WORLD" = alps ] && grep -q '^starter-' .download/done; then rm -rf data/world; sed -i '' '/^starter-/d' .download/done; fi                # the larger scenery replaces the small one
echo "$todo" | while read -r n s h; do [ -n "$n" ] || continue
  echo; echo "$n"; f=.download/$n
  for try in 1 2 3 4 5; do curl -fL --progress-bar -C - -o "$f" "$BASE/$n" && break; [ "$(stat -f %z "$f" 2>/dev/null || echo 0)" = "$s" ] && break; [ $try = 5 ] && stop "the download of $n failed. Run the same command again to continue."; sleep 3; done
  [ "$(shasum -a 256 "$f" | cut -d' ' -f1)" = "$h" ] || { rm -f "$f"; stop "$n arrived damaged. Run the same command again."; }
  tar -xf "$f" -C .; rm -f "$f"; grep -v "^$n " .download/done > .download/done.new || true; mv .download/done.new .download/done; echo "$n $h" >> .download/done
done
echo; echo "Finished. MicroJet is in $DIR"; [ -n "$ONLY" ] || { echo "The first start takes a moment longer: the graphics programs are compiled for your Mac."; open MicroJet.app; }
