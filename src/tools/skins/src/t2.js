const K=require('./skins.js');
const em={crimson:'phoenix',arctic:'falcon',neon:'dragon',tiger:'crown',storm:'shield',shark:'wolf'},st={crimson:'eyes',arctic:'seven',neon:'claws',tiger:'skull',storm:'bolt',shark:'shark'};const l=[];
for(const n in K){const o={...K[n],emblem:`tex_emblem_${em[n]}.png`,sticker:`tex_sticker_${st[n]}.png`,w:760,h:360,bg:'#8fb4d2',fov:24,at:[0,1,1]};const s=n=='arctic'||n=='shark'||n=='storm'?-1:1;l.push([`r_${n}_a.png`,{...o,eye:[50*s,10,14]}])}
require('./shot.js')(l);
