# holes in the cabin: rays from the eye of the pilot and from outside through the windows; "back" = a face seen from behind (Roblox does not draw it). python3 holes.py OUT
import bpy,math,sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]+'/model.blend')
K=1.745;MID=10.4;G=-1.95
V=[];F=[];N=[]
for o in bpy.data.objects:
    if o.type!='MESH' or o.name.startswith(('Glass','Canopy')): continue
    b=len(V); V+=[o.matrix_world@v.co for v in o.data.vertices]
    for p in o.data.polygons: F.append([b+i for i in p.vertices]); N.append(o.name)
T=BVHTree.FromPolygons(V,F)
def m(p): return (round(p.x/K,2),round(MID-p.y/K,2),round(p.z/K,2))
for e in ((0,10.5398,2.6175),(.35,10.5,2.7),(-.35,10.5,2.7),(0,10.54,2.95)):
    e=Vector(e);C=Counter();S={};n=40000;tot=0
    for i in range(n):
        z=1-2*(i+.5)/n;a=i*2.399963;r=math.sqrt(1-z*z);d=Vector((r*math.cos(a),r*math.sin(a),z))
        h,nn,ix,t=T.ray_cast(e,d)
        if h is None: continue
        if nn.dot(d)>0:
            C[N[ix]]+=1; tot+=1; S.setdefault(N[ix],[]).append(m(h))
    print(tuple(e),'back',tot,dict(C)); 
    for k,v in S.items(): print('  ',k,v[::max(1,len(v)//12)][:13])
# coincident front/back pairs inside the cabin
e=Vector((0,10.54,2.6175));C=Counter();ex={}
for i in range(20000):
    z=1-2*(i+.5)/20000;a=i*2.399963;r=math.sqrt(1-z*z);d=Vector((r*math.cos(a),r*math.sin(a),z))
    h,nn,ix,t=T.ray_cast(e,d)
    if h is None or t>6: continue
    h2,n2,ix2,t2=T.ray_cast(e+d*(t+1e-4),d)
    if h2 and t2<.004 and nn.dot(d)*n2.dot(d)<0: C[N[ix],N[ix2]]+=1; ex.setdefault((N[ix],N[ix2]),[]).append(m(h))
print('coplanar',dict(C)); 
for k,v in ex.items(): print(k,v[::max(1,len(v)//10)])
# liner poking out: from outside, first hit is Cockpit although no window there
B=Counter();P=[]
c0=Vector((0,(MID-4.6)*K,1.2*K))
for i in range(40000):
    z=(i+.5)/40000;a=i*2.399963;r=math.sqrt(1-z*z);d=Vector((r*math.cos(a),r*math.sin(a),z))
    o=c0+d*60;h,nn,ix,t=T.ray_cast(o,-d)
    if h is not None and nn.dot(-d)>0: B[N[ix]]+=1;P.append((N[ix],m(h)))
print('outside back',dict(B),P[::max(1,len(P)//12)])
# from outside through the windows and at the sight eye, dense
import random
random.seed(1);
for nm,box in (('cabin',((-.75,.75),(3.4,5.7),(.8,1.9))),('eye',((-.3,.3),(2.7,3.3),(.6,1.15)))):
    C=Counter();P={}
    for i in range(60000):
        q=Vector(((random.uniform(*box[0]))*K,(MID-random.uniform(*box[1]))*K,random.uniform(*box[2])*K))
        z=random.uniform(-.1,1);a=random.uniform(0,6.283);r=math.sqrt(max(0,1-z*z));d=Vector((r*math.cos(a),r*math.sin(a),z))
        o=q+d*60;h,nn,ix,t=T.ray_cast(o,-d)
        if h is not None and nn.dot(-d)>1e-3: C[N[ix]]+=1;P.setdefault(N[ix],[]).append(m(h))
    print('OUT',nm,dict(C))
    for k,v in P.items(): print('  ',k,v[::max(1,len(v)//14)])
