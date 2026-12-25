import numpy as np, trimesh
S=20
def lathe(prof):
    V=[];F=[]
    for z,r in prof:
        for k in range(S):
            a=2*np.pi*k/S; V.append((r*np.cos(a),r*np.sin(a),z))
    for i in range(len(prof)-1):
        for k in range(S):
            a,b=i*S+k,i*S+(k+1)%S; c,d=a+S,b+S
            F+= [(a,c,b),(b,c,d)]
    m=trimesh.Trimesh(V,F,process=True); m.fix_normals(); return m
# nose looks to -z, 9 long
R=.68
body=lathe([(-4.5,.0),(-4.48,.13),(-4.3,.16),(-4.25,.24),(-3.7,.42),(-3.0,.57),(-2.2,.66),(-1.2,R),(.6,R),(1.4,.63),(2.2,.52),(3.0,.38),(4.3,.27),(4.35,.0)])
lug=[trimesh.creation.box((.16,.3,.34),trimesh.transformations.translation_matrix((0,R+.08,z))) for z in(-1.0,.5)]
bands=[lathe([(z-w,rr-.05),(z-w,rr+.018),(z+w,rr2+.018),(z+w,rr2-.05)]) for z,w,rr,rr2 in((-2.95,.11,.565,.592),(-2.55,.07,.622,.635))]
fins=[]
for k in range(4):
    a=np.pi/4+k*np.pi/2
    pts=np.array([(.3,2.2),(1.12,3.35),(1.12,4.5),(.2,4.5)]); t=.045
    V=[(x,s*t,z) for s in(-1,1) for x,z in pts]
    f=trimesh.convex.convex_hull(np.array(V)); f.apply_transform(trimesh.transformations.rotation_matrix(a,(0,0,1))); fins.append(f)
o=lathe([(3.55,1.02),(3.55,1.08),(4.4,1.08),(4.4,1.02),(3.55,1.02)]); fins.append(o)
sc=trimesh.Scene()
for n,m in(('BombBody',trimesh.util.concatenate([body]+lug)),('BombBand',trimesh.util.concatenate(bands)),('BombFins',trimesh.util.concatenate(fins))):
    m.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=n)); sc.add_geometry(m,node_name=n,geom_name=n); print(n,len(m.faces),m.bounds.round(2).tolist())
sc.export('/mnt/project-files/bombs/SF_Bomb.glb')
