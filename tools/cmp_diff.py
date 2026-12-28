# how far two sets of pictures (shots/cmp/<a>_*.png, <b>_*.png) are apart: mean and largest difference, share of points more than 2 and 8 steps of 255 apart. usage: cmp_diff.py old new
import sys,glob,os
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
a,b=sys.argv[1:3];d='shots/cmp/'
for p in sorted(glob.glob(d+a+'_*.png')):
    q=d+b+p[len(d)+len(a):]
    if not os.path.exists(q):continue
    A=np.asarray(Image.open(p).convert('RGB')).astype(int);B=np.asarray(Image.open(q).convert('RGB')).astype(int);D=abs(A-B).max(2)
    print(f"{os.path.basename(p):22s} mean {D.mean():.3f}  max {D.max():3d}  >2: {100*(D>2).mean():.3f} %  >8: {100*(D>8).mean():.3f} %  brightness {A.mean():.2f} {B.mean():.2f}")
