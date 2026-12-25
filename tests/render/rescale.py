# Does the picture flash when the internal resolution changes? Consecutive pictures around a change, compared with the settled one, without and with cs_carry: .venv/bin/python tests/render/rescale.py (uses the graphics chip, several minutes)
import sys,os,subprocess
from PIL import Image
import numpy as np
T=os.environ.get('TMPDIR','/tmp')
for view,nm,up in ((8,'outside',0),(0,'cockpit',0),(3,'overhead',0),(0,'cockpit up',1)):
    a,b=(.8,.9) if up else (.9,.8)
    s=f'size 1920 1440\nscale {a}\nstart air 47.3 8.4 5000 200 230\nutc 9.5\nwx Few\n0.5 set ap/cmd/ap1 1\n1 view {view}\n20 seq shots/fa 6 60\n20.001 rescale {b}\n20.002 seq shots/fb 40 0\n21 end\n'
    open(T+'/flash.txt','w').write(s)
    for old in (1,0):
        e=dict(os.environ,MICROJET_NO_AUDIO='1',MICROJET_TABLET='1')
        if old: e['SKY_NOCARRY']='1'
        r=subprocess.run(['./build/main/microjet','--script',T+'/flash.txt'],env=e,capture_output=True,text=True)
        L=lambda n: np.asarray(Image.open(f'shots/{n}.png').convert('L').resize((480,360),Image.BOX),float)
        A=[L(f'fa{i}') for i in range(6)]; B=[L(f'fb{i}') for i in range(40)]; ref=B[-1]
        q=lambda x: round(float(np.abs(x).mean()),2); w=lambda x: round(float(np.percentile(np.abs(x),99)),1)
        print(nm,'before' if old else 'after ','usual change',q(A[5]-A[4]),w(A[5]-A[4]),'| off the settled picture, mean',[q(B[i]-ref) for i in (0,1,2,3,5,8,12,20,30)],'worst 1 %',[w(B[i]-ref) for i in (0,1,2,3,5,8,12,20,30)],flush=True)
        for i in (0,2): os.replace(f'shots/fb{i}.png',f"shots/f{'o' if old else 'n'}{i}_{view}{up}.png")
