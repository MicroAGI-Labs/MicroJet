# how much a series of pictures changes from one to the next: steps.py <prefix> <n>   an even movement gives even figures, a jump stands out (prints the largest against the middle one)
import sys
import numpy as np
from PIL import Image
p,n=sys.argv[1],int(sys.argv[2]);F=[np.asarray(Image.open(f'{p}{i}.png').convert('L').resize((400,250)),float) for i in range(n)]
d=[abs(a-b).mean() for a,b in zip(F,F[1:])];m=float(np.median(d));print(f'{p}: middle {m:.3f}  largest {max(d):.3f} at {d.index(max(d))+1} ({max(d)/m:.2f} times)  '+' '.join(f'{x:.2f}' for x in d))
