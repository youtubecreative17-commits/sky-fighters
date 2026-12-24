import numpy as np
from mesh import V,N,T,comp,fn,A
S=1024; PAD=5
w=np.abs(fn).copy(); w[:,2]*=.6
ax=np.where(w.argmax(1)==0,np.where(fn[:,0]>0,0,1),np.where(w.argmax(1)==1,np.where(fn[:,1]>0,2,3),4))
charts=[]
for c in np.unique(comp):
    for a in range(5):
        k=np.where((comp==c)&(ax==a))[0]
        if len(k)==0: continue
        P=V[T[k]]
        u,v={0:(2,1),1:(2,1),2:(2,0),3:(2,0),4:(0,1)}[a]   # long axis z along the width
        q=P[:,:,[u,v]]; lo=q.reshape(-1,2).min(0); hi=q.reshape(-1,2).max(0)
        charts.append(dict(k=k,u=u,v=v,lo=lo,size=hi-lo))
def pack(d):
    r=[]
    for i,c in enumerate(charts):
        x,y=np.ceil(c['size']*d).astype(int)+2*PAD; rot=y>x
        r.append([i,max(x,y),min(x,y),rot])
    r.sort(key=lambda e:-e[2]); shelves=[];Y=0;pos={}
    for i,x,y,rot in r:
        for s in shelves:
            if s[0]+x<=S and y<=s[2]: pos[i]=(s[0],s[1],rot);s[0]+=x;break
        else:
            if Y+y>S: return None
            shelves.append([x,Y,y]);pos[i]=(0,Y,rot);Y+=y
    return pos
d=60.
while (pos:=pack(d)) is None: d*=.99
print('texels per stud',d,'charts',len(charts))
OV=[];ON=[];OU=[];OT=[]
TP=np.zeros((S,S,3));TN=np.zeros((S,S,3));TC=np.full((S,S),-1)
score=np.full((S,S),-9.)
idx=np.full((S,S),-1)
for i,c in enumerate(charts):
    x0,y0,rot=pos[i]; m={}
    for t in c['k']:
        tri=[]
        for vi in T[t]:
            if vi not in m:
                q=(V[vi][[c['u'],c['v']]]-c['lo'])*d+PAD
                px=np.array([x0+q[1],y0+q[0]]) if rot else np.array([x0+q[0],y0+q[1]])
                if rot: px=np.array([x0+q[1],y0+q[0]])
                m[vi]=len(OV);OV.append(V[vi]);ON.append(N[vi]);OU.append(px)
            tri.append(m[vi])
        OT.append(tri)
        # rasterise with a margin
        a,b,cc=[OU[q] for q in tri];den=(b[0]-a[0])*(cc[1]-a[1])-(cc[0]-a[0])*(b[1]-a[1])
        if abs(den)<1e-9: continue
        lo=np.maximum(np.floor(np.minimum(np.minimum(a,b),cc)).astype(int)-3,0);hi=np.minimum(np.ceil(np.maximum(np.maximum(a,b),cc)).astype(int)+3,S-1)
        X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5)
        l1=((X-a[0])*(cc[1]-a[1])-(cc[0]-a[0])*(Y-a[1]))/den;l2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/den;l0=1-l1-l2
        mn=np.minimum(np.minimum(l0,l1),l2)*np.sqrt(abs(den))
        P=V[T[t]]
        for (yy,xx) in np.argwhere(mn>-3):
            gy,gx=lo[1]+yy,lo[0]+xx
            if gy>=S or gx>=S: continue
            if idx[gy,gx]>=0 and mn[yy,xx]<TN[gy,gx,0]*0+(best:=score[gy,gx] if 'score' in globals() else -9): continue
            idx[gy,gx]=t; score[gy,gx]=min(mn[yy,xx],0) if 'score' in globals() else 0
            TP[gy,gx]=l0[yy,xx]*P[0]+l1[yy,xx]*P[1]+l2[yy,xx]*P[2];TN[gy,gx]=fn[t];TC[gy,gx]=comp[t]
OV=np.array(OV);ON=np.array(ON);OU=np.array(OU)/S;OT=np.array(OT)
np.savez('skin.npz',V=OV,N=ON,U=OU,T=OT,TP=TP,TN=TN,TC=TC,d=d)
print(len(OV),len(OT),(TC>=0).mean())
