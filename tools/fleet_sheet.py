#!/usr/bin/env python3
"""The picture of the whole fleet in the README from shots/fleet/<type>_a.jpg (made by tools/fleet.sh): tools/fleet_sheet.py [out.jpg]"""
import sys
from PIL import Image,ImageDraw,ImageFont
T=[('a350-900','A350-900'),('a350-1000','A350-1000'),('a350-900-shift','A350-900 Shift'),
   ('a330-200','A330-200'),('a330-300','A330-300'),('a330-800','A330-800neo'),('a330-900','A330-900neo'),
   ('a340-200','A340-200'),('a340-300','A340-300'),('a340-500','A340-500'),('a340-600','A340-600'),
   ('a380-800','A380-800'),('b727-200','727-200'),('b737-800','737-800'),('b747-400','747-400'),
   ('b757-200','757-200'),('b767-300er','767-300ER'),('b777-300er','777-300ER'),('b787-9','787-9')]
W,G,N=1936,8,4; w=(W-G*(N-1))//N; h=round(w/2.3); o=Image.new('RGB',(W,5*h+4*G),'white'); d=ImageDraw.Draw(o)
font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',19,index=1); slot=0
for t,name in T:
    im=Image.open(f'shots/fleet/{t}_a.jpg').convert('RGB'); k=2 if t=='a350-900' else 1; tw=w*k+G*(k-1); ih=im.height
    ch=ih*(.50 if k>1 else .60); cw=ch*tw/h
    if cw>im.width: cw=im.width; ch=cw*h/tw
    x=min(im.width*(.5 if k>1 else .53)-cw/2,im.width-cw); y=ih*.485-ch/2; c=im.crop((round(x),round(y),round(x+cw),round(y+ch))).resize((tw,h),Image.LANCZOS)
    X,Y=(slot%N)*(w+G),(slot//N)*(h+G); o.paste(c,(X,Y)); d.text((X+12,Y+h-30),name,font=font,fill='white',stroke_width=1,stroke_fill=(40,50,60)); slot+=k
o.save(sys.argv[1] if len(sys.argv)>1 else 'docs/pictures/fleet.jpg',quality=88); print(o.size)
