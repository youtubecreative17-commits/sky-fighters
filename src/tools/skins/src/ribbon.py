# glowing lines as thin strips lying on the skin; patches for emblem and sticker; writes glb files
import numpy as np, json, struct
D=np.load('skin.npz');V,T,N,U=D['V'],D['T'],D['N'],D['U']
from mesh import V as V0,T as T0,comp,fn
FIN=np.isin(comp,[190,242,257,291])
def surf(view,a,b,side):
    """top: a=|x| b=z -> y ; fin: a=z b=y -> x (outer side)"""
    k=(~FIN&(fn[:,1]>.2)) if view=='top' else (FIN&(np.sign(fn[:,0])==side)&(np.abs(fn[:,0])>.5)&(V0[T0[:,0],0]*side>0))
    if view=='side': k=((comp==105)&(fn[:,0]*side>.12)&(V0[T0].mean(1)[:,0]*side>0))
    I=(0,2,1) if view=='top' else (2,1,0)
    P=V0[T0[k]][:,:,I];q=np.array([a*side if view=='top' else a,b])
    A,B,C=P[:,0],P[:,1],P[:,2];den=(B[:,0]-A[:,0])*(C[:,1]-A[:,1])-(C[:,0]-A[:,0])*(B[:,1]-A[:,1])
    den=np.where(abs(den)<1e-9,1e-9,den)
    l1=((q[0]-A[:,0])*(C[:,1]-A[:,1])-(C[:,0]-A[:,0])*(q[1]-A[:,1]))/den;l2=((B[:,0]-A[:,0])*(q[1]-A[:,1])-(q[0]-A[:,0])*(B[:,1]-A[:,1]))/den
    m=(l1>-1e-4)&(l2>-1e-4)&(l1+l2<1.0001)
    if not m.any(): return None
    h=A[:,2]+l1*(B[:,2]-A[:,2])+l2*(C[:,2]-A[:,2]);h=h[m]
    return h.max() if view=='top' else h[np.argmax(h*side)]
UP=.035
def place(view,a,b,side,up=UP):
    h=surf(view,a,b,side)
    if h is None: return None
    return np.array([a*side,h+up,b]) if view=='top' else np.array([h+up*side,b,a])
def strips(lines):
    VV=[];TT=[]
    for view,pts,w in lines:
        for side in(1,-1):
            q=[];pts=[np.array(p) for p in pts]
            for i,(p,r) in enumerate(zip(pts,pts[1:])):
                n=max(1,int(np.ceil(np.hypot(*(r-p))/.45)));q+=[p+(r-p)*t/n for t in range(n)]
            q.append(pts[-1]);prev=None
            for i,p in enumerate(q):
                d=q[min(i+1,len(q)-1)]-q[max(i-1,0)];d/=max(np.hypot(*d),1e-9);nn=np.array([-d[1],d[0]])
                ww=w*(1 if 0<i<len(q)-1 else .25)
                a=place(view,*(p+nn*ww/2),side);b=place(view,*(p-nn*ww/2),side)
                cur=None
                if a is not None and b is not None and np.linalg.norm(a-b)<ww*2.2:
                    cur=len(VV);VV+=[a,b]
                    if prev is not None and np.linalg.norm(VV[prev]-a)<.9:
                        t=[[prev,prev+1,cur],[prev+1,cur+1,cur]]
                        g=np.cross(VV[t[0][1]]-VV[t[0][0]],VV[t[0][2]]-VV[t[0][0]]);out=np.array([0,1,0]) if view=='top' else np.array([side,0,0])
                        TT+= t if g@out>0 else [x[::-1] for x in t]
                prev=cur
    return np.array(VV),np.array(TT)
def patch(view,a0,a1,b0,b1,n,m,sides=(1,-1),up=.06):
    """picture 0..1 over a rectangle of the skin; its right edge is always towards the nose"""
    VV=[];UU=[];TT=[]
    for side in sides:
        g={}
        for i in range(n+1):
            for k in range(m+1):
                u,v=i/n,k/m;p=place(view,a0+(a1-a0)*u,b0+(b1-b0)*v,side,up)
                if p is None: continue
                # seen from the side: the nose is on the right for x>0 ... keep the text readable
                g[i,k]=len(VV);VV.append(p);UU.append((u,1-v) )
        for i in range(n):
            for k in range(m):
                c=[g.get(q) for q in((i,k),(i+1,k),(i+1,k+1),(i,k+1))]
                if None in c: continue
                for t in([c[0],c[1],c[2]],[c[0],c[2],c[3]]):
                    q=np.cross(VV[t[1]]-VV[t[0]],VV[t[2]]-VV[t[0]]);TT.append(t if q[0]*side>0 else t[::-1])
    return np.array(VV),np.array(TT),np.array(UU)
def normals(V,T):
    n=np.zeros_like(V);f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])
    for i in range(3): np.add.at(n,T[:,i],f)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def glb(path,parts):
    bn=b'';views=[];accs=[];meshes=[];nodes=[]
    def add(a,typ,ct,target):
        nonlocal bn
        a=np.ascontiguousarray(a);views.append(dict(buffer=0,byteOffset=len(bn),byteLength=a.nbytes,target=target));bn+=a.tobytes();bn+=b'\0'*(-len(bn)%4)
        q=dict(bufferView=len(views)-1,componentType=ct,count=len(a) if typ!='SCALAR' else a.size,type=typ)
        if typ=='VEC3': q['min']=a.min(0).tolist();q['max']=a.max(0).tolist()
        accs.append(q);return len(accs)-1
    for name,V,T,N,U in parts:
        at=dict(POSITION=add(V.astype(np.float32),'VEC3',5126,34962),NORMAL=add(N.astype(np.float32),'VEC3',5126,34962),TEXCOORD_0=add(U.astype(np.float32),'VEC2',5126,34962))
        meshes.append(dict(name=name,primitives=[dict(attributes=at,indices=add(T.astype(np.uint16).ravel(),'SCALAR',5123,34963),material=len(meshes))]));nodes.append(dict(mesh=len(meshes)-1,name=name))
    js=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,accessors=accs,bufferViews=views,buffers=[dict(byteLength=len(bn))],
        materials=[dict(name='M_'+p[0],pbrMetallicRoughness=dict(baseColorFactor=[.8,.8,.8,1],metallicFactor=0,roughnessFactor=.5)) for p in parts])
    s=json.dumps(js).encode();s+=b' '*(-len(s)%4)
    open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(s)+len(bn))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(bn),0x004E4942)+bn)
if __name__=='__main__':
    parts=[('Skin',V,T,N,U)]
    for k,(c,L) in json.load(open('lines.json')).items():
        v,t=strips(L);print(k,len(v),len(t));parts.append(('Glow_'+k,v,t,normals(v,t),np.zeros((len(v),2))))
    P=[]
    for n,q in(('Emblem',patch('fin',-13.6,-9.8,1.8,5.6,24,24)),('StickerA',patch('side',5.6,11.6,-1.2,1.3,48,20,(1,)))
        ,('StickerB',patch('side',5.6,11.6,-1.2,1.3,48,20,(-1,)))):
        V,T,U=q;print(n,len(V),len(T),((V.min(0)+V.max(0))/2).round(4),(V.max(0)-V.min(0)).round(4));P.append((n,V,T,normals(V,T),U))
    glb('SF_JetSkin.glb',parts+P);glb('SF_JetPatches.glb',P)
