#!/bin/sh
# pictures of the system pages of an aircraft as its flight model feeds them:  tools/sdpages.sh <aircraft id> <out.png> <pages, e.g. 1,6,7> [property=value ...]
cd "$(dirname "$0")/.." || exit 1; id=$1; out=$2; pg=$3; shift 3; T=$(mktemp -d); ./build/fdm/fdm_test --dir=aircraft/$id --bus "" > $T/bus.txt; ./build/avionics/avionics_test --bus $T/bus.txt $T/p ECAM $pg "$@"
.venv/bin/python - "$out" $(echo $pg | tr ',' '\n' | sed "s#^#$T/p#; s#\$#.png#") <<'P'
import sys; from PIL import Image
im=[Image.open(p).convert('RGB') for p in sys.argv[2:]]; c=min(4,len(im)); w,h=1024,1280; r=(len(im)+c-1)//c; o=Image.new('RGB',(c*w,r*h))
for i,m in enumerate(im): o.paste(m.crop((0,0,w,h)),(i%c*w,i//c*h))
o.resize((o.width*5//8,o.height*5//8),Image.LANCZOS).save(sys.argv[1])
P
rm -rf "$T"
