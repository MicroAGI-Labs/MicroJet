"""The A350 side of the fleet's paint schemes (designs: aircraft/common/liveries/schemes.py)."""
import os,sys,numpy as np
sys.path.insert(0,os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../../common/liveries')))
import schemes; import fuselage as fus, engine as E, tail as T, variant as VA
ZC=7.15; XC=float(T.vle(ZC)+.52*(T.vte(ZC)-T.vle(ZC)))
class K:
    A380=False; ID='a350-1000' if VA.LONG else 'a350-900'; L=float(VA.R(fus.XE)); kf=1.; scale=1.; zwin=.62
    typename='A350-1000' if VA.LONG else 'A350-900'; title=(VA.LOGO,1.80); start=fus.DOORS[sorted(fus.DOORS)[0]][0]+1.35; reg=(56.15,.92); type=(42.55,1.62)
    to=staticmethod(lambda X,Z: (X,Z)); real=staticmethod(lambda p: p.X); nac=staticmethod(lambda p: (p.X-21.87,p.Z-E.EZ)); tip=staticmethod(lambda p: p.S-.22*(p.X-43.)-29.86)
    at=staticmethod(lambda ch,sd: lambda x,z: (lambda x: ch.met(x,ch.g(x,fus.phi_at_z(x,z,sd)),sd))(float(VA.R(x))))
    @staticmethod
    def nose(art,sd,txt,col): ch=art.ch; art.text(txt,ch.met(2.62,ch.g(2.62,fus.phi_at_y(2.62,.40*sd,False)),sd),.24,col,fam='Helvetica Neue',weight=700)
    @staticmethod
    def fin(art,one):
        for up in (True,False): art.ch.on('f',up); one(lambda q: np.c_[XC+q[:,0],ZC+q[:,1]],1 if up else -1)      # upper face of the chart = left side
    @staticmethod
    def engine(art,fn):
        for sd in (1,-1): r=1 if sd<0 else -1; a=np.radians(sd*72)*art.ch.R0; fn(lambda q: np.c_[24.30+r*q[:,0],a-sd*q[:,1]],1.)
globals().update(schemes.make(K,K.ID))
