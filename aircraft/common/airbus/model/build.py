"""Exterior package of one type of the family:   AC_TYPE=a330-300 python build.py [--quality .8] [--textures] [--no-lod] [--no-mesh]
Writes aircraft/<type>/model/{exterior.glb, exterior_lod1.glb, exterior_proxy.glb, exterior.json, textures/, liveries/}.  Shared helpers come from the A350 generator."""
import os, sys, json, time, argparse, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'../../../a350-900/model/src')]
import geom; from geom import *; import ty
MODEL=os.path.normpath(os.path.join(HERE,'../../..',ty.T,'model'))
def scene(q):
    geom.Q=q; import fuselage,wing,tail,engine,gear,details; sc=Scene(); fuselage.build(sc); A=wing.build(sc,1)+wing.build(sc,-1)+tail.build(sc)+engine.build(sc)+gear.build_main(sc,1)+gear.build_main(sc,-1); a,lamps=gear.build_nose(sc); A+=a
    if ty.CB_F: A+=gear.build_centre(sc)
    if ty.A380: A+=gear.build_body(sc,1)+gear.build_body(sc,-1)
    b,L=details.build(sc); order=[]; seen=set()
    def visit(n):
        if n in seen: return
        if sc.parent[n]: visit(sc.parent[n])
        seen.add(n); order.append(n)
    [visit(n) for n in sc.order]; sc.order=order; return sc,A+b,L,lamps
