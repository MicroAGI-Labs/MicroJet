import sys; from PIL import Image
i,o,x,y,w,h,s=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:8]); im=Image.open(i).convert('RGB').crop((x,y,x+w,y+h)); im.resize((w*s,h*s),Image.NEAREST).save(o)
