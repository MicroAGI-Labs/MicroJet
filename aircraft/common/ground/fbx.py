"""minimal reader for binary FBX: nodes as (name, props, children)"""
import struct,zlib,numpy as np
def parse(path):
    b=open(path,'rb').read(); assert b[:18]==b'Kaydara FBX Binary'; ver=struct.unpack_from('<I',b,23)[0]; big=ver>=7500
    def prop(o):
        t=chr(b[o]); o+=1
        if t in 'YCIFDL': f={'Y':'<h','C':'<b','I':'<i','F':'<f','D':'<d','L':'<q'}[t]; return struct.unpack_from(f,b,o)[0],o+struct.calcsize(f)
        if t in 'SR': n=struct.unpack_from('<I',b,o)[0]; d=b[o+4:o+4+n]; return (d.decode('latin1') if t=='S' else d),o+4+n
        n,enc,cl=struct.unpack_from('<III',b,o); o+=12; d=b[o:o+cl]; d=zlib.decompress(d) if enc else d
        return np.frombuffer(d,{'f':'<f4','d':'<f8','l':'<i8','i':'<i4','b':'i1'}[t],n),o+cl
    def node(o):
        h=struct.unpack_from('<QQQ' if big else '<III',b,o); o+=24 if big else 12; nl=b[o]; nm=b[o+1:o+1+nl].decode('latin1'); o+=1+nl
        if h[0]==0: return None,o
        P=[]
        for _ in range(h[1]): v,o=prop(o); P.append(v)
        C=[]
        while o<h[0]:
            c,o=node(o)
            if c is None: break
            C.append(c)
        return (nm,P,C),h[0]
    o=27; R=[]
    while o<len(b):
        c,o=node(o)
        if c is None: break
        R.append(c)
    return ver,R
def find(n,name): return [c for c in (n if isinstance(n,list) else n[2]) if c[0]==name]
def one(n,name,d=None): f=find(n,name); return f[0] if f else d
def props70(n):
    p=one(n,'Properties70') or one(n,'Properties60'); return {c[1][0]:c[1][4:] for c in p[2]} if p else {}
