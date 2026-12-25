# compares shots/cmp/<a>_*.png with <b>_*.png: mean brightness, mean difference, fine-grain noise; writes side-by-side sheets. usage: cmp_pics.py old new [names...]
import sys,glob,os
from PIL import Image,ImageChops,ImageFilter,ImageStat
Image.MAX_IMAGE_PIXELS=None
a,b=sys.argv[1:3];d='shots/cmp/'
for p in sorted(glob.glob(d+a+'_*.png')):
    n=os.path.basename(p)[len(a)+1:-4]
    if sys.argv[3:] and n not in sys.argv[3:]:continue
    q=d+b+'_'+n+'.png'
    if not os.path.exists(q):continue
    A=Image.open(p).convert('RGB');B=Image.open(q).convert('RGB')
    def noise(I):
        g=I.convert('L');return ImageStat.Stat(ImageChops.difference(g,g.filter(ImageFilter.MedianFilter(3)))).mean[0]
    D=ImageChops.difference(A.filter(ImageFilter.BoxBlur(3)),B.filter(ImageFilter.BoxBlur(3)))
    print(f"{n:14s} mean {ImageStat.Stat(A.convert('L')).mean[0]:6.1f} {ImageStat.Stat(B.convert('L')).mean[0]:6.1f}  diff(blurred) {sum(ImageStat.Stat(D).mean)/3:5.2f}  grain {noise(A):.2f} {noise(B):.2f}")
    W,H=A.size;S=Image.new('RGB',(W,H//2*1+0));S.paste(A.resize((W//2,H//2),Image.LANCZOS),(0,0));S.paste(B.resize((W//2,H//2),Image.LANCZOS),(W//2,0));S.save(d+'cmp_'+n+'.png')
