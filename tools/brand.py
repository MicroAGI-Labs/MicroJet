"""The MicroJet logo as vector files and the app icon: .venv/bin/python tools/brand.py
Symbol: the five bars of the microagi symbol, set as an aircraft seen from above; the left wing tip is red like the port navigation light.
Wordmark: "micro" as in the microagi wordmark (assets/brand/src/micro.txt), "jet" in Cormorant Italic (SIL Open Font License), stored as outlines (assets/brand/src/jet.txt).
Also writes assets/icon/icon.png and src/app/Logo.h (the same outlines for the title screen)."""
import os
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B=HERE+'/assets/brand/'
INK,WHITE,RED='#1a1a1a','#ffffff','#c84b3a'
BARS=[(27.5,290,415),(138.75,170,360),(250,0,487),(361.25,170,360),(472.5,290,415)]          # centre, top, bottom of each bar; the box is 500 x 487
def bars(w=55,col=INK,red=RED,x0=0,y0=0,k=1): return ''.join(f'<rect x="{x0+k*(x-w/2):.2f}" y="{y0+k*t:.2f}" width="{k*w:.2f}" height="{k*(b-t):.2f}" fill="{red if i==0 else col}"/>' for i,(x,t,b) in enumerate(BARS))
def src(n): return open(B+'src/'+n+'.txt').read().strip()
def word(col,x0=0,y0=0,k=1): return f'<g transform="translate({x0} {y0}) scale({k})" fill="{col}"><path d="{src("micro")}"/><path d="{src("jet")}"/></g>'
def svg(name,w,h,body): open(B+name+'.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{body}</svg>\n')
def main():
    W,H=[float(v) for v in src('size').split()]
    for n,c in (('dark',INK),('white',WHITE)):
        svg(f'microjet-symbol-{n}',500,487,bars(col=c)); svg(f'microjet-wordmark-{n}',W,H,word(c)); k=H/487*.74
        d=max(0,487*k-224.9); svg(f'microjet-logo-{n}',round(500*k+70+W,1),round(H+d,1),bars(col=c,k=k,y0=224.9+d-487*k)+word(c,x0=500*k+70,y0=d))
    s=1024; k=.00142*s; svg('icon',s,s,f'<rect width="{s}" height="{s}" fill="{INK}"/>'+bars(w=62,col=WHITE,x0=(s-500*k)/2,y0=(s-487*k)/2,k=k))
    header(W,H); icon()
def header(W,H):
    """absolute path commands for the title screen"""
    import json; A=json.load(open(HERE+'/aircraft/common/liveries/art.json'))['microjet']; d=' '.join(c[0]+' '.join(f'{v:.1f}' for v in c[1:]) for c in A['path']); x0,y0,x1,y1=A['box']
    parts='\n  '.join('"'+d[i:i+180]+'"' for i in range(0,len(d),180))
    open(HERE+'/src/app/Logo.h','w').write(f'// made by tools/brand.py: the MicroJet logo as outlines (y down), symbol box 500 x 487\n#pragma once\nstatic const float kLogoBox[4]={{{x0:.1f}f,{y0:.1f}f,{x1:.1f}f,{y1:.1f}f}},kLogoBase={A["base"]:.1f}f;\nstatic const float kLogoBars[5][3]={{'+','.join('{%.2ff,%.2ff,%.2ff}'%b for b in BARS)+f'}};\nstatic const char*const kLogoWord=\n  {parts};\n')
def icon(s=1024):
    import skia; f=skia.Surface(s,s); c=f.getCanvas(); g=skia.GradientShader.MakeLinear([(0,0),(0,s)],[0xff242424,0xff121212]); c.drawPaint(skia.Paint(Shader=g)); k=.00142*s; x0,y0,w=(s-500*k)/2,(s-487*k)/2,62
    for i,(x,t,b) in enumerate(BARS): c.drawRect(skia.Rect.MakeXYWH(x0+k*(x-w/2),y0+k*t,k*w,k*(b-t)),skia.Paint(AntiAlias=True,Color=skia.Color(*bytes.fromhex((RED if i==0 else WHITE)[1:]))))
    os.makedirs(HERE+'/assets/icon',exist_ok=True); f.makeImageSnapshot().save(HERE+'/assets/icon/icon.png',skia.kPNG)
if __name__=='__main__': main()
