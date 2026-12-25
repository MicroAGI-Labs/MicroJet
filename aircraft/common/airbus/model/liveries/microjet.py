"""The A330 / A340 / A380 side of the fleet's paint schemes (designs: aircraft/common/liveries/schemes.py)."""
import os,sys,numpy as np
sys.path.insert(0,os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../liveries')))
import schemes; from livery import art as to_art,inv,NAME as TYPE,KF,XT; import ty,fuselage as fus,engine as E,wing as W,tail as T
A3=ty.A380; _d=ty.DOORS; _k=E.XE/6.1
class K:
    A380=A3; ID=ty.T; L=ty.XE; kf=KF; scale=1.; zwin=float(np.median([z for _,z in ty.WIN]))
    typename=TYPE; title=(11.55,.93) if A3 else (11.9,1.72); start=_d['1'][0]+(1.5 if A3 else 1.15); reg=(max(inv(56.9,0)[0],_d['4'][0]+2.45),.98 if A3 else 1.52); type=(38.2,.98) if A3 else (_d['3'][0]+(7. if ty.LONG else 4.6),1.60)
    to=staticmethod(to_art); real=staticmethod(lambda p: p.X); nac=staticmethod(lambda p: (p.X/_k,p.Z/_k)); tip=staticmethod(lambda p: p.S-.22*(p.X-XT)-W.YT-.42)
    at=staticmethod(lambda ch,sd: lambda x,z: ch.met(x,ch.g(x,fus.phi_at_z(x,z,sd)),sd))
    @staticmethod
    def nose(art,sd,txt,col): ch=art.ch; x=ty.NB_F[0]-.55; art.text(txt,ch.met(x,ch.g(x,fus.phi_at_y(x,.40*sd,False)),sd),.24,col,fam='Helvetica Neue',weight=700)
    @staticmethod
    def fin(art,one):
        zc=T.ZF+(7.0-2.95)*KF; xc=float(T.vle(zc)+.52*(T.vte(zc)-T.vle(zc)))
        for up in (True,False): art.ch.on('f',up); one(lambda q: np.c_[xc+q[:,0],zc+q[:,1]],1 if up else -1)
    @staticmethod
    def engine(art,fn):
        for sd in (1,-1): r=1 if sd<0 else -1; a=np.radians(sd*72)*art.ch.R0; fn(lambda q: np.c_[2.45*_k+r*q[:,0],a-sd*q[:,1]],min(1,_k*1.05))
globals().update(schemes.make(K,K.ID))
