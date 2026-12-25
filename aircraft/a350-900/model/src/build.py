"""Build the exterior package:   python build.py [--quality 1.0] [--textures] [--livery microjet] [--no-lod]
   model/exterior.glb, exterior_lod1.glb, exterior_proxy.glb, exterior.json   (textures: textures.py, paint schemes: livery.py)"""
import os,sys,json,time,argparse; os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'.')
import numpy as np, geom; from geom import *
import variant as VA; MODEL=VA.MODEL; os.makedirs(MODEL,exist_ok=True)
def scene(q):
    geom.Q=q; import fuselage,wing,tail,engine,gear,details; sc=Scene(); A=[]
    with VA.real(): fuselage.build(sc)
    def group(dx,f,*k): t=Scene(); a=VA.move(t,f(t,*k),dx); VA.merge(sc,t); A.extend(a)
    group(VA.WING,wing.build,1); group(VA.WING,wing.build,-1); group(VA.TAIL,tail.build); group(VA.WING,engine.build); group(VA.WING,gear.build_main,1); group(VA.WING,gear.build_main,-1); a,lamps=gear.build_nose(sc); t=Scene(); b,L=details.build(t); VA.spread(t); VA.merge(sc,t)
    for l in L: l['pos']=np.r_[VA.R(l['pos'][0]),np.asarray(l['pos'],float)[1:]]
    # parents before children, stable otherwise
    order=[]; seen=set()
    def visit(n):
        if n in seen: return
        p=sc.parent[n]
        if p: visit(p)
        seen.add(n); order.append(n)
    [visit(n) for n in sc.order]; sc.order=order; return sc,A+a+b,L,lamps
KIND=dict(paint='paint',metal='metal',rubber='rubber',glass='glass')
def materials_json(mats):
    metal={'metal_le','metal_bare','metal_dark','titanium_nozzle','titanium_plug','exhaust_dark','fan_blade','cascade','core_cowl','chrome_oleo','steel','brass','probe_metal','light_reflector'}; o={}
    for m in mats:
        k='metal' if m in metal else 'rubber' if m in ('rubber_tyre','rubber_seal','hose_black') else 'glass' if m=='glass_cockpit' else 'cabin' if m=='glass_cabin' else 'lens' if m=='lens_clear' else 'fanblur' if m=='fan_blur' else 'emissive' if m.startswith('light_') and m!='light_reflector' else 'paint'
        o[m]=dict(kind=k)
    pr=dict(light_taxi='controls/light-taxi',light_landing='controls/light-landing',light_red='controls/light-nav',light_green='controls/light-nav',light_white='controls/light-nav',light_beacon='controls/light-beacon',light_scan='controls/light-wing',light_logo='controls/light-logo',light_strobe='controls/light-strobe',glass_cabin='controls/light-cabin')
    for m,p in pr.items():
        if m in o: o[m].update(emissive_prop=p,emissive_scale=9e-4 if m=='glass_cabin' else 1.0)
    return o
