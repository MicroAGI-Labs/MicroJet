"""Only the lettering sheets, quickly: arts.py <folder> [px per mm]    writes every panel picture (reduced) for a look at the layout."""
import sys; from lay737 import *
import main737,ovh737,ped737
from PIL import Image
main737.build(); ped737.build(); ovh737.build(); import shell737; [shell737.ledge(a,b) or shell737.breakers(a,b) for a,b in shell737.SDS]; d=sys.argv[1]; k=float(sys.argv[2]) if len(sys.argv)>2 else 4.; os.makedirs(d,exist_ok=True)
for p in panels: a=np.asarray(p.S.makeImageSnapshot().convert(colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kUnpremul_AlphaType))[...,:3]; im=Image.fromarray(a); im.resize((int(p.w*k),int(p.h*k)),Image.LANCZOS).save(f'{d}/{p.name}.png')
print('annunciator sheet to line',LIT.y+LIT.row,'of',LIT.H)
