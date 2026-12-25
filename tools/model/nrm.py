import os,sys
sys.path[:0]=['aircraft/a350-900/model/src']; import numpy as np, preview
for t in sys.argv[1:]:
    g=preview.GLB(f'aircraft/{t}/model/exterior.glb'); mats=[m.get('name','') for m in g.j['materials']]
    for n in g.j['nodes']:
        if 'mesh' not in n or n['name']!='Fuselage': continue
        for p in g.j['meshes'][n['mesh']]['primitives']:
            m=mats[p['material']]
            if m!='paint_fuselage': continue
            P=np.array(g.acc(p['attributes']['POSITION']),float); N=np.array(g.acc(p['attributes']['NORMAL']),float); N/=np.linalg.norm(N,axis=1)[:,None]
            _,inv=np.unique(np.round(P/2e-4).astype(int),axis=0,return_inverse=True); inv=inv.ravel(); o=np.argsort(inv,kind='stable'); st=np.r_[0,np.flatnonzero(np.diff(inv[o]))+1,len(o)]
            bad=[]
            for a,b in zip(st[:-1],st[1:]):
                if b-a>1:
                    q=N[o[a:b]]; c=float((q@q.T).min())
                    if c<np.cos(np.radians(2)): bad.append((P[o[a]],np.degrees(np.arccos(max(-1,c)))))
            B=np.array([x[0] for x in bad]) if bad else np.zeros((0,3)); D=np.array([x[1] for x in bad])
            print(t,m,'vertices',len(P),'places with a jump over 2 deg',len(B)); 
            if len(B):
                h,ed=np.histogram(B[:,0],bins=np.arange(0,80,4)); print('   by metres aft',dict(zip(ed[:-1].astype(int).tolist(),h.tolist())));
                k=(B[:,1]<0)&(B[:,0]>42)&(B[:,0]<45.5)&(B[:,2]<-2.9)&(B[:,2]>-4)
                for x,d in sorted(zip(B[k].round(2).tolist(),D[k].round(1).tolist()))[:14]: print('   ',x,d)
