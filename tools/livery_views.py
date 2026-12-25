"""Pictures of one paint scheme from three sides:  tools/gpu.sh 120 .venv/bin/python tools/livery_views.py <aircraft folder> <livery> <out.jpg>"""
import sys,os,json; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/aircraft/a350-900/model/src'); import preview
from PIL import Image
ac,liv,out=sys.argv[1:4]; d=f'{R}/aircraft/{ac}/model'; J=json.load(open(d+'/exterior.json')); V=preview.Viewer(d+'/exterior.glb',js=J,maxtex=4096,livery=liv); W,H=1500,520
P=[V.g.acc(p['attributes']['POSITION']) for n in V.g.j['nodes'] if 'mesh' in n for p in V.g.j['meshes'][n['mesh']]['primitives']]; L=max(p[:,0].max() for p in P); gz=min(p[:,2].min() for p in P); k=L/66.8; ims=[]
for eye,at,fov in (((L*.50,-92*k,3),(L*.50,0,1.2),30),((-22*k,-38*k,3),(L*.36,0,.5),40),((L+18*k,40*k,8),(L*.62,0,2.2),38)): ims.append(V.render(None,eye,at,fov,(W,H),{},'shaded',0,gz,(-.45,-.62,.64) if eye[1]<0 else (.4,.66,.62),ground=True).convert('RGB'))
o=Image.new('RGB',(W,H*3)); [o.paste(m,(0,H*i)) for i,m in enumerate(ims)]; o.save(out,quality=90)
