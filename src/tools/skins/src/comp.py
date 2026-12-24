# paint + shadows and worn edges baked in Blender (bake_masks.png: wide shadow, edges, close shadow)
import numpy as np
from PIL import Image
from paintlib import fbm
D=np.load('skin.npz');P=D['TP'];ok=D['TC']>=0;x,y,z=P[...,0],P[...,1],P[...,2]
M=np.asarray(Image.open('bake_masks.png').convert('RGB'),float)/255
print('overlap',(M.max(2)>0)[ok].mean())
n=fbm(x*3.2,y*3.2,z*1.4,4);n2=fbm(x*9,y*9,z*4,2);st=fbm(x*4,y*4,z*.3,3)
ao=.60+.40*M[...,0]**.8;cl=.72+.28*M[...,2]
grime=(1-M[...,2])*np.clip((st-.35)*2.4,0,1)
edge=np.clip(M[...,1]*1.3,0,1)
chip=edge*np.clip((n*.6+n2*.4-.53)*14,0,1)
soft=edge*.16
metal={'crimson':(.42,.43,.46),'arctic':(.80,.82,.84),'neon':(.62,.45,.80),'tiger':(.78,.76,.70),'storm':(.46,.52,.60),'shark':(.76,.78,.80)}
for k,mc in metal.items():
    c=np.asarray(Image.open(k+'.png').convert('RGB'),float)/255
    c=c*(1+soft)[...,None];c=c+(np.array(mc)-c)*(chip*.75)[...,None]
    c=c*(ao*cl*(1-.35*grime))[...,None]*1.06
    Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)).save('b_'+k+'.png')
