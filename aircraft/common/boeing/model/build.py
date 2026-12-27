"""Exterior package of one Boeing type:   AC_TYPE=b737-800 python build.py [--quality .8] [--textures] [--no-lod] [--no-mesh]
Writes aircraft/<type>/model/{exterior.glb, exterior_lod1.glb, exterior_proxy.glb, exterior.json, textures/, liveries/}.  Generator of ../../airbus/model/build.py; shared helpers from the A350."""
import os, sys, json, time, argparse, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[p for p in (HERE,) if p not in sys.path]
import kit, ty, geom; from geom import *
MODEL=os.path.normpath(os.path.join(HERE,'../../..',ty.T,'model')); X=np.array([1.,0,0])
SIDE={'light_turnoff_':('light_taxi','controls/light-turnoff'),'light_landing_retr_':('light_landing','controls/light-landing')}                 # lamps with a material of their own per side: material they copy, property (one switch for both sides; add l/r here if a cockpit gets two)
def scene(q):
    geom.Q=q; import fuselage,wing,tail,engine,gear,details; sc=Scene(); fuselage.build(sc); A=wing.build(sc,1)+wing.build(sc,-1)+tail.build(sc)+engine.build(sc); A+=__import__('trijet').build(sc) if hasattr(ty,'DUCT') else []; a,lamps=gear.build(sc); A+=a; b,L=details.build(sc); order=[]; seen=set()
    def visit(n):
        if n in seen: return
        if sc.parent[n]: visit(sc.parent[n])
        seen.add(n); order.append(n)
    [visit(n) for n in sc.order]; sc.order=order; import clear; clear.carve(sc,A); return sc,A+b,L,lamps
def table():
    import materials; M=materials.table('liveries/microjet/')
    for k,(src,_) in SIDE.items():
        for s in 'lr': M[k+s]=dict(M[src])
    M['paint_wing2']['pbrMetallicRoughness']['baseColorFactor']=[.47,.485,.50,1.]                       # flap tracks and Krueger flaps in the grey of the wing (painted wing: 181 184 187)
    return M
def _build350():
    d=os.getcwd(); B=kit.a350('build'); os.chdir(d); return B
