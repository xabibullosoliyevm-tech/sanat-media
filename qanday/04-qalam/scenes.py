import math, cairocffi as cairo, subprocess, sys, json, random, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
from scenes import W,H,FPS,ease,bg,text,pill
Y=(1,0.84,0)
YEL=(1,0.78,0.1); WOOD=(0.93,0.74,0.5); GRAPH=(0.18,0.18,0.2); PINK=(0.95,0.5,0.6); METAL=(0.75,0.76,0.8)
def sh(c,k): return tuple(min(1,x*k) for x in c)
def poly(ctx,pts,col,a=1):
    ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]; ctx.close_path(); ctx.set_source_rgba(*col,a); ctx.fill()

def pencil(ctx,x,y,L,r,ang,a=1,body=YEL):
    """hexagonal-looking pencil centered at x,y, length L, radius r, rotated ang"""
    ctx.save(); ctx.translate(x,y); ctx.rotate(ang)
    h=L/2; tip=r*2.6
    # body: 3 visible facets
    for k,(y0,y1) in enumerate(((-r,-r*0.33),(-r*0.33,r*0.33),(r*0.33,r))):
        poly(ctx,[(-h+r*1.4,y0),(h-tip,y0),(h-tip,y1),(-h+r*1.4,y1)],sh(body,(1.15,1.0,0.75)[k]),a)
    # wood cone
    poly(ctx,[(h-tip,-r),(h-tip*0.25,-r*0.28),(h-tip*0.25,r*0.28),(h-tip,r)],WOOD,a)
    poly(ctx,[(h-tip,-r),(h-tip*0.25,-r*0.28),(h-tip*0.6,-r*0.2)],sh(WOOD,0.85),a)
    poly(ctx,[(h-tip*0.25,-r*0.28),(h,0),(h-tip*0.25,r*0.28)],GRAPH,a)
    # ferrule + eraser
    ctx.rectangle(-h+r*0.6,-r,r*0.8,2*r); ctx.set_source_rgba(*METAL,a); ctx.fill()
    for i in range(3):
        ctx.rectangle(-h+r*0.7+i*r*0.25,-r,r*0.08,2*r); ctx.set_source_rgba(0.5,0.5,0.55,a); ctx.fill()
    ctx.new_path(); ctx.arc(-h+r*0.6,0,r,math.pi/2,3*math.pi/2); ctx.close_path(); ctx.set_source_rgba(*PINK,a); ctx.fill()
    ctx.restore()

def s_hook(ctx,t,T):
    bg(ctx,t)
    # pencil flies in fast, spins, slams to center
    k=ease(t/0.7)
    x=W/2+(1-k)*1400; ang=-0.6+(1-k)*4
    s=1+0.15*math.sin(min(t,1.2)*12)*max(0,1-t)
    random.seed(3)
    if t>0.6:
        for i in range(26):  # shards burst
            an=random.random()*6.28; d=(t-0.6)*(500+random.random()*700)
            ctx.arc(x+math.cos(an)*d,1000+math.sin(an)*d,8+random.random()*10,0,6.28); ctx.set_source_rgba(0.3,0.3,0.35,max(0,1-(t-0.6))); ctx.fill()
    pencil(ctx,x,1000,820*s,60*s,ang)
    if t>0.5: text(ctx,"QALAM ICHIDA",W/2,1380,80,a=ease((t-0.5)/0.3))
    if t>0.9: text(ctx,"QO'RG'OSHIN YO'Q!",W/2,1490,92,col=Y,a=ease((t-0.9)/0.3))
    if t>2.4:
        n=int(2000*ease((t-2.6)/1.4))
        text(ctx,f"{n/1000:.1f} MLRD+ / YIL".replace('.',','),W/2,1700,72,a=ease((t-2.6)/0.3))
        pill(ctx,"QAYSI KOMPANIYA?",W/2,560,62,a=ease((t-2.6)/0.3))

def s_mix(ctx,t,T):
    bg(ctx,t,(0.05,0.05,0.08))
    # bowl with swirling graphite + clay particles
    cx,cy=W/2,1050
    ctx.save(); ctx.translate(cx,cy); ctx.scale(1,0.4); ctx.arc(0,0,360,0,6.28); ctx.restore(); ctx.set_source_rgb(0.35,0.37,0.42); ctx.fill()
    ctx.new_path(); ctx.arc(cx,cy,360,0,math.pi); ctx.close_path(); ctx.set_source_rgb(0.45,0.47,0.52); ctx.fill()
    random.seed(1)
    for i in range(140):
        r=random.random()*320; a0=random.random()*6.28; sp=1.5+random.random()
        an=a0+t*sp*(1.2-r/400)
        x=cx+math.cos(an)*r; y=cy+math.sin(an)*r*0.38
        mixk=ease(t/T)
        col=GRAPH if i%2 else (0.75,0.55,0.4)
        col=tuple(c*(1-mixk)+g*mixk for c,g in zip(col,(0.32,0.3,0.3)))
        ctx.arc(x,y,10,0,6.28); ctx.set_source_rgb(*col); ctx.fill()
    # falling stream
    for i in range(12):
        ph=(t*2+i/12)%1; ctx.arc(cx-150+i%3*150,620+ph*400,9,0,6.28); ctx.set_source_rgba(0.6,0.8,1,1-ph); ctx.fill()
    text(ctx,"GRAFIT + LOY + SUV",W/2,1450,76,col=Y)
    pill(ctx,"1-QADAM: ARALASHMA",W/2,560,54)

