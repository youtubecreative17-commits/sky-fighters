import math
def mir(s): return f'<g>{s}</g><g transform="translate(512 0) scale(-1 1)">{s}</g>'
A={}
# wing: feathers as curved blades, from the shoulder outwards
def wing(col,edge,n=6,x0=236,y0=250,up=1.0,ln=205):
    s=''
    for i in range(n):
        t=i/(n-1);a=math.radians(205+ (100*t if up>=1 else 70*t)-52);L=ln*(1-.42*t**1.0) if up<1 else ln*(.62+.38*math.sin(math.pi*(1-t)*.62+.35))
        bx,by=x0-8*i*.3,y0+20*(1-t)-38*t+18
        a=math.radians(232-86*t) if True else a
        dx,dy=math.cos(a),math.sin(a);nx,ny=-dy,dx;w=21
        ex,ey=bx+dx*L,by+dy*L
        s=f'<path d="M{bx+nx*w*.6:.0f} {by+ny*w*.6:.0f} Q{bx+dx*L*.55+nx*w*1.7:.0f} {by+dy*L*.55+ny*w*1.7:.0f} {ex:.0f} {ey:.0f} Q{bx+dx*L*.6-nx*w*.5:.0f} {by+dy*L*.6-ny*w*.5:.0f} {bx-nx*w*.8:.0f} {by-ny*w*.8:.0f}Z" fill="{col}" stroke="{edge}" stroke-width="5" stroke-linejoin="round"/>'+s
    return s
E1='#1b2634'
A['falcon']=f'''<g stroke="{E1}" stroke-width="8" stroke-linejoin="round"><path d="M300 96 C222 58 132 74 60 134 L128 134 C96 154 74 180 58 214 L122 196 C98 226 86 256 82 292 L138 254 C124 292 122 324 130 360 L172 308 C170 350 180 384 204 420 L226 356 C240 396 262 428 300 456 C292 404 300 366 322 336 C346 312 352 296 346 268 L300 96Z" fill="#dfe7ee"/>
<path d="M204 420 L226 356 C240 396 262 428 300 456 C292 404 300 366 322 336 L268 276 C230 300 206 350 204 420Z M130 360 L172 308 C190 280 214 262 246 252 L206 222 C164 246 136 296 130 360Z" fill="#8fa2b4"/><path d="M82 292 L138 254 C164 232 190 220 222 214 L196 180 C146 196 104 236 82 292Z M58 214 L122 196 C150 182 178 176 212 178 L200 140 C146 142 92 170 58 214Z" fill="#b4c2cf"/>
<path d="M300 96 C356 92 410 122 440 168 C462 202 466 244 446 292 C436 262 420 246 392 240 C372 262 346 270 318 262 C296 244 286 216 292 190Z" fill="#f6b52e"/><path d="M392 240 C360 236 330 226 300 206 L318 262 C346 270 372 262 392 240Z" fill="#c47f12"/>
<path d="M300 96 C330 100 352 116 362 140 C340 176 316 196 278 206 C262 176 250 150 230 128 C250 104 276 96 300 96Z" fill="#ffffff"/><path d="M250 150 C282 142 318 146 350 164 L336 182 C308 190 282 180 262 166Z" fill="#1b2634"/><path d="M288 160 L332 168 L320 180 L298 176Z" fill="#4cc3ff" stroke="none"/><path d="M226 124 C268 120 320 128 364 160 L356 134 C330 108 270 96 226 124Z" fill="#dfe7ee"/><path d="M398 172 L416 184" stroke-width="9" stroke-linecap="round"/></g>'''
R='#3a0708'
def flame(x,y,l,a,w,c): 
    a=math.radians(a);dx,dy=math.cos(a),math.sin(a);nx,ny=-dy,dx
    return f'<path d="M{x+nx*w:.0f} {y+ny*w:.0f} C{x+dx*l*.4+nx*w*1.8:.0f} {y+dy*l*.4+ny*w*1.8:.0f} {x+dx*l*.6-nx*w*.6:.0f} {y+dy*l*.6-ny*w*.6:.0f} {x+dx*l+nx*w*1.5:.0f} {y+dy*l+ny*w*1.5:.0f} C{x+dx*l*.75-nx*w*1.6:.0f} {y+dy*l*.75-ny*w*1.6:.0f} {x+dx*l*.3-nx*w*1.6:.0f} {y+dy*l*.3-ny*w*1.6:.0f} {x-nx*w:.0f} {y-ny*w:.0f}Z" fill="{c}" stroke="{R}" stroke-width="5" stroke-linejoin="round"/>'