def exterior(A,L,lamps,mats,liv):
    import engine as E,wing,tail,gear,details; from details import load350; B=load350('build'); r=lambda v,n=4: [round(float(x),n) for x in np.asarray(v,float)]; S=ty.S; n=len(S.engines)
    for nm,ls in (('taxi',lamps[0::2]),('turnoff',lamps[1::2])):
        for (p,d),s in zip(ls,('right','left')): L.append(dict(name=f'{nm}-{s}',type=nm,pos=np.asarray(p)+np.asarray(d)*.05,dir=d,cone=24 if nm=='taxi' else 60,color=[1,.965,.90],intensity=120000 if nm=='taxi' else 45000,prop='controls/light-taxi',pattern='steady',gear='nose'))
    L=[dict(l,pos=r(l['pos']),dir=r(unit(np.asarray(l['dir'],float)))) for l in L]; EX=[]; XC,RC=E.CORE[-1]
    for i,e in enumerate(S.engines):
        c=np.array(e[:3],float); o=dict(engine=i+1,dir=[1,0,0],prop=f'eng/{i+1}/n1')
        if E.MIX: EX.append(dict(o,kind='core',pos=r(c+[E.XE+.05,0,0]),radius=round(float(E.rout(E.XE-.02,np.pi/2))*.62,3))); EX.append(dict(o,kind='bypass',pos=r(c+[E.XE,0,0]),radius=round(float(E.rout(E.XE-.02,np.pi/2)),3),inner=round(float(E.rout(E.XE-.02,np.pi/2))*.6,3)))
        else: EX.append(dict(o,kind='core',pos=r(c+[XC,0,0]),radius=round(float(RC),3))); EX.append(dict(o,kind='bypass',pos=r(c+[E.XE,0,0]),radius=round(float(E.rout(E.XE-.02,np.pi/2)),3),inner=round(float(np.interp(E.XE,*E.CORE.T)),3)))
    xe=ty.XE; EX.append(dict(engine='apu',kind='apu',pos=r((xe+.05,0,float(details.fus.z_mid(xe-.05)))),dir=[1,0,0],radius=.30,prop='sys/apu')); tip=wing.L.W(np.array([wing.SE-.02]),np.array([.96]))[0]; fy=wing.FB; fl=wing.L.pt(wing.te(fy),fy,.5); mg=gear.MLG['axle']; ng=gear.NLG['axle']; e1=np.array(S.engines[0][:3],float); k=xe/63.; ei=np.array(S.engines[n//2-1][:3],float); V=[]
    ex=lambda nm,d,az,el,t: V.append(dict(name=nm,type='external',distance=round(d,1),azimuth=az,elevation=el,target=r(t,2))); fx=lambda nm,eye,yaw,pitch,fov: V.append(dict(name=nm,type='fixed',eye=r(eye,3),yaw=yaw,pitch=pitch,fov=fov))
    ex('Chase',95*k*(1.15 if ty.A380 else 1),205,12,[.5*xe,0,0]); ex('Front quarter',70*k*(1.15 if ty.A380 else 1),35,6,[.4*xe,0,-.5]); ex('Nose close-up',14*(1.35 if ty.A380 else 1),40,2,[3.5,0,-.4]); ex('Main gear',11*(1.4 if ty.A380 else 1),242,-1,[mg[0],-mg[1],mg[2]+1.4]); ex('Engine',11*(1.15 if ty.A380 else 1),330,3,ei+[2.4,0,0])
    if n>2: ex('Outer engine',11,330,3,e1+[2.4,0,0])
    ex('Tail',34*(1.4 if ty.A380 else 1),150,14,[xe-5,0,4]); wx=min(ty.WIN,key=lambda w: abs(w[0]-(float(wing.te(ty.ROOT+1.))+1.2))+abs(w[1]-(2.2 if ty.A380 else .7))); hw=float(details.fus.y_side(wx[0],wx[1])); fx('Wing window',[wx[0],-(hw+.09),wx[1]+.02],-62,-8,58); cam=getattr(details.build,'cam',None) or dict(fin=(float(tail.vle(tail.ZF+.84*(tail.V1-tail.ZF)))-.3,0,tail.ZF+.84*(tail.V1-tail.ZF)),belly=(ty.NB_A[1]+1.6,0,float(details.fus.z_bot(9.))-.12)); fx('Tail camera',cam['fin'],0,-13,58); fx('Belly camera',cam['belly'],0,-16,70); fx('Nose gear',[ng[0]+4.6,-3.8,ng[2]+.45],38,6,50)
    G=dict(nose=dict(axle_extended=r(ng),tyre_radius=gear.NLG['R'],twin_spacing=gear.NLG['tw']),main=dict(axle_extended=r(mg),tyre_radius=gear.MLG['R'],twin_spacing=gear.MLG['tw'],bogie_axle=gear.MLG['wb']),travel_offset=dict(nose=0.,main=0.))
    for g in ('centre','body'):
        if g in ty.FDM: q=ty.FDM[g]; G[g]=dict(axle_extended=r(q['axle_extended']),tyre_radius=.70,twin_spacing=q['twin_spacing'],bogie_axle=q.get('bogie_axle',0),axles=q.get('axles',1))
    return dict(livery=liv,liveries=sorted(d for d in os.listdir(MODEL+'/liveries') if os.path.exists(f'{MODEL}/liveries/{d}/livery.json')) if os.path.isdir(MODEL+'/liveries') else [],
        conventions=dict(frame='X aft from nose tip, Y right, Z up, metres; node rest transforms are identity, every vertex is in the aircraft frame',hierarchy='world(node)=world(parent)*M(node); M(node)=product of the entries of that node, later entries applied after earlier ones',normal_map='green points along +v (image down)',orm='R occlusion, G roughness, B metalness',texcoord1='(flex weight 0..1 at the wing tip, side -1 left / +1 right)',livery='replace the URI prefix liveries/<name>/ of the glTF images to switch paint scheme'),
        lods=[dict(file='model/exterior.glb',distance=0),dict(file='model/exterior_lod1.glb',distance=350)],proxy='model/exterior_proxy.glb',gear=G,animations=A,materials=B.materials_json(mats),lights=L,exhaust=EX,wingtips=[r(tip*[1,-1,1]),r(tip)],vortex=dict(flap_edge=[r(fl*[1,-1,1]),r(fl)]),views=V),B
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--quality',type=float,default=.8); ap.add_argument('--textures',action='store_true'); ap.add_argument('--liveries',default='microjet'); ap.add_argument('--no-lod',action='store_true'); ap.add_argument('--no-mesh',action='store_true'); a=ap.parse_args(); t=time.time(); import materials; os.makedirs(MODEL,exist_ok=True)
    if a.textures:
        import textures,livery
        for f in ('fuselage','wing','tail','nacelle','atlases'): getattr(textures,f)()
        for f in a.liveries.split(','): livery.bake(f)
        print('textures',round(time.time()-t,1),'s',flush=True)
    if a.no_mesh: return
    sc,A,L,lamps=scene(a.quality); M=materials.table('liveries/microjet/'); js=write_glb(sc,MODEL+'/exterior.glb',M,[]); used=[m['name'] for m in js['materials']]; T=sc.tris(); names=set(sc.order); print(ty.T,'exterior.glb',sum(T.values()),'tris',len(sc.order),'nodes',round(os.path.getsize(MODEL+'/exterior.glb')/1e6,1),'MB, animations',len(A),'missing nodes',[x['node'] for x in A if x['node'] not in names],round(time.time()-t,1),'s',flush=True)
    J,B=exterior(A,L,lamps,used,'microjet'); open(MODEL+'/exterior.json','w').write(B.compact(J)); json.load(open(MODEL+'/exterior.json'))
    if not a.no_lod: import lod; lod.build(scene,M,MODEL)
if __name__=='__main__': main()
