"""Sieć ulic dla ruchu aut: osie prawdziwych dróg (Overture Maps) sprawdzone w grze punkt po punkcie, przecięte na skrzyżowaniach."""
import json,math,sys
def przygotuj():
    T='/home/user/latka2.0/tools/'; R=[]
    def blisko(a,b): return math.dist(a,b)<2
    for f,k in (('mapa.json','drogi'),('pogodna.json','dro')):
        for d in json.load(open(T+f))[k]:
            if d['k'] not in('residential','tertiary','secondary','primary','unclassified','service'): continue
            p=d['p']; L=sum(math.dist(a,b) for a,b in zip(p,p[1:]))
            if d['k']=='service' : continue
            if L<8 or any(blisko(r['p'][0],p[0]) and blisko(r['p'][-1],p[-1]) and abs(r['L']-L)<4 for r in R): continue
            R.append(dict(n=d['n'],k=d['k'],p=p,L=L))
    z=[[-200.9,1480],[-198,1576],[-193,1628],[-190,1711],[-185,1879],[-180,1933]]
    R.append(dict(n='Pułtuska północ',k='tertiary',p=z,L=720))
    # przecięcia: koniec jednej drogi na osi drugiej
    K=[q for r in R for q in(r['p'][0],r['p'][-1])]; W=[]
    for r in R:
        p=[tuple(q) for q in r['p']]
        out=[p[0]]
        for a,b in zip(p,p[1:]):
            l=math.dist(a,b); c=[]
            for q in K:
                if l<.1: continue
                t=((q[0]-a[0])*(b[0]-a[0])+(q[1]-a[1])*(b[1]-a[1]))/l/l
                if 0<t<1:
                    s=(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
                    if math.dist(s,q)<2.2 and t*l>2.5 and (1-t)*l>2.5: c.append((t,s))
            c.sort(); u=[]
            for t,s in c:
                if not u or math.dist(u[-1],s)>3: u.append(s)
            for s in u: out.append(s); W.append((r,out)); out=[s]
            out.append(b)
        W.append((r,out))
    json.dump([dict(n=r['n'],k=r['k'],p=[[round(x,2) for x in q] for q in o]) for r,o in W if len(o)>1],open('drogi_t.json','w'))
    print(len(W))
def zloz():
    l=[x for x in open('dr.out') if x.startswith('@@')]; W=json.loads(l[0][2:]); R=json.load(open('drogi_t.json')); N=[]; E=[]
    def wez(q):
        for i,n in enumerate(N):
            if math.dist(n,q)<4.5: return i
        N.append(list(q)); return len(N)-1
    for r,w in zip(R,W):
        if r['n'] in('Retmańska','Zdrojowa','Czeska'): continue
        d=[q[2]==0 and q[3] is not None and (q[4] or 0)+(q[5] or 0)>=3.5 for q in w]; g=[q[2]==0 for q in w]
        # krótkie przerwy (próg, przejście, zmiana nawierzchni) nie przerywają ulicy; reszta odpada od pierwszej dłuższej dziury
        t=[any(d[max(0,i-6):i+1]) and any(d[i:i+7]) and g[i] for i in range(len(d))]; pocz=kon=False
        if sum(t)>=.95*len(t) or r['n']=='Pułtuska' and sum(t)>120: t=[True]*len(t)
        if not all(t):
            i=t.index(False); j=len(t)-1-t[::-1].index(False); ile=(i,len(t)-1-j)
            if max(ile)*2<30: print('odrzut',r['n'],sum(t),len(t)); continue
            if ile[0]>=ile[1]: w=w[:i-2]; r['p']=[r['p'][0],w[-1][:2]]
            else: w=w[j+3:]; r['p']=[w[0][:2],r['p'][-1]]
            print('ucięte',r['n'],ile)
        # oś na środku jezdni; przy skrzyżowaniach zostaje oś z mapy
        P=[]; 
        for i,q in enumerate(w):
            L,Pp=q[4] or 0,q[5] or 0; a=w[max(0,i-1)]; b=w[min(len(w)-1,i+1)]; h=math.hypot(b[0]-a[0],b[1]-a[1]) or 1; ux,uy=(b[0]-a[0])/h,(b[1]-a[1])/h
            d=(L-Pp)/2 if L+Pp<9.5 and L<7 and Pp<7 else 0; d=max(-1,min(1,d)); P.append([q[0]-uy*d,q[1]+ux*d,L+Pp])
        P.append([*r['p'][-1],P[-1][2]]); P[0][:2]=r['p'][0]
        for _ in range(6): P=[P[0]]+[[(P[i-1][0]+2*P[i][0]+P[i+1][0])/4,(P[i-1][1]+2*P[i][1]+P[i+1][1])/4,P[i][2]] for i in range(1,len(P)-1)]+[P[-1]]
        sz=sorted(q[2] for q in P)[len(P)//2]; a,b=wez(r['p'][0]),wez(r['p'][-1])
        if a==b or any({e['a'],e['b']}=={a,b} and e['n']==r['n'] for e in E): continue
        L=sum(math.dist(p[:2],q[:2]) for p,q in zip(P,P[1:]))
        E.append(dict(a=a,b=b,n=r['n'],w=min(sz,8.5),v=13 if r['k']=='tertiary' else 8.3,p=[[round(q[0],2),round(q[1],2)] for q in P]))
        print('ok',r['n'],a,b,round(L),sz)
    st=[0]*len(N)
    for e in E: st[e['a']]+=1; st[e['b']]+=1
    print(len(N),len(E),'ślepe',[(i,[round(x) for x in N[i]]) for i in range(len(N)) if st[i]==1])
    json.dump(dict(n=[[round(x,2) for x in q] for q in N],e=E),open('/home/user/latka2.0/web/assets/ruch.json','w'),separators=(',',':'),ensure_ascii=False)
(przygotuj if sys.argv[1]=='1' else zloz)()
