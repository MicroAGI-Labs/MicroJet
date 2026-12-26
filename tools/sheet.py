# several pictures on one sheet, to look at them together: tools/sheet.py <columns> <width of each> <out.png> <in.png> …
import sys
from PIL import Image
n,w,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; I=[Image.open(p).convert('RGB') for p in sys.argv[4:]]
I=[i.resize((w,round(i.height*w/i.width)),Image.LANCZOS) for i in I]; h=max(i.height for i in I); r=(len(I)+n-1)//n
o=Image.new('RGB',(n*(w+8)-8,r*(h+8)-8),(40,40,40))
for k,i in enumerate(I): o.paste(i,(k%n*(w+8),k//n*(h+8)))
o.save(out)