def exterior(A,L,lamps,mats,liv):
    import fuselage as fus,engine as E,wing,tail,gear,details; B=_build350(); r=lambda v,n=4: [round(float(x),n) for x in np.asarray(v,float)]; S=ty.S; n=len(E.ENG); N_,M_=ty.FDM['nose'],ty.FDM['main']
    for p,d in lamps: L.append(dict(name='taxi',type='taxi',pos=np.asarray(p)+np.asarray(d)*.05,dir=d,cone=26,color=[1,.965,.90],intensity=130000,prop='controls/light-taxi',pattern='steady',gear='nose'))
    L=[dict(l,pos=r(l['pos']),dir=r(unit(np.asarray(l['dir'],float)))) for l in L]; EX=[]; XC,RC=E.CORE[-1]
    for i,e in enumerate(E.ENG):
        if e[1]==0:                                                           # middle engine of the 727: nozzle at the end of the body
            x_,_,z_,r_=ty.S.duct['exhaust']; o=dict(engine=i+1,dir=[1.,0.,0.],prop=f'eng/{i+1}/n1'); EX+=[dict(o,kind='core',pos=[x_+.05,0.,z_],radius=round(r_*.62,3)),dict(o,kind='bypass',pos=[x_,0.,z_],radius=round(r_,3),inner=round(r_*.6,3))]; continue
        c=np.array(e[:3],float); R=E.TILT[1 if c[1]>0 else -1]; ax=R@X; o=dict(engine=i+1,dir=r(ax),prop=f'eng/{i+1}/n1'); ro=float(np.mean([E.rout(E.XE-.02,t) for t in (0,np.pi/2,np.pi,1.5*np.pi)]))
        if E.MIX: EX+=[dict(o,kind='core',pos=r(c+R@[E.XE+.05,0,0]),radius=round(ro*.62,3)),dict(o,kind='bypass',pos=r(c+R@[E.XE,0,0]),radius=round(ro,3),inner=round(ro*.6,3))]
        else: EX+=[dict(o,kind='core',pos=r(c+R@[XC,0,0]),radius=round(float(RC),3)),dict(o,kind='bypass',pos=r(c+R@[E.XE,0,0]),radius=round(ro,3),inner=round(float(np.interp(E.XE,*E.CORE.T)),3))]
    c,nn,ra=fus.build.apu; EX.append(dict(engine='apu',kind='apu',pos=r(c+nn*.05),dir=r(nn),radius=round(ra,3),prop='sys/apu'))
    xe=ty.XE; k=xe/63.; tip=wing.L.W(np.array([wing.SE-.02]),np.array([.96]))[0]; fy=wing.FB; fl=wing.L.pt(wing.te(fy),fy,.5); mg=np.array(M_['axle_extended']); ng=np.array(N_['axle_extended']); e1=np.array(E.ENG[0][:3],float); ei=np.array(E.ENG[n//2-1][:3],float); V=[]; h=ty.HALF/2.82
    ex=lambda nm,d,az,el,t: V.append(dict(name=nm,type='external',distance=round(d,1),azimuth=az,elevation=el,target=r(t,2))); fx=lambda nm,eye,yaw,pitch,fov: V.append(dict(name=nm,type='fixed',eye=r(eye,3),yaw=yaw,pitch=pitch,fov=fov))
    ex('Chase',95*k,205,12,[.5*xe,0,0]); ex('Front quarter',70*k,35,6,[.4*xe,0,-.3]); ex('Nose close-up',14*h,40,2,[2.6,0,-.2]); ex('Main gear',11*h,242,-1,[mg[0],-mg[1],mg[2]+.9]); ex('Engine',11*h,330,3,ei+[1.9,0,0])
    if n==3: ex('Middle engine',12,325,6,[32.5,0,2.6])
    if n>3: ex('Outer engine',11,330,3,e1+[2.4,0,0])
    ex('Tail',34*h,150,14,[xe-3.4,0,3]); wx=min(ty.WIN['L'],key=lambda w: abs(w[0]-(float(wing.te(ty.ROOT+1.))+1.))); hw=float(fus.y_side(wx[0],wx[1])); fx('Wing window',[wx[0],-(hw+.09),wx[1]+.02],-62,-8,58); zf=tail.ZF+.84*(tail.V1-tail.ZF)
    fx('Tail camera',(float(tail.vle(zf))-.3,0,zf),0,-13,58); fx('Belly camera',(ty.NB[1]+1.6,0,float(fus.z_bot(ty.NB[1]+1.6))-.12),0,-16,70); fx('Nose gear',[ng[0]+3.2,-2.7,ng[2]+.35],38,6,50)
    G=dict(nose=dict(axle_extended=r(ng),tyre_radius=N_['tyre_radius'],twin_spacing=N_['twin_spacing']),main=dict(axle_extended=r(mg),tyre_radius=M_['tyre_radius'],twin_spacing=M_['twin_spacing'],**({'bogie_axle':M_['bogie_axle'],'axles':M_.get('axles',2)} if 'bogie_axle' in M_ else {})),**({'body':dict(axle_extended=r(ty.FDM['body']['axle_extended']),**{k:ty.FDM['body'][k] for k in ('tyre_radius','twin_spacing','bogie_axle','axles')})} if 'body' in ty.FDM else {}),travel_offset=dict(nose=0.,main=0.,**({'body':0.} if 'body' in ty.FDM else {}))); mj=B.materials_json(mats)
    for k_,(_,pr) in SIDE.items():
        for s in 'lr':
            if k_+s in mj: mj[k_+s]=dict(kind='emissive',emissive_prop=pr,emissive_scale=1.)
    return dict(livery=liv,liveries=sorted(d for d in os.listdir(MODEL+'/liveries') if os.path.exists(f'{MODEL}/liveries/{d}/livery.json')) if os.path.isdir(MODEL+'/liveries') else [],
        conventions=dict(frame='X aft from nose tip, Y right, Z up, metres; node rest transforms are identity, every vertex is in the aircraft frame',hierarchy='world(node)=world(parent)*M(node); M(node)=product of the entries of that node, later entries applied after earlier ones',normal_map='green points along +v (image down)',orm='R occlusion, G roughness, B metalness',texcoord1='(flex weight 0..1 at the wing tip, side -1 left / +1 right)',livery='replace the URI prefix liveries/<name>/ of the glTF images to switch paint scheme'),
        lods=[dict(file='model/exterior.glb',distance=0),dict(file='model/exterior_lod1.glb',distance=350)],proxy='model/exterior_proxy.glb',gear=G,animations=A,materials=mj,lights=L,exhaust=EX,wingtips=[r(tip*[1,-1,1]),r(tip)],vortex=dict(flap_edge=[r(fl*[1,-1,1]),r(fl)]),views=V),B
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--quality',type=float,default=.8); ap.add_argument('--textures',action='store_true'); ap.add_argument('--liveries',default='microjet'); ap.add_argument('--no-lod',action='store_true'); ap.add_argument('--no-mesh',action='store_true'); ap.add_argument('--full',action='store_true',help='without lean.py'); a=ap.parse_args(); t=time.time(); os.makedirs(MODEL,exist_ok=True)
    if a.textures:
        import textures,livery
        for f in ('fuselage','wing','tail','nacelle','atlases'): getattr(textures,f)()
        for f in a.liveries.split(','): livery.bake(f)
        print('textures',round(time.time()-t,1),'s',flush=True)
    if a.no_mesh: return
    sc,A,L,lamps=scene(a.quality); n0=sum(sc.tris().values()); import lean; sc=lean.hero(sc) if not a.full else sc; M=table(); js=write_glb(sc,MODEL+'/exterior.glb',M,[]); used=[m['name'] for m in js['materials']]; T=sc.tris(); names=set(sc.order); print(ty.T,'exterior.glb',sum(T.values()),'of',n0,'tris',len(sc.order),'nodes',round(os.path.getsize(MODEL+'/exterior.glb')/1e6,1),'MB, animations',len(A),'missing nodes',[x['node'] for x in A if x['node'] not in names],round(time.time()-t,1),'s',flush=True)
    J,B=exterior(A,L,lamps,used,'microjet'); open(MODEL+'/exterior.json','w').write(B.compact(J)); json.load(open(MODEL+'/exterior.json'))
    if not a.no_lod: lean.lods(sc,M,MODEL)
if __name__=='__main__': main()