def s_extrude(ctx,t,T):
    bg(ctx,t,(0.12,0.05,0.03))
    # extruder pushing thin rods, then kiln glow
    ctx.rectangle(80,850,300,260); ctx.set_source_rgb(0.4,0.42,0.48); ctx.fill()
    k=min(1,t/1.6)
    for j in range(4):
        y=880+j*60; ln=(t*600)%700 if t<1.6 else 700
        ctx.rectangle(380,y,ln if t<1.6 else 700,22); ctx.set_source_rgb(*GRAPH); ctx.fill()
    g=ease((t-1.4)/1.0)
    if g>0:
        gr=cairo.RadialGradient(W/2,1000,30,W/2,1000,700); gr.add_color_stop_rgba(0,1,0.45,0.1,0.7*g); gr.add_color_stop_rgba(1,1,0.2,0,0)
        ctx.set_source(gr); ctx.paint()
        text(ctx,"O'CHOQDA PISHIRILADI",W/2,1450,70,col=(1,0.6,0.25),a=g)
    pill(ctx,"INGICHKA STERJENLAR",W/2,560,56)

def s_soft(ctx,t,T):
    bg(ctx,t,(0.04,0.07,0.1))
    grades=[("2H",0.55),("HB",0.35),("2B",0.2),("6B",0.08)]
    for i,(g,c) in enumerate(grades):
        k=ease((t-i*0.35)/0.5); x=170+i*247
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_width(58); ctx.set_source_rgba(0.9,0.9,0.95,k); ctx.move_to(x,820); ctx.line_to(x,820+520*k); ctx.stroke()
        ctx.set_line_width(46); ctx.set_source_rgba(c,c,c+0.02,k); ctx.move_to(x,820); ctx.line_to(x,820+520*k); ctx.stroke()
        text(ctx,g,x,1450,70,col=Y if i==3 else (1,1,1),a=k)
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    text(ctx,"KO'P GRAFIT = YUMSHOQ VA QORA",W/2,1600,52,a=ease((t-1.2)/0.4))
    pill(ctx,"QATTIQLIK",W/2,560,60)

def slat(ctx,x,y,w,h,d,col,a=1):
    # isometric slab: top face + front
    poly(ctx,[(x,y),(x+w,y),(x+w+d,y-d*0.6),(x+d,y-d*0.6)],col,a)
    poly(ctx,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],sh(col,0.75),a)
    poly(ctx,[(x+w,y),(x+w+d,y-d*0.6),(x+w+d,y-d*0.6+h),(x+w,y+h)],sh(col,0.6),a)

def s_groove(ctx,t,T):
    bg(ctx,t,(0.07,0.05,0.04))
    x0,y0,w,d=150,1150,640,340
    slat(ctx,x0,y0,w,60,d,WOOD)
    n=min(8,int(t/T*11)+1)
    for i in range(8):
        f=(i+0.5)/8; gx=x0+d*f; gy=y0-d*0.6*f
        if i<n:
            ctx.set_line_width(16); ctx.set_source_rgb(*sh(WOOD,0.65)); ctx.move_to(gx,gy); ctx.line_to(gx+w,gy); ctx.stroke()
        if t>T*0.55 and i<int((t-T*0.55)/(T*0.4)*8)+1:
            ctx.set_line_width(11); ctx.set_source_rgb(*GRAPH); ctx.move_to(gx+10,gy); ctx.line_to(gx+w-10,gy); ctx.stroke()
    # saw blade
    bx=x0+d*((n-0.5)/8)+w/2; by=y0-d*0.6*((n-0.5)/8)-60
    ctx.save(); ctx.translate(bx,by); ctx.rotate(t*12)
    for k in range(16):
        ctx.rotate(math.pi/8); poly(ctx,[(0,-80),(14,-96),(18,-78)],METAL)
    ctx.arc(0,0,80,0,6.28); ctx.set_source_rgb(*METAL); ctx.fill(); ctx.restore()
    text(ctx,f"{n} ARIQCHA",W/2,1450,96,col=Y)
    pill(ctx,"KEDR TAXTACHASI",W/2,560,58)

