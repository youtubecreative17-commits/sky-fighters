import numpy as np
from PIL import Image, ImageFilter
G='/mnt/project-files/target-map/game/'
R={"port":[5470.4,544.6,6109.6,1059.7],"city":[2479,-2248,3699,-1020],"rig":[4570.1,2559.8,4890.2,2860.1]}
whole=Image.new('RGB',(2688,2400))
for r in range(3):
  for c in range(3): whole.paste(Image.open(f'{G}tile_{r}{c}.png').convert('RGB'),(c*896,r*800))
def blue(a): 
  a=a.astype(int); return (a[...,2]>a[...,0]+38)&(a[...,2]>=a[...,1]-6)
for k,(x0,z0,x1,z1) in R.items():
  im=Image.open(f'{G}d_{k}.png').convert('RGBA'); a=np.array(im)
  W,H=im.size
  xs=x0+(np.arange(W)+.5)/W*(x1-x0); zs=z0+(np.arange(H)+.5)/H*(z1-z0)
  X,Z=np.meshgrid(xs,zs)
  if k=='city':
    # sea side of the promenade line (screen points -> world)
    zone=(X-3018)*0+1>0
    p1=np.array([2479+ (870/1641*0)+0,0]) if False else None
  if k=='port': zone=Z>845
  if k=='rig': zone=np.ones_like(X,bool)
  if k=='city':
    # promenade: from (3330+..) computed by the buildings: direction (0.63,-0.775)... use line through cafes shifted seaward
    ax,az=3066,-1159; bx,bz=3546,-1774
    nx,nz=-(bz-az),(bx-ax); L=np.hypot(nx,nz)
    zone=(((X-ax)*nx+(Z-az)*nz)/L>30)|((Z>-1230)&(X<2990))
  m=blue(a[...,:3])&zone
  M=Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
  al=(a[...,3]*(1-np.array(M)/255.)).astype('uint8'); a[...,3]=al
  out=Image.fromarray(a); out.save(f'/tmp/m/d_{k}2.png')
  bg=whole.crop([int((x0+6016)/5),int((z0+6000)/5),int((x1+6016)/5),int((z1+6000)/5)]).resize((W,H),Image.BILINEAR).convert('RGBA')
  bg.alpha_composite(out); bg.convert('RGB').save(f'/tmp/m/chk_{k}.jpg')
s=Image.new('RGB',(1950,620))
x=0
for k in R:
  i=Image.open(f'/tmp/m/chk_{k}.jpg'); s.paste(i,(x,0)); x+=i.width+5
s.save('/tmp/m/chk.jpg')
