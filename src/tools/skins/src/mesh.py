# joins Body + Body2, cuts them into flat charts, packs an atlas; saves skin.npz
import sys; sys.path.insert(0,'/tmp/g')
import numpy as np
from glb import load,acc
j,bn=load('/mnt/user-data/uploads/SkyFighters_Models/SF_FighterPlayer.glb')
V=[];N=[];T=[];M=[];o=0
for mi in (0,1):
    p=j['meshes'][mi]['primitives'][0]
    P=acc(j,bn,p['attributes']['POSITION']);n=acc(j,bn,p['attributes']['NORMAL']);t=acc(j,bn,p['indices']).reshape(-1,3).astype(int)
    V.append(P);N.append(n);T.append(t+o);M+= [mi]*len(t);o+=len(P)
V=np.vstack(V).astype(float);N=np.vstack(N).astype(float);T=np.vstack(T);M=np.array(M)
# connected parts by position
key={};vid=np.array([key.setdefault(tuple(np.round(v,3)),len(key)) for v in V])
par=list(range(len(key)))
def f(a):
    while par[a]!=a: par[a]=par[par[a]];a=par[a]
    return a
for t in T:
    a,b,c=vid[t];par[f(a)]=f(b);par[f(b)]=f(c)
comp=np.array([f(vid[t[0]]) for t in T])
fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);A=np.linalg.norm(fn,axis=1)/2;fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-9)
if __name__=='__main__':
    for c in np.unique(comp):
        k=comp==c;q=V[T[k]].reshape(-1,3);print(c,M[k][0],k.sum(),round(A[k].sum(),1),q.min(0).round(2),q.max(0).round(2))
