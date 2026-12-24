const K=require('./skins.js');const l=[];for(const n in K){l.push([`r_${n}_a.png`,{...K[n],w:760,h:440,eye:[34,17,38],bg:'#8fb4d2',fov:33}]);}
require('./shot.js')(l);
