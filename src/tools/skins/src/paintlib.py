import numpy as np
rng=np.random.default_rng(7);H=rng.random(1<<16)
def h(i,j,k): return H[(i*73856093^j*19349663^k*83492791)&65535]
def noise(a,b,c):
    i,j,k=[np.floor(q).astype(np.int64) for q in(a,b,c)];u,v,w=a-i,b-j,c-k
    u,v,w=[q*q*(3-2*q) for q in(u,v,w)];r=0
    for di in(0,1):
        for dj in(0,1):
            for dk in(0,1):
                r=r+(u if di else 1-u)*(v if dj else 1-v)*(w if dk else 1-w)*h(i+di,j+dj,k+dk)
    return r
def fbm(a,b,c,o=4):
    r=0;am=.5
    for _ in range(o): r=r+am*noise(a,b,c);a,b,c=a*2.03+7,b*2.03+3,c*2.03+5;am*=.5
    return r/(1-.5**o)
