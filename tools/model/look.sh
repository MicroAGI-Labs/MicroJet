# look.sh script prefix count cols [aircraft] : runs and makes a sheet
MICROJET_NO_AUDIO=1 ./build/main/microjet ${5:+--aircraft} ${5:+"$5"} --script $1 2>&1 | grep -E "log|controls/|failed|ERR|=" | head -4
.venv/bin/python - $2 $3 $4 <<'P'
import os,sys
from PIL import Image
p,n,c=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); w=1920//c; h=w*9//16; W=Image.new('RGB',(1920,(n+c-1)//c*h))
for i in range(n): W.paste(Image.open(f'shots/{p}{i+1}.png').convert('RGB').resize((w,h),Image.LANCZOS),(i%c*w,i//c*h))
W.save(os.environ['TMPDIR']+f'/{p}.jpg',quality=90)
P
