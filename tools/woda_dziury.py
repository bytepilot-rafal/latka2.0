"""Dziury w tafli Narwi: porównuje obrys rzeki z siatkami wody i zapisuje brakujące trójkąty w web/assets/woda.json. Użycie z katalogu repo: python tools/woda_dziury.py"""
import json,zlib,base64,numpy as np,sys,shapely
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
import json,zlib,base64,numpy as np
A='web/assets/'
def dek(n):
    I=json.load(open(A+n+'.json')); raw=np.frombuffer(zlib.decompress(base64.b64decode(json.load(open(A+n+'-siatka.json'))[0])),'u1'); W=[]
    for p in I['parts']:
        m=p['quads']*4;k=p['off'];O={}
        for nm,c in (('p',3),('u',2),('l',2),('r',3)):
            a=np.empty((m,c))
            for j in range(c): d=raw[k:k+m].astype('u2')+(raw[k+m:k+2*m].astype('u2')<<8); a[:,j]=p[nm][0][j]+np.cumsum(d,dtype='u2').astype('u2')*p[nm][1][j]; k+=2*m
            O[nm]=a.reshape(-1,4,c)
        O['n']=raw[k:k+3*m].reshape(3,m).astype('i1').T.astype(float).reshape(-1,4,3); k+=3*m; O['c']=raw[k:k+4*m].reshape(4,m).T.astype(float).reshape(-1,4,4); W.append(O)
    return I,W
h=json.load(open('web/assets/street.json')); p=[p for p in h['parts'] if p['mat']=='water'][0]
raw=np.frombuffer(zlib.decompress(base64.b64decode(json.load(open('web/assets/street-mesh.json'))[0])),'u1'); m=p['quads']*4;k=p['off'];a=np.empty((m,3))
for j in range(3): q=raw[k:k+m].astype('u2')+(raw[k+m:k+2*m].astype('u2')<<8); a[:,j]=p['p'][0][j]+np.cumsum(q,dtype='u2').astype('u2')*p['p'][1][j]; k+=2*m
def pol(P): return unary_union([Polygon([(x,-z) for x,_,z in q]).convex_hull.buffer(.03) for q in P])
U=[pol(a.reshape(-1,4,3))]
for n in ('zatoka','narvil'):
    I,W=dek(n); L=[O['p'] for p,O in zip(I['parts'],W) if p['mat']=='water']; U.append(pol(np.concatenate(L)))
U=unary_union(U); import glob
R=[]
for f in glob.glob('tools/*.json')+glob.glob('tools/dane/*.json')+glob.glob('dane/*.json'):
    try: D=json.load(open(f))
    except Exception: continue
    if isinstance(D,dict) and D.get('woda') and isinstance(D['woda'][0],dict): w=unary_union([Polygon(q['p']).buffer(0) for q in D['woda']]); R.append(w); print(f,[round(v) for v in w.bounds],round(w.area))
R=unary_union(R).intersection(box(-300,-2000,470,2170)); G=R.difference(U).buffer(-.5).buffer(.5)
for g in sorted(getattr(G,'geoms',[G]),key=lambda g:-g.area)[:12]: print(round(g.area),[round(v) for v in g.bounds],len(g.exterior.coords))
r=np.empty((m,3))
k=p['off']+m*2*7
for j in range(3): q=raw[k:k+m].astype('u2')+(raw[k+m:k+2*m].astype('u2')<<8); r[:,j]=p['r'][0][j]+np.cumsum(q,dtype='u2').astype('u2')*p['r'][1][j]; k+=2*m
s=-a[:,2]>500; print('r',r[s][:6],r.min(0),r.max(0))
k2=k+3*m; print('kol',raw[k2:k2+4*m].reshape(4,m)[:,:3])
T=[]
for g in getattr(G,'geoms',[G]):
    if g.area<60: continue
    g=g.buffer(1.2,join_style='mitre').simplify(.35)
    for t in shapely.constrained_delaunay_triangles(g).geoms: T.append([round(float(v),2) for c in list(t.exterior.coords)[:3] for v in c])
json.dump(dict(opis='brakujące kawałki tafli Narwi: przy Retmańskiej, na krawędzi Narvilu i przy boisku; trójkąty x, y (północ)',t=T),open('web/assets/woda.json','w'),ensure_ascii=False,separators=(',',':')); print(len(T))