half=''.join(flame(232,262-i*4,l,a,15,c) for i,(l,a,c) in enumerate([(150,158,'#b0121b'),(178,176,'#c8171f'),(204,196,'#de2028'),(216,216,'#ee2f2f'),(214,234,'#f7472f')]))+''.join(flame(246,350,l,a,11,c) for l,a,c in[(130,128,'#c8171f'),(150,108,'#ee2f2f')])
A['phoenix']=mir(half)+f'''<path d="M256 90 C290 96 304 122 292 150 C288 172 282 184 292 210 C308 252 300 306 276 348 L256 470 L236 348 C212 306 204 252 220 210 C230 184 224 172 220 150 C208 122 222 96 256 90Z" fill="#e3242b" stroke="{R}" stroke-width="7" stroke-linejoin="round"/>
<path d="M256 92 C250 66 258 46 280 32 C274 54 280 66 272 94Z M250 94 C236 74 236 58 246 40 C250 60 262 74 262 92Z" fill="#f7772f" stroke="{R}" stroke-width="5"/><path d="M256 146 L276 138 L262 170 L256 186 L250 170 L236 138Z" fill="#ffc23a" stroke="{R}" stroke-width="4"/>
<path d="M256 214 C278 246 276 286 256 330 C236 286 234 246 256 214Z" fill="#ff8a35"/>'''
G='#222b35'
A['wolf']=mir(f'''<path d="M256 150 L214 132 L150 44 C132 92 126 134 136 178 L92 226 L122 236 L84 292 L124 296 L104 348 L150 340 L150 388 L190 372 L212 432 L256 468Z" fill="#aab6c2" stroke="{G}" stroke-width="8" stroke-linejoin="round"/>
<path d="M160 78 C150 112 150 140 160 166 L196 148Z" fill="#59656f"/><path d="M256 150 L214 170 L160 214 L178 262 L214 282 L232 372 L256 392Z" fill="#dfe6ec"/><path d="M256 150 L236 168 L246 262 L256 270Z" fill="#8a97a4"/>
<path d="M164 230 L222 262 L212 276 L180 262Z" fill="#ffcc3d" stroke="{G}" stroke-width="6" stroke-linejoin="round"/><circle cx="204" cy="262" r="6" fill="{G}"/>
<path d="M124 296 L176 300 L150 340Z M150 388 L200 340 L190 372Z" fill="#7d8a97"/><path d="M256 340 L228 346 L236 368 L256 382Z" fill="{G}"/><path d="M256 402 L222 392 L200 366 L212 414 L256 430Z" fill="{G}"/><path d="M222 394 L230 412 L238 398Z" fill="#fff"/>''')
B='#4a3207'
A['crown']=mir(wing('#f3bd37',B,5,196,316,1,170))+f'''<path d="M150 214 L196 270 L222 176 L256 252 L290 176 L316 270 L362 214 L344 356 L168 356Z" fill="#ffd24a" stroke="{B}" stroke-width="9" stroke-linejoin="round"/>
<path d="M168 356 H344 L340 396 H172Z" fill="#e39d1f" stroke="{B}" stroke-width="9" stroke-linejoin="round"/><g stroke="{B}" stroke-width="7"><circle cx="150" cy="204" r="17" fill="#ffe38a"/><circle cx="222" cy="164" r="18" fill="#ffe38a"/><circle cx="290" cy="164" r="18" fill="#ffe38a"/><circle cx="362" cy="204" r="17" fill="#ffe38a"/></g>
<path d="M256 288 L280 316 L256 344 L232 316Z" fill="#e5383b" stroke="{B}" stroke-width="6"/><circle cx="200" cy="376" r="9" fill="#fff0b8"/><circle cx="256" cy="376" r="9" fill="#fff0b8"/><circle cx="312" cy="376" r="9" fill="#fff0b8"/>'''
A['shield']='''<path d="M256 46 C300 84 366 98 430 92 C438 260 394 392 256 470 C118 392 74 260 82 92 C146 98 212 84 256 46Z" fill="#0f2f55" stroke="#4cc3ff" stroke-width="20" stroke-linejoin="round"/>
<path d="M256 92 C296 120 344 132 392 130 C392 262 356 362 256 424 C156 362 120 262 120 130 C168 132 216 120 256 92Z" fill="#17508a" stroke="#0a2340" stroke-width="8"/><path d="M296 118 L176 274 H246 L210 404 L344 226 H268Z" fill="#e9f8ff" stroke="#0a2340" stroke-width="9" stroke-linejoin="round"/>'''
P='#1d0a33'
A['dragon']=f'''<g stroke="{P}" stroke-width="8" stroke-linejoin="round"><path d="M172 470 C110 420 82 348 96 276 C104 230 130 196 160 172 L112 176 L150 134 L96 118 L168 102 L140 58 L214 88 L222 34 L262 86 C320 84 366 106 392 142 L452 186 L460 218 L434 236 L402 226 L432 254 L398 264 L340 238 C312 236 296 252 294 280 C292 322 330 340 346 376 C356 406 340 446 300 470 C314 430 300 404 268 386 C268 424 236 460 172 470Z" fill="#8a35e0"/>
<path d="M150 440 C128 380 134 318 172 270 C196 240 232 224 262 220 C224 262 224 318 252 360 C214 356 172 384 150 440Z" fill="#5a1fa3"/><path d="M292 150 L356 158 L330 184 L300 176Z" fill="#ffe14a"/></g><path d="M330 160 L336 178" stroke="{P}" stroke-width="7"/>
<path d="M398 226 L388 208 L416 212Z M372 232 L366 210 L390 216Z M432 236 L424 214 L450 214Z" fill="#fff" stroke="{P}" stroke-width="4"/><path d="M432 182 L446 190" stroke="{P}" stroke-width="8" stroke-linecap="round"/><path d="M214 88 L238 118 M168 102 L204 134 M150 134 L188 158 M112 176 L170 188" stroke="{P}" stroke-width="7" stroke-linecap="round"/>'''
# stickers: 2.4 : 1 picture 1024 x 427, the nose is on the right
W=1024;HH=427
S={}
up=[(130,150),(330,118),(560,128),(780,160),(930,214)];
def bez(p,t):
    q=list(p)
    while len(q)>1:q=[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for a,b in zip(q,q[1:])]
    return q[0]
