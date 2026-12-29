import math, cairocffi as cairo, subprocess, sys, json, random
sys.path.insert(0,'/home/claude/top')
from scenes import W,H,FPS,ease,bg,text,pill
Y=(1,0.84,0)
def rrect(ctx,x,y,w,h,r):
    ctx.new_path(); ctx.arc(x+w-r,y+r,r,-math.pi/2,0); ctx.arc(x+w-r,y+h-r,r,0,math.pi/2)
    ctx.arc(x+r,y+h-r,r,math.pi/2,math.pi); ctx.arc(x+r,y+r,r,math.pi,1.5*math.pi); ctx.close_path()
def phone(ctx,cx,cy,s=1.0,body=(0.75,0.77,0.8),screen=True,glow=0,a=1,tilt=0):
    w,h=380*s,780*s
    ctx.save(); ctx.translate(cx,cy); ctx.rotate(tilt)
    if glow>0:
        g=cairo.RadialGradient(0,0,10,0,0,600*s); g.add_color_stop_rgba(0,*Y,0.35*glow); g.add_color_stop_rgba(1,*Y,0)
        ctx.set_source(g); ctx.paint()
    rrect(ctx,-w/2,-h/2,w,h,60*s)
    g=cairo.LinearGradient(-w/2,0,w/2,0); g.add_color_stop_rgb(0,*[c*0.7 for c in body]); g.add_color_stop_rgb(0.5,*body); g.add_color_stop_rgb(1,*[c*0.6 for c in body])
    ctx.set_source(g); ctx.fill()
    if screen:
        rrect(ctx,-w/2+14*s,-h/2+14*s,w-28*s,h-28*s,48*s)
        g=cairo.LinearGradient(0,-h/2,0,h/2); g.add_color_stop_rgb(0,0.12,0.2,0.45); g.add_color_stop_rgb(1,0.35,0.1,0.4)
        ctx.set_source_rgba(0.05,0.05,0.08,a) if screen=='off' else ctx.set_source(g); ctx.fill()
        rrect(ctx,-60*s,-h/2+34*s,120*s,34*s,17*s); ctx.set_source_rgb(0,0,0); ctx.fill()
    ctx.restore()
def gear(ctx,x,y,r,ang,col):
    n=10; ctx.new_path()
    for i in range(n*2):
        a0=ang+i*math.pi/n; rr=r if i%2==0 else r*0.8
        for k in range(4):
            a=a0+k*math.pi/n/3; ctx.line_to(x+rr*math.cos(a),y+rr*math.sin(a))
    ctx.close_path(); ctx.set_source_rgb(*col); ctx.fill()
    ctx.arc(x,y,r*0.35,0,2*math.pi); ctx.set_source_rgb(0.05,0.07,0.16); ctx.fill()

def s_hook(ctx,t,T):
    bg(ctx,t)
    # stack of phones flying
    random.seed(3)
    for i in range(14):
        ph=(t*0.35+i/14)%1; x=120+random.random()*840; y=1900-ph*1700
        phone(ctx,x,y,0.18,a=0.5,tilt=random.random()-0.5)
    phone(ctx,W/2,1000,0.9+0.03*math.sin(t*3),glow=0.8)
    n=int(500000*ease(t/3.2)); s=f"{n:,}".replace(',',' ')
    text(ctx,s,W/2,1560,150,col=Y); text(ctx,"TELEFON / KUN",W/2,1660,64)
    if t>1.0: pill(ctx,"QAYSI SHAHARDA?",W/2,560,62,a=ease((t-1.0)/0.4))
def s_cnc(ctx,t,T):
    bg(ctx,t,(0.06,0.07,0.1))
    k=ease((t-2.4)/(T-3.4))
    cx,cy=W/2,1050; w,h=520-140*k,900-120*k
    # aluminium block -> frame
    rrect(ctx,cx-w/2,cy-h/2,w,h,10+50*k)
    g=cairo.LinearGradient(cx-w/2,0,cx+w/2,0); g.add_color_stop_rgb(0,0.55,0.57,0.6); g.add_color_stop_rgb(0.5,0.88,0.89,0.9); g.add_color_stop_rgb(1,0.5,0.52,0.55)
    ctx.set_source(g); ctx.fill()
    if k>0.05:
        iw,ih=(w-60)*k,(h-60)*k; rrect(ctx,cx-iw/2,cy-ih/2,iw,ih,max(4,40*k)); ctx.set_source_rgb(0.08,0.09,0.12); ctx.fill()
    # drill
    dx=cx-200+400*(0.5+0.5*math.sin(t*2.2)); dy=cy-h/2-40+ (h)*(0.5+0.5*math.sin(t*1.3))*k
    ctx.rectangle(dx-30,dy-420,60,360); ctx.set_source_rgb(0.3,0.32,0.38); ctx.fill()
    ctx.move_to(dx-18,dy-60); ctx.line_to(dx+18,dy-60); ctx.line_to(dx,dy); ctx.close_path(); ctx.set_source_rgb(1,0.84,0.3); ctx.fill()
    random.seed(int(t*20))
    for i in range(14):
        a=random.random()*math.pi*2; r=20+random.random()*90
        ctx.arc(dx+r*math.cos(a),dy+r*math.sin(a),4,0,2*math.pi); ctx.set_source_rgba(1,0.9,0.6,0.8); ctx.fill()
    pill(ctx,"ALYUMINIY BO'LAGI" if t<2.4 else "STANOK O'YADI (CNC)",W/2,560,56)
    if t>2.6: text(ctx,"0,01 MM ANIQLIK",W/2,1700,70,col=Y,a=ease((t-2.6)/0.5))
