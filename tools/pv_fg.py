import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from ac3d import *; from preview import render
def groups(path):
    P,U,C,T,o=mesh(path); print(os.path.basename(path),len(P)//3,P.min(0),P.max(0),len(o)); T=np.array([t or '' for t in T]); g=[]
    for t in set(T):
        m=np.repeat(T==t,3); g.append((P[m],U[m],C[m],os.path.join(os.path.dirname(path),t) if t else None))
    return g
if __name__=='__main__':
    b=sys.argv[1]; o=sys.argv[2]
    g=groups(b+'/Models/flightdeck/flightdeck.ac'); P=np.vstack([x[0] for x in g]); print([x[3] for x in g])
    c=(P.min(0)+P.max(0))/2; e=P.max(0)-P.min(0)
    render(g,c+[e[0]*.9,e[1]*.6,e[2]*.9],c,o+'/fd1.png'); render(g,c+[e[0]*.25,e[1]*.15,0],c+[-e[0]*.5,-e[1]*.1,0],o+'/fd2.png',75)
    g=groups(b+'/Models/A350XWB-900.ac'); render(g,[-45,12,35],[0,0,0],o+'/ext.png',50)
