import numpy as np,cv2,glob
D=sorted(glob.glob('/tmp/claude-tool-results/*/mcp-remote-devices-blob-17980181[6-9]*.jpg'))+sorted(glob.glob('/tmp/claude-tool-results/*/mcp-remote-devices-blob-179801823*.jpg'))[:0]
D=[f for f in D if 1798018160000<int(f.split('blob-')[1][:13])<1798018200000]; assert len(D)==10
S=5;W,H=2688,2400;X0,Z0=-6016,-6000   # note Z0 -6000 -> image z -6000..6000
im=np.zeros((H,W,3),np.uint8)
k=0
for z in(-4784,-2392,0,2392,4784):
  for x in(-2652,4062):
    a=cv2.imread(D[k]);k+=1;h,w=a.shape[:2];s=4.1
    # dest px -> source px
    M=np.float32([[S/s,0,((X0+S/2)-x)/s+w/2-.5],[0,S/s,((Z0+S/2)-z)/s+h/2-.5]])
    x0,x1=(0,int((705-X0)/S)) if x<0 else (int((705-X0)/S),W)
    y0=max(0,int((z-1196-Z0)/S));y1=min(H,int((z+1196-Z0)/S)+1)
    if z==4784:y1=H
    if z==-4784:y0=0
    t=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP if 0 else cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    im[y0:y1,x0:x1]=t[y0:y1,x0:x1]
d=np.load('/mnt/project-files/nature/terrain/map20_v142.npz')['h']
M=np.float32([[S/20,0,(X0+6016)/20],[0,S/20,(Z0+5984)/20]])
hh=cv2.warpAffine(d,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
b,g,r=[im[...,i].astype(int) for i in range(3)]
low=hh<4
water=(low&(((b>r+18)&(b>=g-6))|((b>=r+3)&(r>140)&(b>=g)))).astype(np.uint8)
water=cv2.morphologyEx(water,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
land=(hh>0).astype(np.uint8)
dist=cv2.distanceTransform(1-land,cv2.DIST_L2,5)*S
stops=[0,60,160,330,700,1500];cols=np.array([[214,232,150],[205,190,70],[186,146,42],[156,108,30],[134,82,24],[124,72,20]],float)  # BGR
sea=np.stack([np.interp(dist,stops,cols[:,c]) for c in range(3)],-1)
n=np.random.default_rng(1).normal(0,1,(H//4,W//4)).astype(np.float32);n=cv2.resize(cv2.GaussianBlur(n,(0,0),2),(W,H));sea+=n[...,None]*8
ph=im.astype(float)
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(float);hsv[...,2]*=.9;ph=cv2.cvtColor(hsv.clip(0,255).astype(np.uint8),cv2.COLOR_HSV2BGR).astype(float)
far=(dist>250)&low
nn,lab,st,_=cv2.connectedComponentsWithStats(((1-water)&low).astype(np.uint8))
small=st[:,4]<14
water[small[lab]&far]=1
a=cv2.GaussianBlur(water.astype(np.float32),(0,0),.8)[...,None]
o=(ph*(1-a)+sea*a).clip(0,255).astype(np.uint8)
# lakes: too bright blue
cv2.imwrite('sat.png',o);cv2.imwrite('prev.jpg',cv2.resize(o,(1344,1200),interpolation=cv2.INTER_AREA))

for j in range(3):
  for i in range(3): cv2.imwrite(f'out/tile_{j}{i}.png',o[j*800:j*800+800,i*896:i*896+896])
# round map: square of 21440 studs centred on the world, 1024 px
N=1024;sc=21440/N;pad=np.zeros((4288,4288,3),np.uint8);pad[:]=(124,72,20)
ox=(4288-W)//2;oy=(4288-H)//2;fe=np.ones((H,W),np.float32)
m=60;ramp=np.minimum.reduce([np.arange(W)[None].repeat(H,0),np.arange(W)[::-1][None].repeat(H,0),np.arange(H)[:,None].repeat(W,1),np.arange(H)[::-1][:,None].repeat(W,1)])
fe=np.clip(ramp/m,0,1)[...,None]
pad[oy:oy+H,ox:ox+W]=o*fe+np.array([124,72,20])*(1-fe)
cv2.imwrite('out/round.png',cv2.resize(pad,(N,N),interpolation=cv2.INTER_AREA))
F=sorted(f for f in glob.glob('/tmp/claude-tool-results/*/mcp-remote-devices-blob-*.jpg') if 1798018230000<int(f.split('blob-')[1][:13])<1798018276000)
P=[('air',2564,-2965,1,(2074,-3255,3054,-2675)),('base',6200,-196,.95,(5860,-485,6540,95)),('fac',155,-4727,1.2,(-280,-5095,590,-4362)),('ammo',-4880,-230,.7,(-5125,-442,-4635,-20)),('fuel',0,-1750,.55,(-190,-1915,190,-1585)),('port',5770,803,.85,(5470,545,6110,1060)),('city',3092,-1634,2,(2480,-2248,3700,-1020)),('ref',1892,-2130,.5,(1715,-2280,2226,-1980)),('power',-240,-2104,.5,(-435,-2255,-45,-1955)),('radar',-4116,-380,.4,(-4226,-500,-4006,-260)),('rig',4720,2705,.55,(4570,2560,4890,2860))]
assert len(F)==11,len(F)
import json;R={}
for f,(n,x,z,s,q) in zip(F,P):
  a=cv2.imread(f);h,w=a.shape[:2]
  c=[round((q[0]-x)/s+w/2),round((q[1]-z)/s+h/2),round((q[2]-x)/s+w/2),round((q[3]-z)/s+h/2)]
  c[1]=max(0,c[1]);c[3]=min(h,c[3]);a=a[c[1]:c[3],c[0]:c[2]]
  R[n]=[round(x+(c[0]-w/2)*s,1),round(z+(c[1]-h/2)*s,1),round(x+(c[2]-w/2)*s,1),round(z+(c[3]-h/2)*s,1)]
  a=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);a[...,2]=(a[...,2]*.9).astype(np.uint8);a=cv2.cvtColor(a,cv2.COLOR_HSV2BGR)
  hh_,ww=a.shape[:2];yy,xx=np.mgrid[:hh_,:ww];e=np.minimum.reduce([xx,ww-1-xx,yy,hh_-1-yy]);al=(np.clip(e/22,0,1)*255).astype(np.uint8)
  cv2.imwrite(f'out/d_{n}.png',np.dstack([a,al]));print(n,a.shape,R[n])
json.dump(R,open('rects.json','w'))
