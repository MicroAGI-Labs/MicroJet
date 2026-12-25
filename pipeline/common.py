import os, math, numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW=os.path.join(ROOT,'data','raw'); OUT=os.environ.get('SKY_OUT') or os.path.join(ROOT,'data','world')
# World quadtree (LV95 metres).  Level L tile edge = 51.2*2^L m.  Level 15 = single root.
BASE=51.2; OE=2030569.6; ON=141139.2; TOP=15
def tsize(L): return BASE*(1<<L)
def tile_origin(L,x,y): s=tsize(L); return OE+x*s, ON+y*s     # y grows north
# ---- areas (km LV95) -----
AP_GVA=(2497.6,1121.6); AP_ZRH=(2683.9,1257.6); AP_SIR=(2591.6,1118.6)
def segd(px,py,ax,ay,bx,by):
    dx,dy=bx-ax,by-ay; t=max(0,min(1,((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy))); return math.hypot(px-ax-t*dx,py-ay-t*dy)
# further airports: 'ch' = 0.1 m swisstopo photo, 'fr' = IGN photo, 'paint' = no free photo, runway drawn by the bake (runway list: raw/nav/apt_extra.json)
import json
def _apt():
    p=RAW+'/nav/apt_extra.json'; return json.load(open(p)) if os.path.exists(p) else {}
APT=_apt()
def near(kind,e,n,d): return any(segd(e,n,r['ends'][0]['e']/1000,r['ends'][0]['n']/1000,r['ends'][1]['e']/1000,r['ends'][1]['n']/1000)<d for r in APT.get(kind,()))
RHONE=[(2560,1139),(2563,1123),(2571,1106),(2583,1112),(2594,1120),(2607,1126),(2633,1127),(2644,1130),(2650,1136)]
def in_corridor(e,n):  # 0.8 m imagery
    return (2480<=e<2682 and 1070<=n<1192) or math.hypot(e-AP_ZRH[0],n-AP_ZRH[1])<30 or near('ch',e,n,6)
def in_fine(e,n):      # 0.4 m imagery   (e,n = tile centre km)
    if math.hypot(e-AP_GVA[0],n-AP_GVA[1])<17: return True
    if math.hypot(e-AP_ZRH[0],n-AP_ZRH[1])<13: return True
    if 2503<=e<2563 and 1137<=n<1156: return True
    if any(segd(e,n,*RHONE[i],*RHONE[i+1])<4 for i in range(len(RHONE)-1)): return True
    if math.hypot(e-2621,n-1094)<9 or math.hypot(e-2638,n-1158)<11 or math.hypot(e-2632,n-1170)<5: return True
    if near('ch',e,n,2.2) or near('fr',e,n,2.2): return True
    return False
def in_airport(e,n):   # 0.1 m source imagery
    return (2494<=e<2501 and 1118<=n<1125) or (2681<=e<2688 and 1254<=n<1262) or (2589<=e<2594 and 1117<=n<1120) or near('ch',e,n,.8)