def s_sandwich(ctx,t,T):
    bg(ctx,t,(0.06,0.05,0.09))
    x0,y0,w,d=150,1200,640,340
    slat(ctx,x0,y0,w,60,d,WOOD)
    for i in range(8):
        f=(i+0.5)/8; ctx.set_line_width(11); ctx.set_source_rgb(*GRAPH); ctx.move_to(x0+d*f+10,y0-d*0.6*f); ctx.line_to(x0+d*f+w-10,y0-d*0.6*f); ctx.stroke()
    k=ease(t/1.2); top=y0-60-(1-k)*600
    slat(ctx,x0,top,w,60,d,sh(WOOD,1.05),a=0.97)
    if k>=1:
        # glue squeeze flash
        ctx.set_source_rgba(1,1,1,max(0,0.5-(t-1.2))); ctx.paint()
    if t>1.5:
        c=ease((t-1.5)/0.8)
        for i in range(7):
            f=(i+1)/8; ctx.set_line_width(5); ctx.set_source_rgba(*Y,c)
            ctx.move_to(x0+d*f,top-d*0.6*f-10); ctx.line_to(x0+d*f+w,top-d*0.6*f-10); ctx.stroke()
        text(ctx,"1 SENDVICH = 8 QALAM",W/2,1480,76,col=Y,a=c)
    pill(ctx,"YOPISHTIRISH VA KESISH",W/2,560,52)

def s_paint(ctx,t,T):
    bg(ctx,t,(0.1,0.06,0.02))
    random.seed(6)
    for i in range(6):
        y=800+i*125; ph=(t*0.9+i*0.17)%1.4-0.2
        x=-300+ph*1700
        pk=min(1,max(0,(x-300)/300))
        body=tuple(WOOD[j]*(1-pk)+YEL[j]*pk for j in range(3))
        pencil(ctx,x,y,620,34,0,body=body)
    # paint nozzle
    ctx.rectangle(W/2-60,640,120,90); ctx.set_source_rgb(0.4,0.42,0.48); ctx.fill()
    for i in range(10):
        ph=(t*3+i/10)%1; ctx.arc(W/2-40+i*9,740+ph*700,6,0,6.28); ctx.set_source_rgba(*YEL,0.6*(1-ph)); ctx.fill()
    text(ctx,"BIR NECHA QAVAT BO'YOQ",W/2,1620,64,col=Y)
    pill(ctx,"BO'YASH VA O'CHIRG'ICH",W/2,560,54)

def s_line(ctx,t,T):
    bg(ctx,t,(0.03,0.08,0.06))
    # pencil drawing a long winding line
    pts=[]
    for i in range(int(400*ease(t/T*1.1))):
        u=i/400; pts.append((140+800*((u*3)%1 if int(u*3)%2==0 else 1-(u*3)%1), 760+int(u*3)*230+40*math.sin(u*60)))
    if len(pts)>1:
        ctx.set_line_width(12); ctx.set_source_rgb(0.85,0.85,0.9); ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]; ctx.stroke()
        px,py=pts[-1]; pencil(ctx,px+150,py-200,420,30,math.atan2(200,-150)+math.pi)
    n=int(56*ease(t/(T*0.8)))
    text(ctx,f"{n} KM",W/2,1560,190,col=Y)
    text(ctx,"BITTA QALAM CHIZIG'I",W/2,1680,60)
    pill(ctx,"QIZIQ FAKT",W/2,560,60)

def s_answer(ctx,t,T):
    bg(ctx,t,(0.02,0.1,0.05))
    if t<0.5: pill(ctx,"JAVOB...",W/2,900,80,a=ease(t/0.25))
    k=ease((t-0.5)/0.5)
    if k>0:
        for i in range(5):
            kk=ease((t-0.5-i*0.1)/0.4)
            pencil(ctx,W/2-300+i*150,880-(1-kk)*600,560,36,-math.pi/2,a=kk,body=[(0.1,0.45,0.25),YEL,(0.85,0.15,0.15),(0.15,0.35,0.8),(0.1,0.45,0.25)][i])
        text(ctx,"FABER-CASTELL",W/2,1300,118,col=Y,a=k)
        text(ctx,"GERMANIYA",W/2,1420,80,a=k)
    k2=ease((t-1.6)/0.5)
    if k2>0: text(ctx,"YILIGA 2 MLRD+ QALAM",W/2,1560,62,col=Y,a=k2)
    k3=ease((t-(T-2.4))/0.4)
    pill(ctx,"KEYINGISI NIMA? IZOHDA YOZING",W/2,560,46,a=k3)

SC=[s_hook,s_mix,s_extrude,s_soft,s_groove,s_sandwich,s_paint,s_line,s_answer]
def render(i,dur,out):
    surf=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); ctx=cairo.Context(surf)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for f in range(int(dur*FPS)):
        ctx.save(); SC[i](ctx,f/FPS,dur); ctx.restore(); surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait()
if __name__=='__main__':
    if sys.argv[1]=='still':
        for spec in sys.argv[2:]:
            i,t,T=spec.split(':'); surf=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); ctx=cairo.Context(surf); SC[int(i)](ctx,float(t),float(T)); surf.write_to_png(f'still{i}.png')
    else:
        d=json.loads(sys.argv[2])
        for i in [int(a) for a in sys.argv[3:]]: render(i,d[i],f's{i}.mp4'); print('s',i,flush=True)
