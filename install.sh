#!/bin/bash
# Installs MicroJet: https://github.com/MicroAGI-Labs/MicroJet
#   curl -fsSL https://raw.githubusercontent.com/MicroAGI-Labs/MicroJet/main/install.sh | bash
#   ... | bash -s -- --small           2.3 GB instead of 5.5: every aircraft in full, sharp runways, simple land everywhere else (also what goes on a phone)
#   ... | bash -s -- --alps            the whole scenery in full detail, 31 GB: all of Switzerland and its neighbours
#   ... | bash -s -- --standard        back to the normal size, also from an older and larger version
#   ... | bash -s -- --raw             also the models and pictures of the aircraft as they are, 2.8 GB: only for changing them
#   ... | bash -s -- --dir ~/Games/MicroJet      another folder (default: ~/MicroJet)
# Nothing is written outside that folder. Run it again to continue an interrupted download or to update (an update loads only what has changed). To remove the game, delete the folder.
set -euo pipefail
BASE=${MICROJET_BASE:-https://github.com/MicroAGI-Labs/MicroJet/releases/latest/download}; DIR=$HOME/MicroJet; WORLD=; ONLY=; RAW=
while [ $# -gt 0 ]; do case $1 in --alps) WORLD=alps ;; --small) WORLD=small ;; --standard) WORLD=land ;; --starter) WORLD=starter ;; --raw) RAW=1 ;; --dir) DIR=$2; shift ;; --assets-only) ONLY=1 ;; *) echo "unknown option $1"; exit 2 ;; esac; shift; done
stop() { echo "MicroJet: $1" >&2; exit 1; }
[ "$(uname -s)" = Darwin ] || stop "this game runs on macOS only."
[ "$(uname -m)" = arm64 ] || stop "this game needs a Mac with Apple silicon (M1 or newer)."
[ "$(sw_vers -productVersion | cut -d. -f1)" -ge 15 ] || stop "this game needs macOS 15 or newer."
mkdir -p "$DIR/.download"; cd "$DIR"; curl -fsSL "$BASE/parts.txt" -o .download/parts.txt || stop "the list of files could not be loaded. Is there an internet connection?"
D=.download/done; touch $D; has() { grep -q "^$1-" $D; }; forget() { sed -i '' "/^$1-/d" $D; }
ASKED=$WORLD; if [ -z "$WORLD" ]; then WORLD=land; for w in small starter alps; do if has $w; then WORLD=$w; fi; done; fi                          # without an option: what is there already
SETS="$WORLD"; if [ "$WORLD" != small ]; then if [ -n "$RAW" ] || { has core && [ "$ASKED" != land ]; }; then SETS="$SETS core"; else SETS="$SETS planes"; fi; fi
for s in $SETS; do grep -q "^$s-" .download/parts.txt || stop "this version cannot be downloaded right now. Please try again later."; done
want() { awk -v w=" $SETS " '{n=$1; sub(/-.*/,"",n); if(index(w," " n " ")) print}' .download/parts.txt; [ -n "$ONLY" ] || grep '^app-' .download/parts.txt; }            # the app last: the newest flight models are in it
todo=$(want | while read -r n s h; do grep -qxF "$n $h" $D || echo "$n $s $h"; done)
if [ -n "$(echo "$todo" | grep -v '^app-' || true)" ] && [ -z "$ONLY" ] && ! echo "$todo" | grep -q '^app-'; then todo="$todo
$(grep '^app-' .download/parts.txt)"; fi
[ -n "$todo" ] || { echo "MicroJet is complete and up to date in $DIR"; [ -n "$ONLY" ] || open MicroJet.app; exit 0; }
sum=$(echo "$todo" | awk '{s+=$2} END{printf (s<1e8?"%.0f MB":"%.1f GB"), (s<1e8?s/1e6:s/1e9)}'); free=$(df -k . | awk 'NR==2{printf "%d", $4/1e6}'); need=$(echo "$todo" | awk '{s+=$2; if($1~/xz$/)s+=$2*3} END{printf "%d", s/1e9+3}')
echo "MicroJet goes to $DIR"; echo "To download: $sum. Free on this disk: $free GB."; [ "$free" -gt "$need" ] || stop "about $need GB of free space are needed."
swap() {   # just before the first new part is unpacked: scenery of another kind goes away, and so do aircraft of the small version
  [ "$WORLD" != small ] || { forget planes; forget core; }   # it brings its own
  for w in small starter alps land; do if [ "$w" != "$WORLD" ] && has $w; then rm -rf data/world; forget $w; if [ "$w" = small ]; then rm -rf data/cache; [ ! -d aircraft ] || find aircraft -name '*.lz' -delete; fi; fi; done
}
echo "$todo" > .download/todo; first=1
while read -r n s h; do [ -n "$n" ] || continue
  echo; echo "$n"; f=.download/$n
  for try in 1 2 3 4 5; do curl -fL --progress-bar -C - -o "$f" "$BASE/$n" && break; [ "$(stat -f %z "$f" 2>/dev/null || echo 0)" = "$s" ] && break; [ $try = 5 ] && stop "the download of $n failed. Run the same command again to continue."; sleep 3; done
  [ "$(shasum -a 256 "$f" | cut -d' ' -f1)" = "$h" ] || { rm -f "$f"; stop "$n arrived damaged. Run the same command again."; }
  case $n in app-*) ;; *) [ -z "$first" ] || { swap; first=; } ;; esac
  tar -xf "$f" -C .; rm -f "$f"; grep -v "^$n " $D > $D.new || true; mv $D.new $D; echo "$n $h" >> $D
done < .download/todo
# what is there twice, packed and as it was, is needed only once
if [ -f data/cache/sizes.txt ] && ! echo "$SETS" | grep -q core; then
  find aircraft data/cache -name '*.lz' | while read -r f; do rm -f "${f%.lz}"; done; forget core
  while read -r _ f; do case $f in *..*|/*) ;; aircraft/*|data/cache/*) rm -f "$f" ;; esac; done < data/cache/sizes.txt
elif echo "$SETS" | grep -q core; then find aircraft data/cache -name '*.lz' -delete; rm -f data/cache/sizes.txt; forget planes; fi
echo; echo "Finished. MicroJet is in $DIR"; [ -n "$ONLY" ] || { echo "The first start takes a moment longer: the graphics programs are compiled for your Mac."; open MicroJet.app; }
