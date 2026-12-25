"""Puts halves of cockpit screens next to each other:  .venv/bin/python tools/pages_side.py out.png left|right|full scale a.png b.png ..."""
import sys
from PIL import Image
out, half, k = sys.argv[1], sys.argv[2], float(sys.argv[3]); ims = [Image.open(a).convert("RGB") for a in sys.argv[4:]]; c = [i.crop((0, 0, i.width // 2, i.height)) if half == "left" else i.crop((i.width // 2, 0, i.width, i.height)) if half == "right" else i for i in ims]
o = Image.new("RGB", (sum(i.width for i in c) + 8 * len(c), max(i.height for i in c)), (90, 90, 90)); x = 0
for i in c: o.paste(i, (x, 0)); x += i.width + 8
o.resize((int(o.width * k), int(o.height * k)), Image.LANCZOS).save(out)