def s_color(ctx,t,T):
    bg(ctx,t,(0.08,0.06,0.12))
    cols=[(0.75,0.77,0.8),(0.85,0.75,0.6),(0.3,0.35,0.55),(0.75,0.55,0.62)]
    for i,c in enumerate(cols):
        k=ease((t-0.3-i*0.45)/0.6); x=W/2-375+i*250
        phone(ctx,x,1100+(1-k)*400,0.55,body=c,screen=False,a=k)
    # sand particles
    random.seed(7)
    for i in range(60):
        ph=(t*1.5+random.random())%1; x=random.random()*W; y=650+ph*900
        ctx.arc(x,y,3,0,2*math.pi); ctx.set_source_rgba(0.95,0.85,0.6,0.5*(1-ph)); ctx.fill()
    pill(ctx,"QUM BILAN ISHLANADI + RANG",W/2,560,52)
def s_chip(ctx,t,T):
    bg(ctx,t,(0.02,0.08,0.1))
    z=1+0.35*ease((t-3.3)/2.5)
    ctx.save(); ctx.translate(W/2,1050); ctx.scale(z,z)
    s=420; rrect(ctx,-s/2,-s/2,s,s,24); ctx.set_source_rgb(0.12,0.13,0.15); ctx.fill()
    for i in range(12):
        for side in range(4):
            ctx.save(); ctx.rotate(side*math.pi/2); ctx.rectangle(-s/2+25+i*31,s/2,14,34); ctx.set_source_rgb(0.8,0.7,0.35); ctx.fill(); ctx.restore()
    rrect(ctx,-140,-140,280,280,10); ctx.set_source_rgb(0.25,0.28,0.32); ctx.fill()
    ctx.set_line_width(2)
    for i in range(28):
        ph=(t*0.6+i*0.13)%1
        ctx.move_to(-130,-130+i*9.5); ctx.line_to(-130+260*ease(t/1.5),-130+i*9.5); ctx.set_source_rgba(0.3,0.9,1,0.35+0.4*ph); ctx.stroke()
    ctx.restore()
    text(ctx,"PROTSESSOR",W/2,1500,80,col=Y)
    text(ctx,"TAYVAN",W/2,1600,70)
    if t>3.3:
        k=ease((t-3.3)/0.5)
        text(ctx,"SOCHDAN MINGLAB",W/2,1730,60,col=(0.4,0.9,1),a=k); text(ctx,"MARTA INGICHKA",W/2,1810,60,col=(0.4,0.9,1),a=k)
    pill(ctx,"TELEFON MIYASI",W/2,560,56)
def s_parts(ctx,t,T):
    bg(ctx,t,(0.05,0.07,0.16))
    k=ease(t/(T*0.8))
    phone(ctx,W/2,1050,0.75,screen='off')
    # parts fly in
    items=[("EKRAN",(0.15,0.25,0.55),(-500,-300)),("BATAREYA",(0.2,0.7,0.35),(500,-200)),("KAMERA",(0.85,0.85,0.9),(-450,350))]
    for i,(n,c,(ox,oy)) in enumerate(items):
        kk=ease((t-i*0.5)/1.4); x=W/2+ox*(1-kk); y=1050+oy*(1-kk)+[-60,80,-200][i]*kk
        ww,hh=[(250,540),(180,300),(110,110)][i]
        rrect(ctx,x-ww/2*0.9,y-hh/2*0.9,ww*0.9,hh*0.9,20); ctx.set_source_rgba(*c,0.92); ctx.fill()
        text(ctx,n,W/2+[-260,260,0][i],[1550,1630,1710][i],52,col=c if i!=0 else (0.5,0.7,1),a=ease((t-i*0.5)/0.6))
    pill(ctx,"BOSHQA ZAVODLARDAN",W/2,560,56)
