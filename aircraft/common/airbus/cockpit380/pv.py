"""Preview of the A380 deck: the A350's path tracer (aircraft/a350-900/cockpit/src/pv.py, same options; it takes the GPU lock itself) pointed at aircraft/a380-800.
--cpu: quick picture without shadows and without the GPU (ras.cpp).   Default displays: logs/av380/cruise (tests/avionics380)."""
import os,sys,subprocess; HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(HERE+'/../../../..'); sys.dont_write_bytecode=True; TMP=os.environ.setdefault('PV_TMP',ROOT+'/logs/cockpit380'); os.environ['PV_AC']=ROOT+'/aircraft/a380-800'; src=ROOT+'/aircraft/a350-900/cockpit/src/pv.py'; os.makedirs(TMP,exist_ok=True)
s=open(src).read(); R=[("default=TMP+'/out/cruise'","default=ROOT+'/logs/av380/cruise'"),("box=5.2","box=5.6"),("'controls/tcas-mode':3}","'controls/tcas-mode':3,'controls/engine-master-3':1,'controls/engine-master-4':1,'controls/tla-3':.7,'controls/tla-4':.7}")]
if '--cpu' in sys.argv:
    sys.argv.remove('--cpu'); b=TMP+'/ras'
    if not os.path.exists(b) or os.path.getmtime(b)<os.path.getmtime(HERE+'/ras.cpp'): subprocess.check_call(['clang++','-std=c++20','-O2',HERE+'/ras.cpp','-o',b])
    R+=[('compile_(); W,H=size','W,H=size'),('subprocess.check_call([BIN,fn',f'subprocess.check_call([{b!r},fn'),('a*expo*np.array(wb)','a*1.7')]
for x,y in R: assert x in s,x; s=s.replace(x,y)
exec(compile(s,src,'exec'),dict(__name__='__main__',__file__=src))
