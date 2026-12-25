# mean of small patches over consecutive frames: tools/flicker.py prefix n x,y [x,y ...]
import sys,numpy as np
from PIL import Image
n=int(sys.argv[2]); A=[np.asarray(Image.open(f'{sys.argv[1]}{i}.png').convert('RGB')).astype(float) for i in range(n)]
for a in sys.argv[3:]:
    x,y=map(int,a.split(',')); print(a,[f'{f[y-6:y+7,x-6:x+7].mean():.2f}' for f in A])
S=np.stack(A).std(0).mean(-1); print('mean temporal std',S.mean().round(3),'p99',np.percentile(S,99).round(2))