def s_line(ctx,t,T):
    bg(ctx,t,(0.06,0.06,0.1))
    ctx.rectangle(0,1250,W,60); ctx.set_source_rgb(0.25,0.27,0.32); ctx.fill()
    for i in range(-1,8):
        x=((i*230+t*180)%(W+230))-115
        phone(ctx,x,1120,0.28,screen='off')
    # robot arm
    ang=math.sin(t*3)*0.5
    bx,by=W/2,700
    ctx.set_line_width(46); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgb(1,0.55,0.1)
    ex,ey=bx+260*math.sin(ang),by+280*math.cos(ang)*0.9
    ctx.move_to(bx,by-80); ctx.line_to(bx,by); ctx.line_to(ex,ey); ctx.stroke()
    ctx.move_to(ex,ey); ctx.line_to(ex,ey+140); ctx.set_line_width(30); ctx.stroke()
    gear(ctx,bx,by,60,t*2,(0.9,0.9,0.95))
    for i,s in enumerate(["VINTLAR BURALADI","YELIM QOTADI"]):
        if t>1.5+i*1.2: text(ctx,s,W/2,1480+i*100,64,col=Y if i else (1,1,1),a=ease((t-1.5-i*1.2)/0.4))
    pill(ctx,"YIG'UV LINIYASI",W/2,560,56)
def s_test(ctx,t,T):
    bg(ctx,t,(0.03,0.09,0.08))
    phone(ctx,W/2,1000,0.7)
    random.seed(1)
    if t<1.6:
        for i in range(20):
            ph=(t*1.2+random.random())%1; x=W/2-200+random.random()*400; y=600+ph*800
            ctx.arc(x,y,10,0,2*math.pi); ctx.set_source_rgba(0.4,0.75,1,0.7); ctx.fill()
    items=["SUV","ALOQA","KAMERA"]
    for i,s in enumerate(items):
        k=ease((t-0.8-i*0.9)/0.4)
        x=200+i*340; y=1600
        ctx.arc(x,y,60,0,2*math.pi); ctx.set_source_rgba(0.2,0.8,0.4,k); ctx.fill()
        ctx.set_line_width(12); ctx.set_source_rgba(1,1,1,k); ctx.move_to(x-28,y); ctx.line_to(x-6,y+24); ctx.line_to(x+30,y-24); ctx.stroke()
        text(ctx,s,x,y+120,48,a=k)
    pill(ctx,"SINOV",W/2,560,60)
def s_speed(ctx,t,T):
    bg(ctx,t,(0.12,0.05,0.04))
    n=int(350*ease(t/2.2))
    text(ctx,str(n),W/2,1080,300,col=Y); text(ctx,"AYFON / DAQIQA",W/2,1220,80)
    for i in range(12):
        ph=(t*2+i/12)%1; x=-100+ph*(W+200)
        phone(ctx,x,1500+(i%3)*90,0.12,screen='off',a=1)
    # clock
    ctx.arc(W/2,760,90,0,2*math.pi); ctx.set_source_rgb(1,1,1); ctx.set_line_width(10); ctx.stroke()
    a=t*6; ctx.move_to(W/2,760); ctx.line_to(W/2+70*math.sin(a),760-70*math.cos(a)); ctx.stroke()
    pill(ctx,"ENG QIZG'IN PAYT",W/2,560,56)
def s_answer(ctx,t,T):
    bg(ctx,t,(0.1,0.03,0.03))
    k=ease((t-0.9)/0.7)
    if t<0.9: pill(ctx,"JAVOB...",W/2,900,80,a=ease(t/0.3))
    px,py=W/2,760
    ctx.arc(px,py-80*k,90,math.pi,0); ctx.line_to(px,py+60-80*k); ctx.close_path(); ctx.set_source_rgba(1,0.25,0.3,k); ctx.fill()
    ctx.arc(px,py-80*k,40,0,2*math.pi); ctx.set_source_rgba(1,1,1,k); ctx.fill()
    text(ctx,"CHJENCHJOU",W/2,980,130,col=Y,a=k); text(ctx,"XITOY",W/2,1075,66,a=k)
    k2=ease((t-3.0)/0.6)
    if k2>0: pill(ctx,"\"AYFON SHAHRI\"",W/2,1200,58,a=k2)
    k3=ease((t-5.2)/0.6)
    if k3>0:
        phone(ctx,W/2,1480,0.32*k3+0.01,glow=k3)
        text(ctx,"2025: 88 MLN+ AYFON",W/2,1760,70,col=Y,a=k3)
    k4=ease((t-(T-3.6))/0.5)
    pill(ctx,"KEYINGISI NIMA? IZOHDA YOZING",W/2,560,46,a=k4)
SC=[s_hook,s_cnc,s_color,s_chip,s_parts,s_line,s_test,s_speed,s_answer]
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