lo=[(130,150),(150,330),(420,420),(760,330),(930,214)]
def teeth(cur,n,l,sg):
    s=''
    for i in range(n):
        a,m,b=[bez(cur,.05+.86*(i+k)/n) for k in(0,.5,1)];s+=f'<path d="M{a[0]:.0f} {a[1]-sg*4:.0f} L{m[0]+6:.0f} {m[1]+sg*l*(1-.45*i/n):.0f} L{b[0]:.0f} {b[1]-sg*4:.0f}Z" fill="#fff" stroke="#181818" stroke-width="5" stroke-linejoin="round"/>'
    return s
path='M'+' L'.join(f'{x:.0f} {y:.0f}' for x,y in [bez(up,i/20) for i in range(21)]+[bez(lo,1-i/20) for i in range(21)])+'Z'
S['shark']=f'<path d="{path}" fill="#c51f2a" stroke="#141414" stroke-width="26" stroke-linejoin="round"/><path d="{path}" fill="#7a0d15" stroke="#e8e8e8" stroke-width="9"/><path d="M200 270 C380 250 560 300 720 262 C600 330 400 350 250 312Z" fill="#d8434c"/>{teeth(up,10,66,1)}{teeth(lo,9,62,-1)}<g><ellipse cx="640" cy="66" rx="70" ry="34" fill="#fff" stroke="#141414" stroke-width="10"/><circle cx="668" cy="68" r="22" fill="#141414"/><path d="M556 38 L724 58" stroke="#141414" stroke-width="16" stroke-linecap="round"/></g>'
S['eyes']='''<g stroke="#160405" stroke-width="16" stroke-linejoin="round"><path d="M250 90 C420 120 640 170 800 262 C690 330 500 350 380 270 C310 220 276 160 250 90Z" fill="#e0202a"/><path d="M430 170 C530 190 640 216 730 262 C650 300 540 300 470 254 C444 232 434 204 430 170Z" fill="#fff3d0"/></g><ellipse cx="590" cy="244" rx="26" ry="46" fill="#160405"/><path d="M200 40 C420 60 660 110 850 220 C660 150 420 110 220 96Z" fill="#160405"/>'''
S['bolt']='<path d="M960 120 L560 150 L640 214 L330 210 L420 280 L70 330 L520 330 L450 268 L740 268 L650 196Z" fill="#e3202b" stroke="#fff" stroke-width="22" stroke-linejoin="round"/><path d="M960 120 L560 150 L640 214 L330 210 L420 280 L70 330 L520 330 L450 268 L740 268 L650 196Z" fill="#e3202b" stroke="#3a0708" stroke-width="7" stroke-linejoin="round"/>'
bone=lambda r:f'<g transform="translate(512 236) rotate({r})"><path d="M-190 -17 C-214 -56 -262 -30 -240 0 C-262 30 -214 56 -190 17 H190 C214 56 262 30 240 0 C262 -30 214 -56 190 -17Z" fill="#f2f2ee" stroke="#141414" stroke-width="12" stroke-linejoin="round"/></g>'
S['skull']=bone(24)+bone(-24)+'''<path d="M512 24 C610 24 668 86 664 168 C662 214 640 238 614 254 L610 312 C596 344 556 354 512 354 C468 354 428 344 414 312 L410 254 C384 238 362 214 360 168 C356 86 414 24 512 24Z" fill="#f5f5f0" stroke="#141414" stroke-width="13"/>
<path d="M402 158 C424 132 470 136 486 168 C488 208 456 228 424 218 C402 208 396 184 402 158Z M622 158 C600 132 554 136 538 168 C536 208 568 228 600 218 C622 208 628 184 622 158Z M512 204 L536 254 L512 244 L488 254Z" fill="#141414"/><path d="M430 282 C480 298 544 298 594 282 M462 290 V340 M496 294 V350 M528 294 V350 M562 290 V340" stroke="#141414" stroke-width="10" fill="none" stroke-linecap="round"/>'''
def claw(x,k): return f'<path d="M{x+190} {30+k} C{x+130} {120+k} {x+60} {230+k} {x-60} {392-k} C{x+20} {330} {x+150} {180+k} {x+190} {30+k}Z" fill="#f4f4f2" stroke="#141414" stroke-width="9" stroke-linejoin="round"/>'
S['claws']=''.join(claw(x,k) for x,k in((250,34),(390,6),(530,0),(670,26)))
def d0(x): return f'<path fill-rule="evenodd" d="M{x+50} 40 H{x+230} L{x+280} 90 V337 L{x+230} 387 H{x+50} L{x} 337 V90Z M{x+90} 118 V309 L{x+104} 323 H{x+176} L{x+190} 309 V118 L{x+176} 104 H{x+104}Z"/>'
S['seven']=f'<g fill="#f6f6f4" stroke="#141414" stroke-width="14" stroke-linejoin="round">{d0(210)}<path d="M540 40 H830 V120 L700 387 H600 L726 108 H540Z"/></g><path d="M200 214 H500 M530 260 H800" stroke="#141414" stroke-width="0"/>'
# "other"
O={}
gold='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe9a0"/><stop offset=".5" stop-color="#f7c23c"/><stop offset="1" stop-color="#c98512"/></linearGradient>'
O['frame']=f'<defs>{gold}</defs><path fill-rule="evenodd" d="M86 60 H200 L216 76 H296 L312 60 H426 L452 86 V200 L436 216 V296 L452 312 V426 L426 452 H312 L296 436 H216 L200 452 H86 L60 426 V312 L76 296 V216 L60 200 V86Z M122 106 L106 122 V390 L122 406 H390 L406 390 V122 L390 106Z" fill="url(#g)" stroke="#4a3207" stroke-width="8" stroke-linejoin="round"/><path d="M256 40 L280 72 L256 104 L232 72Z M256 408 L280 440 L256 472 L232 440Z" fill="#fff3c4" stroke="#4a3207" stroke-width="7"/>'
star='M256 176 L278 232 L338 236 L292 274 L307 332 L256 300 L205 332 L220 274 L174 236 L234 232Z'
O['title']=mir(wing('#f3bd37',B,5,190,300,1,176))+f'<path d="M256 120 L352 158 V262 C352 326 312 366 256 394 C200 366 160 326 160 262 V158Z" fill="#7a2f12" stroke="#ffd24a" stroke-width="16" stroke-linejoin="round"/><path d="{star}" fill="#ffd24a" stroke="{B}" stroke-width="6" stroke-linejoin="round"/>'
import random
rr=random.Random(4)
def burst(r1,r2,n,c):
    p=[];
    for i in range(n*2):
        a=math.pi*i/n;r=(r2*rr.uniform(.75,1.1) if i%2==0 else r1);p.append(f'{256+r*math.cos(a):.0f} {256+r*math.sin(a):.0f}')
    return f'<path d="M{" L".join(p)}Z" fill="{c}" stroke-linejoin="round"/>'
O['victory']=burst(120,226,15,'#d8501a')+burst(96,182,14,'#ff9226')+burst(66,132,12,'#ffd24a')+burst(36,76,10,'#fffbe6')+''.join(f'<circle cx="{256+q*math.cos(a):.0f}" cy="{256+q*math.sin(a):.0f}" r="{s}" fill="#ffd24a"/>' for q,a,s in[(rr.uniform(190,240),rr.uniform(0,6.28),rr.choice([5,7,10])) for _ in range(22)])
if __name__=='__main__':
    import json
    json.dump(dict(emblem=A,sticker=S,other=O),open('art.json','w'))