def exterior(A,L,lamps,mats,liv):
    import engine,wing,gear; r=lambda v,n=4: [round(float(x),n) for x in np.asarray(v,float)]
    for nm,ls in (('taxi',[lamps[i] for i in range(len(lamps)) if i%2==0]),('turnoff',[lamps[i] for i in range(len(lamps)) if i%2==1])):
        for (p,d),s in zip(ls,('right','left')): L.append(dict(name=f'{nm}-{s}',type='taxi' if nm=='taxi' else 'turnoff',pos=np.asarray(p)+np.asarray(d)*.05,dir=d,cone=24 if nm=='taxi' else 60,color=[1,.965,.90],intensity=120000 if nm=='taxi' else 45000,prop='controls/light-taxi',pattern='steady',gear='nose'))
    L=[dict(l,pos=r(l['pos']),dir=r(unit(np.asarray(l['dir'],float)))) for l in L]
    EX=[]
    for e,s in ((1,-1),(2,1)): EX+=[dict(engine=e,kind='core',pos=r((29.55+VA.WING,s*engine.EY,engine.EZ)),dir=[1,0,0],radius=.62,prop=f'eng/{e}/n1'),dict(engine=e,kind='bypass',pos=r((28.1+VA.WING,s*engine.EY,engine.EZ)),dir=[1,0,0],radius=1.44,inner=.92,prop=f'eng/{e}/n1')]
    EX.append(dict(engine='apu',kind='apu',pos=r((65.26+VA.TAIL,0,1.34)),dir=[1,0,0],radius=.33,prop='sys/apu'))
    tip=wing.L.W(np.array([wing.SE-.02]),np.array([.96]))[0]+[VA.WING,0,0]; fl=wing.L.pt(wing.te(20.2),20.2,.5)+[VA.WING,0,0]
    V=[dict(name='Chase',type='external',distance=95,azimuth=205,elevation=12,target=[33,0,0]),dict(name='Front quarter',type='external',distance=70,azimuth=35,elevation=6,target=[26,0,-.5]),dict(name='Nose close-up',type='external',distance=14,azimuth=40,elevation=2,target=[3.5,0,-.4]),dict(name='Main gear',type='external',distance=11,azimuth=242,elevation=-1,target=[33.3,-5.3,-3.6]),
       dict(name='Engine',type='external',distance=11,azimuth=330,elevation=3,target=[24,-10.5,-2.8]),dict(name='Tail',type='external',distance=34,azimuth=150,elevation=14,target=[60,0,4]),dict(name='Wing window',type='fixed',eye=[41.4,-3.06,.86],yaw=-62,pitch=-8,fov=58),dict(name='Tail camera',type='fixed',eye=[60.75,0,9.95],yaw=0,pitch=-13,fov=58),dict(name='Belly camera',type='fixed',eye=[7.45,0,-3.16],yaw=0,pitch=-16,fov=70),dict(name='Nose gear',type='fixed',eye=[9.5,-3.8,-4.4],yaw=38,pitch=6,fov=50)]
    for v in V:
        for k in ('eye','target'):
            if k in v: v[k]=[round(float(v[k][0]+(VA.WING if v['name']=='Wing window' else float(VA.R(v[k][0]))-v[k][0])),3),*v[k][1:]]
    return dict(livery=liv,liveries=sorted(d for d in os.listdir(MODEL+'/liveries') if os.path.exists(f'{MODEL}/liveries/{d}/livery.json')),
        conventions=dict(frame='X aft from nose tip, Y right, Z up, metres; node rest transforms are identity, every vertex is in the aircraft frame',hierarchy='world(node)=world(parent)*M(node); M(node)=product of the entries of that node, later entries applied after earlier ones',normal_map='green points along +v (image down)',orm='R occlusion, G roughness, B metalness',texcoord1='(flex weight 0..1 at the wing tip, side -1 left / +1 right)',livery='replace the URI prefix liveries/<name>/ of the glTF images to switch paint scheme'),
        eye=dict(captain=[3.04,-.53,.85],first_officer=[3.04,.53,.85]),lods=[dict(file='model/exterior.glb',distance=0),dict(file='model/exterior_lod1.glb',distance=350)],proxy='model/exterior_proxy.glb',
        gear=dict(nose=dict(axle_extended=r(gear.NLG['axle']),tyre_radius=gear.NLG['R'],twin_spacing=gear.NLG['tw']),main=dict(axle_extended=r(gear.MLG['axle']+[VA.WING,0,0]),tyre_radius=gear.MLG['R'],twin_spacing=gear.MLG['tw'],bogie_axle=gear.MLG['wb'],**({'axles':3} if VA.LONG else {})),travel_offset=dict(nose=round(gear.OFF_N,4),main=round(gear.OFF_M,4))),
        animations=A,materials=materials_json(mats),lights=L,exhaust=EX,wingtips=[r(tip*[1,-1,1]),r(tip)],vortex=dict(flap_edge=[r(fl*[1,-1,1]),r(fl)]),views=V)
def compact(o,ind=0):
    """readable JSON: one entry per line"""
    if isinstance(o,dict) and ind<1: return '{\n'+',\n'.join(f' {json.dumps(k)}: {compact(v,ind+1)}' for k,v in o.items())+'\n}'
    if isinstance(o,(dict,list)) and ind==1 and len(o)>6:
        if isinstance(o,list): return '[\n'+',\n'.join('  '+json.dumps(v,separators=(',',':')) for v in o)+'\n ]'
        return '{\n'+',\n'.join(f'  {json.dumps(k)}: {json.dumps(v,separators=(",",":"))}' for k,v in o.items())+'\n }'
    return json.dumps(o)
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--quality',type=float,default=1.); ap.add_argument('--textures',action='store_true'); ap.add_argument('--livery',default='microjet'); ap.add_argument('--no-lod',action='store_true'); a=ap.parse_args(); t=time.time(); import materials
    if a.textures:
        import textures,livery
        for f in ('fuselage','wing','tail','nacelle','atlases'): getattr(textures,f)()
        for f in sorted(os.listdir('liveries')):
            if f.endswith('.py'): livery.bake(f[:-3])
    sc,A,L,lamps=scene(a.quality); M=materials.table(f'liveries/{a.livery}/'); js=write_glb(sc,MODEL+'/exterior.glb',M,[]); used=[m['name'] for m in js['materials']]; T=sc.tris(); print('exterior.glb',sum(T.values()),'tris',len(sc.order),'nodes',len(used),'materials',round(os.path.getsize(MODEL+'/exterior.glb')/1e6,1),'MB',round(time.time()-t,1),'s')
    names=set(sc.order); miss=[x['node'] for x in A if x['node'] not in names]; print('animations',len(A),'missing nodes',miss)
    open(MODEL+'/exterior.json','w').write(compact(exterior(A,L,lamps,used,a.livery))); json.load(open(MODEL+'/exterior.json'))
    if not a.no_lod: import lod; lod.build(scene,M,MODEL)
if __name__=='__main__': main()
