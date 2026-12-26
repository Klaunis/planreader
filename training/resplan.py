"""Turns the open ResPlan collection into real layouts for training. Writes resplan.pkl.

git clone https://github.com/m-agour/ResPlan   (Abouagour and Garyfallidis, 2025. Data: CC BY 4.0)
unzip ResPlan/ResPlan.zip -d ResPlan && python3 resplan.py ResPlan/ResPlan.pkl ResPlan/split.json
"""
import json, math, pickle, sys, collections
import numpy as np

# The collection is a pickle, a format that can carry code. Only plain data and shapes are let through.
OK=('shapely','numpy','networkx','builtins','collections','copyreg','_codecs')
SAFE_B={'set','frozenset','dict','list','tuple','int','float','str','complex','slice','bytearray','object'}
class U(pickle.Unpickler):
    def find_class(s,m,n):
        if m.split('.')[0] not in OK or (m=='builtins' and n not in SAFE_B) or n in('exec','eval','system') : raise pickle.UnpicklingError(f'blocked {m}.{n}')
        return super().find_class(m,n)
def load(p):
    with open(p,'rb') as f: return U(f).load()

D = load(sys.argv[1]); sp = json.load(open(sys.argv[2]))
ps=lambda g:[] if g is None or g.is_empty else (list(g.geoms) if hasattr(g,'geoms') else [g])
def polys(g): return [p for p in ps(g) if p.geom_type=='Polygon' and p.area>0]
R=[];st=collections.Counter(); ang=[]
for d in D:
    k=math.sqrt(d['net_area']/d['inner'].area) if d['net_area']>0 else 0
    known=.01<k<.2
    if not known:                                   # no stated area: an ordinary door is about 0.87 m
        w=[max(p.bounds[2]-p.bounds[0],p.bounds[3]-p.bounds[1]) for p in polys(d.get('door'))]
        if not w: st['scale']+=1; continue
        k=.87/float(np.median(w)); st['scale from doors']+=1
    x0,y0,x1,y1=d['wall'].bounds; W,H=(x1-x0)*k,(y1-y0)*k
    if not(3<W<40 and 3<H<40): st['size']+=1; continue
    T=lambda c:np.round((np.asarray(c)[:,:2]-[x0,y0])*k,3).astype(np.float32)
    wall=[[T(p.exterior.coords)]+[T(i.coords) for i in p.interiors] for p in polys(d['wall'])]
    ops=[]; bad=0
    for cls,key in((2,'door'),(3,'window'),(2,'front_door')):
        for p in polys(d.get(key)):
            b=T(p.exterior.coords); a,c=b.min(0),b.max(0); w,h=c-a
            if p.area*k*k<.6*w*h or min(w,h)>.7: bad+=1; continue
            v=bool(h>w); L=max(w,h)
            if L<.45: bad+=1; continue
            q=(a[0]+c[0])/2 if v else (a[1]+c[1])/2
            ops.append((cls,v,float(q),float(a[1] if v else a[0]),float(c[1] if v else c[0]),float(min(w,h)),key=='front_door'))
    if bad: st['odd ops']+=1
    if bad>1 or not ops: st['skip ops']+=1; continue
    rooms=[]
    for key in('living','bedroom','kitchen','bathroom','balcony','storage','stair'):
        for p in polys(d.get(key)):
            b=T(p.exterior.coords); a,c=b.min(0),b.max(0)
            if p.area*k*k<.6: continue
            rooms.append((key,[float(v) for v in(*a,*c)],round(p.area*k*k,2),b))
    R.append(dict(id=int(d['id']),W=float(W),H=float(H),wall=wall,ops=ops,rooms=rooms,t=float(d['wall_depth']*k),area=float(d['net_area']) if known else 0.)); 
w = {i: k for k, v in sp.items() for i in v}
for r in R: r["split"] = w.get(r["id"], "x")
R = [r for r in R if r["split"] in ("train", "val", "test")]; pickle.dump(R, open("resplan.pkl", "wb")); print(len(R), "layouts", dict(st))
