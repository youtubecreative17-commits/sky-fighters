import numpy as np, json
from PIL import Image, ImageFilter
D=np.load('skin.npz');S=1024
P=D['TP'];N=D['TN'];C=D['TC'];x,y,z=P[...,0],P[...,1],P[...,2];ax=np.abs(x)
ok=C>=0
FINS=np.isin(C,[190,242,257,291]);FUS=np.isin(C,[105,138,159,208,160,218]);WING=np.isin(C,[170,226]);TAIL=np.isin(C,[178,234,245,277])
OUT=FINS&(np.sign(N[...,0])==np.sign(x))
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
def col(h): return np.array([int(h[i:i+2],16) for i in(0,2,4)],float)/255
def mix(a,b,t): t=np.clip(t,0,1)[...,None]; return a*(1-t)+b*t
def solid(h): return np.tile(col(h),(S,S,1))
def step(a,b,v): t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def dist(pts,a,b):   # distance of texels (a,b) to a polyline
    d=np.full((S,S),99.)
    for p,q in zip(pts,pts[1:]):
        p,q=np.array(p,float),np.array(q,float);e=q-p;t=np.clip(((a-p[0])*e[0]+(b-p[1])*e[1])/max((e@e),1e-9),0,1)
        d=np.minimum(d,np.hypot(a-p[0]-t*e[0],b-p[1]-t*e[1]))
    return d
fine=fbm(x*6,y*6,z*6,3);big=fbm(x*.35,y*.35,z*.35,3)
def finish(c,wear=.12,lines=.35):
    # panel lines, streaks along the flow, a little dirt near the joints
    L=np.zeros((S,S))
    for zz in(-9.4,-6.2,-3.1,.2,3.6,6.4,9.0): L=np.maximum(L,(1-step(.02,.06,np.abs(z-zz)))*~FINS)
    for xx in(4.4,6.9,9.4): L=np.maximum(L,(1-step(.02,.06,np.abs(ax-xx)))*(WING|TAIL))
    for yy in(2.6,4.4): L=np.maximum(L,(1-step(.02,.06,np.abs(y-yy)))*FINS)
    streak=fbm(x*5,y*5,z*.35,3)
    # every panel a slightly different tone, a light edge behind each joint
    zi=np.digitize(z,(-9.4,-6.2,-3.1,.2,3.6,6.4,9.0));xi=np.digitize(ax,(4.4,6.9,9.4));yi=np.digitize(y,(2.6,4.4))*FINS
    tone=h(zi*3+xi*17+yi*5,(x>0)*7+C.astype(int),zi+xi)
    c=c*(1+.10*(tone-.5))[...,None]
    E=np.zeros((S,S))
    for zz in(-9.4,-6.2,-3.1,.2,3.6,6.4,9.0): E=np.maximum(E,(1-step(.03,.07,np.abs(z-zz+.09)))*~FINS)
    c=c+(.05*E)[...,None]
    c=c*(1-lines*L)[...,None]
    c=c*(1+wear*(streak-.5)*1.4+wear*(fine-.5)*.6)[...,None]
    c=c*(1-.10*step(.55,.8,big))[...,None]
    return np.clip(c,0,1)
def save(name,c):
    im=np.where(ok[...,None],c,0);a=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8))
    m=Image.fromarray((ok*255).astype(np.uint8))
    # spread the edges so small sizes do not bleed
    base=a.copy()
    for _ in range(4):
        b=np.asarray(base.filter(ImageFilter.BoxBlur(2)),float);w=np.asarray(m.filter(ImageFilter.BoxBlur(2)),float)/255
        g=np.where(w[...,None]>.01,b/np.maximum(w[...,None],.01),0);o=np.asarray(m)>0
        base=Image.fromarray(np.where(o[...,None],np.asarray(base),np.clip(g,0,255)).astype(np.uint8));m=Image.fromarray(((o|(w>.01))*255).astype(np.uint8))
    base.save(name+'.png')
