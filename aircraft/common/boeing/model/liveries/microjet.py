"""The Boeing side of the fleet's paint schemes.  Drawing code: aircraft/common/liveries/schemes.py;  the designs of these types are in boeing.py (same colours, symbol and lettering, one design per type)."""
import os,sys,numpy as np
sys.path.insert(0,os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../liveries')))
import schemes; import boeing; from livery import art as to_art,inv,NAME as TYPE,KF,XT; import ty,fuselage as fus,engine as E,wing as W,tail as T
P=ty.PAINT; _k=E.XE/6.1; _zw=float(np.median([z for _,z in ty.WIN['L']]))
class K:
    A380=False; ID=ty.T; L=ty.XE; kf=KF; scale=P.get('scale',.8); zwin=_zw
    typename=TYPE; title=P['title']; start=P['start']; reg=P['reg']; type=P['type']
    to=staticmethod(to_art); real=staticmethod(lambda p: p.X); nac=staticmethod(lambda p: (p.X/_k,p.Z/_k)); tip=staticmethod(lambda p: p.S-(0. if ty.WINGLET else .22*(p.X-XT))-W.YT+P.get('tip',.10))
    at=staticmethod(lambda ch,sd: lambda x,z: ch.met(x,ch.g(x,fus.phi_at_z(x,z,sd)),sd))
    @staticmethod
    def nose(art,sd,txt,col): ch=art.ch; x=ty.NB[0]-.42; art.text(txt,ch.met(x,ch.g(x,fus.phi_at_y(x,P.get('nose_y',.30)*sd,False)),sd),.17,col,fam='Helvetica Neue',weight=700)
    @staticmethod
    def fin(art,one):
        k=P.get('fin',.56); m=P.get('fin_k',.80); zc=T.ZF+k*(T.V1-T.ZF); xc=float(T.vle(zc)+P.get('fin_x',.52)*(T.vte(zc)-T.vle(zc)))
        for up in (True,False): art.ch.on('f',up); one(lambda q: np.c_[xc+m*q[:,0],zc+m*q[:,1]],1 if up else -1)
    @staticmethod
    def engine(art,fn):
        for sd in (1,-1): r=1 if sd<0 else -1; a=np.radians(sd*P.get('nac_a',66))*art.ch.R0; fn(lambda q: np.c_[P.get('nac_x',1.45)+r*q[:,0],a-sd*q[:,1]],_k*1.02)
globals().update(schemes.make(K,K.ID))
