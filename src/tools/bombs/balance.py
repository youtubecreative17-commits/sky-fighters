import numpy as np,collections
B=collections.OrderedDict()
for l in open('d.txt'):
    f=l.rstrip('\n').split('\t')
    b=B.setdefault(f[1],{'pad':(float(f[13]),float(f[14])),'t':collections.OrderedDict()})
    t=b['t'].setdefault(f[2],{'h':float(f[3]),'c':float(f[4]),'ch':f[5]=='1','p':(float(f[6]),float(f[7])),'s':[]})
    t['s'].append((f[8],*map(float,f[9:13])))
def dist(b,step=20):
    w,l=b['pad']; xs=np.arange(-w/2,w/2+1,step); ys=np.arange(-l/2,l/2+1,step)
    X,Y=np.meshgrid(xs,ys); X=X.ravel();Y=Y.ravel(); D=[]
    for t in b['t'].values():
        d=np.full(X.shape,1e9)
        for k,x,y,a,c in t['s']:
            cx,cy=t['p'][0]+x,t['p'][1]+y
            if k=='b': e=np.hypot(np.maximum(abs(X-cx)-a/2,0),np.maximum(abs(Y-cy)-c/2,0))
            else: e=np.maximum(np.hypot(X-cx,Y-cy)-a,0)
            d=np.minimum(d,e)
        D.append(d)
    return X,Y,np.array(D)
def dmg(d,full,R,D): return D*np.clip((R-d)/(R-full),0,1)*(d<R)
for full,R,D in [(30,110,700),(40,120,700),(40,130,700),(50,130,700),(40,130,800)]:
    out=[]
    for n,b in B.items():
        X,Y,d=dist(b); T=list(b['t'].values()); h=np.array([t['h'] for t in T]); c=np.array([t['c'] for t in T])
        a=dmg(d,full,R,D)
        def res(dm):
            dead=dm>=h[:,None]
            # chain
            P=np.array([t['p'] for t in T]); ch=np.array([t['ch'] for t in T])
            for _ in range(5):
                add=np.zeros_like(dm)
                for i in range(len(T)):
                    if ch[i]:
                        for j in range(len(T)):
                            if j!=i and ch[j] and np.hypot(*(P[i]-P[j]))<100: add[j]+=dead[i]*0.35*h[j]
                dead=dm+add>=h[:,None]
            return (c[:,None]*dead).sum(0)/c.sum()
        one=res(a)
        best=0;
        for i in range(0,a.shape[1]): best=max(best,res(a+a[:,[i]]).max())
        # typical: aim at good spot, 40-stud scatter: random spots near a building, two different buildings
        rng=np.random.default_rng(1); cen=np.array([t['p'] for t in T if t['h']>=300]); I=[]
        J=[]
        for _ in range(1500):
            p,q=cen[rng.choice(len(cen),2,replace=False)]
            for z,L in((p,I),(q,J)):
                z=z+rng.normal(0,35,2); L.append(np.argmin((X-z[0])**2+(Y-z[1])**2))
        ty=res(a[:,I]+a[:,J])
        out.append(f"{n[:9]}: best1 {one.max():.0%} best2 {best:.0%} typ {ty.mean():.0%}")
    print(full,R,D,' | '.join(out))