lines={}  # glowing ribbons: list of (view, polyline, width)
def bolt(a,b,n,amp,seed):
    r=np.random.default_rng(seed);a,b=np.array(a,float),np.array(b,float);p=np.array([-(b-a)[1],(b-a)[0]]);p/=np.hypot(*p)
    q=[a+(b-a)*t+(0 if i in(0,n) else 1)*p*r.uniform(-amp,amp) for i,t in enumerate(np.linspace(0,1,n+1))]
    return [list(map(float,k)) for k in q]
def halo(c,ls,color,r,k=.8):
    for view,pts,w in ls:
        if view=='top': d=dist(pts,ax,z);s=(N[...,1]>.35)&~FINS
        elif view=='fin': d=dist(pts,z,y);s=OUT
        c=mix(c,col(color)[None,None],k*np.exp(-(np.maximum(d-w/2,0)/r)**1.2)*s)
    return c

# 1 crimson: graphite, red glowing cuts, dark red patches
L=[('top',[(2.9,3.0),(5.2,-.6),(4.6,-1.6),(8.6,-5.2)],.17),('top',[(6.0,-3.4),(9.9,-4.4),(11.3,-6.6)],.11),('top',[(.75,12),(1.35,8.4),(1.0,6.2),(1.9,2.8)],.13),('top',[(1.9,1.2),(1.3,-2.4),(2.2,-5.0),(1.5,-9.5)],.12),('top',[(2.8,-11.2),(4.9,-13.4),(6.3,-15.9)],.12),('fin',[(-8.0,1.4),(-10.2,3.2),(-9.6,3.9),(-12.4,6.1)],.14)]
lines['crimson']=('E8202A',L)
c=mix(solid('23262b'),col('15171b'),step(.45,.6,fbm(x*.5+3,y*.5,z*.3,4)))
c=mix(c,col('6e1018'),step(.60,.64,fbm(x*.55+20,y*.55,z*.28+4,4))*.85)
c=mix(c,col('8e141c'),(ax>10.6)*1.*WING);c=mix(c,col('7d1219'),FINS*(y>5.6)*1.)
save('crimson',halo(finish(c),L,'9a1018',.35))

# 2 arctic: teal and white digital camouflage (as on the photo with the pixel pattern)
px=.62;qx,qy,qz=[(np.floor(q/px)+.5)*px for q in(x,y,z)]
f=fbm(qx*.33,qy*.33,qz*.2+3,3)+.10*(h(*[np.floor(q/px).astype(np.int64) for q in(x,y,z)])-.5)
edge=np.where(WING|TAIL,(ax-6.8)*.05,0)+np.where(FUS,-.05,0)
c=solid('d9e2e6');c=mix(c,col('9fb9c4'),(f-edge>.47)*1.);c=mix(c,col('4f8494'),(f-edge>.54)*1.);c=mix(c,col('2f5b6b'),(f-edge>.64)*1.)
c=mix(c,col('dfe7ea'),(N[...,1]<-.4)*~FINS*.9);save('arctic',finish(c))

# 3 neon: violet with a grid, turquoise contour
L=[('top',[(2.75,2.0),(11.2,-4.6),(11.2,-7.2),(2.75,-7.7)],.16),('top',[(.55,12.2),(1.55,4.2),(1.55,-3)],.13),('top',[(2.4,-11.0),(6.4,-14.6),(6.4,-16.0)],.13),('fin',[(-7.9,1.3),(-11.2,6.1),(-12.7,6.1)],.15)]
L2=[('top',[(3.4,-1.2),(8.3,-4.9),(8.3,-6.6)],.12),('top',[(5.4,-3.4),(5.4,-7.2)],.09)]
lines['neon']=('22E6E0',L);lines['neon2']=('FF3BD0',L2)
c=mix(solid('4a1670'),col('2c0d4d'),step(-2,9,-z)*.8);c=mix(c,col('8a1f9c'),step(8.6,11.5,z)*.9)
g=np.minimum(np.abs((x/1.15)%1-.5),np.abs((z/1.15)%1-.5));c=mix(c,col('a33fd0'),(1-step(.0,.045,.5-np.maximum(np.abs((x/1.15)%1-.5),np.abs((z/1.15)%1-.5))))*(WING|TAIL)*(N[...,1]>.35)*.7)
c=mix(c,col('1fb9c0'),(ax<.45)*(N[...,1]>.35)*FUS*(z<3.4)*.85)
c=mix(c,col('ff9a3c'),np.exp(-((ax-6.6)**2+((z+3.2)*1.8)**2)/.9)*(N[...,1]>.35)*WING*.75)
save('neon',halo(halo(finish(c,.08,.2),L,'19a7ad',.3,.6),L2,'b8269a',.3,.6))

# 4 tiger: orange back, light belly, black stripes
w1=fbm(x*.45,y*.45,z*.45,3);s=np.sin((z*1.0+ (ax+np.abs(y-1)*.9)*.55)*3.0+w1*9+np.sign(x)*.6)
taper=fbm(x*.9+9,y*.9,z*.6,3)
c=mix(solid('d9791c'),col('f0b545'),step(.35,.75,fbm(x*.4,y*.4+4,z*.3,3)));c=mix(c,col('c25a12'),(WING|TAIL)*step(3,11,ax)*.6)
c=mix(c,col('eadfc6'),(N[...,1]<-.35)*~FINS*.85);c=mix(c,col('ecdcb6'),FINS*step(4.6,6.2,y)*.8)
c=mix(c,col('16130f'),step(-.05,.18,s-.35-(taper-.5)*1.6));save('tiger',finish(c))

# 5 storm: night blue clouds with lightning
L=[('top',bolt((2.7,2.2),(11.0,-5.4),7,.75,1),.17),('top',bolt((6.2,-1.8),(8.6,-7.4),4,.45,2),.10),('top',bolt((4.6,-.4),(4.2,-7.2),5,.45,3),.10),('top',bolt((.5,12.4),(1.5,3.2),6,.32,4),.13),('top',bolt((1.4,2.8),(1.2,-9),8,.42,5),.12),('top',bolt((2.3,-11.2),(6.4,-15.6),4,.35,6),.11),('fin',bolt((-8.2,1.3),(-12.0,6.2),5,.4,7),.14),('fin',bolt((-10.0,3.6),(-12.6,3.1),3,.25,8),.08)]
lines['storm']=('BFE4FF',L)
n=fbm(x*.3,y*.4,z*.3,5);c=mix(solid('101a2c'),col('3f5878'),step(.42,.68,n));c=mix(c,col('7e97b4'),step(.62,.78,n)*.7)
save('storm',halo(finish(c,.08,.2),L,'8fc4ff',.45,.85))

# 6 shark: two greys, wavy border, red tips
b=.35+.35*np.sin(z*.55)+.5*(fbm(z*.5,x*0,y*0,2)-.5)
c=mix(solid('5d6b76'),col('4b5862'),step(.45,.6,fbm(x*.4,y*.4,z*.3+9,3)));belly=((N[...,1]<-.3)&~FINS)|(FUS&(y<b)&(np.abs(N[...,0])>.3))
c=mix(c,col('c9d2d6'),belly*1.);c=mix(c,col('b3202a'),FINS*(y>5.5)*1.);c=mix(c,col('b3202a'),WING*(ax>10.7)*1.);c=mix(c,col('eef1f2'),FINS*((y>5.25)&(y<=5.5))*1.);c=mix(c,col('eef1f2'),WING*((ax>10.45)&(ax<=10.7))*1.)
save('shark',finish(c,.2))
json.dump(lines,open('lines.json','w'))
