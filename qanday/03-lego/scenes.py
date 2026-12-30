import math, cairocffi as cairo, subprocess, sys, json, random
sys.path.insert(0,'/home/claude/top')
from scenes import W,H,FPS,ease,bg,text,pill
Y=(1,0.84,0)
COLS=[(0.85,0.12,0.12),(0.1,0.35,0.85),(1,0.8,0.05),(0.1,0.65,0.25),(0.95,0.95,0.95)]
def shade(c,k): return tuple(min(1,x*k) for x in c)
def brick(ctx,x,y,s,col,nx=4,ny=2,a=1):
    # isometric brick at (x,y) top-front corner, size s per stud
    dx,dy=s*0.87,s*0.5; hgt=s*1.1
    def P(i,j,z=0): return (x+(i-j)*dx, y+(i+j)*dy - z)
    top=[P(0,0,hgt),P(nx,0,hgt),P(nx,ny,hgt),P(0,ny,hgt)]
    left=[P(0,ny,hgt),P(nx,ny,hgt),P(nx,ny,0),P(0,ny,0)]
    right=[P(nx,0,hgt),P(nx,ny,hgt),P(nx,ny,0),P(nx,0,0)]
    for poly,k in ((left,0.75),(right,0.55),(top,1.0)):
        ctx.move_to(*poly[0]); [ctx.line_to(*p) for p in poly[1:]]; ctx.close_path()
        ctx.set_source_rgba(*shade(col,k),a); ctx.fill()
    for i in range(nx):
        for j in range(ny):
            cx,cy=P(i+0.5,j+0.5,hgt)
            ctx.save(); ctx.translate(cx,cy-s*0.12); ctx.scale(1,0.55)
            ctx.arc(0,0,s*0.32,0,2*math.pi); ctx.set_source_rgba(*shade(col,0.8),a); ctx.fill()
            ctx.arc(0,-s*0.28,s*0.32,0,2*math.pi); ctx.set_source_rgba(*shade(col,1.12),a); ctx.fill()
            ctx.restore()
def tyre(ctx,x,y,r,rot,a=1):
    ctx.arc(x,y,r,0,2*math.pi); ctx.set_source_rgba(0.1,0.1,0.11,a); ctx.fill()
    ctx.set_line_width(r*0.12); ctx.set_source_rgba(0.25,0.25,0.27,a)
    for k in range(12):
        an=rot+k*math.pi/6; ctx.move_to(x+r*0.78*math.cos(an),y+r*0.78*math.sin(an)); ctx.line_to(x+r*0.98*math.cos(an),y+r*0.98*math.sin(an)); ctx.stroke()
    ctx.arc(x,y,r*0.5,0,2*math.pi); ctx.set_source_rgba(0.85,0.85,0.88,a); ctx.fill()
    ctx.arc(x,y,r*0.18,0,2*math.pi); ctx.set_source_rgba(0.5,0.5,0.55,a); ctx.fill()
def s_hook(ctx,t,T):
    bg(ctx,t)
    random.seed(5)
    for i in range(16):
        an=random.random()*6.28; sp=0.6+random.random()
        d=(t*sp*600+i*90)%1400
        x=W/2+math.cos(an)*d; y=1000+math.sin(an)*d
        tyre(ctx,x,y,20+d*0.08,t*4+i)
    z=ease(t/0.6)
    tyre(ctx,W/2,1000,330*z+1,t*6)
    if t>0.5: text(ctx,"ENG KO'P SHINA YASAYDI",W/2,1500,66,a=ease((t-0.5)/0.3))
    if t>1.2: text(ctx,"AVTOZAVOD EMAS!",W/2,1600,80,col=Y,a=ease((t-1.2)/0.3))
    if t>3.8: pill(ctx,"QAYSI KOMPANIYA?",W/2,560,62,a=ease((t-3.8)/0.3))
def s_gran(ctx,t,T):
    bg(ctx,t,(0.06,0.07,0.1))
    ctx.move_to(W/2-300,800); ctx.line_to(W/2+300,800); ctx.line_to(W/2+90,1250); ctx.line_to(W/2-90,1250); ctx.close_path()
    ctx.set_source_rgb(0.55,0.57,0.62); ctx.fill()
    random.seed(2)
    for i in range(160):
        ph=(t*0.9+random.random())%1; x=W/2-280+random.random()*560; y=620+ph*600
        if y>820: x=W/2+(x-W/2)*(1-(y-820)/600)
        ctx.arc(x,y,9,0,2*math.pi); ctx.set_source_rgb(*random.choice(COLS)); ctx.fill()
    text(ctx,"PLASTIK DONACHALAR",W/2,1450,70,col=Y)
    pill(ctx,"1-QADAM",W/2,560,56)
def s_press(ctx,t,T):
    bg(ctx,t,(0.12,0.05,0.03))
    temp=int(230*ease(t/1.6))
    g=cairo.RadialGradient(W/2,900,20,W/2,900,500); g.add_color_stop_rgba(0,1,0.4,0.1,0.6*ease(t/1.6)); g.add_color_stop_rgba(1,1,0.2,0,0)
    ctx.set_source(g); ctx.paint()
    text(ctx,f"{temp}°C",W/2,820,200,col=(1,0.55,0.2))
    # press
    k=abs(math.sin(t*2.2)); py=1250+k*80
    ctx.rectangle(W/2-280,py-200,560,90); ctx.set_source_rgb(0.4,0.42,0.48); ctx.fill()
    ctx.rectangle(W/2-40,py-400,80,200); ctx.set_source_rgb(0.3,0.32,0.38); ctx.fill()
    ctx.rectangle(W/2-280,1420,560,60); ctx.set_source_rgb(0.4,0.42,0.48); ctx.fill()
    if t>2.2: text(ctx,"150 TONNAGACHA BOSIM",W/2,1640,64,col=Y,a=ease((t-2.2)/0.3))
    pill(ctx,"ERITILADI VA QOLIPGA QUYILADI",W/2,560,46)
def s_prec(ctx,t,T):
    bg(ctx,t,(0.03,0.08,0.1))
    z=1+0.35*ease(t/2.5)
    ctx.save(); ctx.translate(W/2,1050); ctx.scale(z,z); brick(ctx,0,-150,70,COLS[0]); ctx.restore()
    ctx.set_line_width(6); ctx.set_source_rgb(*Y)
    ctx.move_to(200,1350); ctx.line_to(880,1350); ctx.stroke()
    for x in (200,880): ctx.move_to(x,1320); ctx.line_to(x,1380); ctx.stroke()
    text(ctx,"0,002 MM",W/2,1520,150,col=Y)
    text(ctx,"ANIQLIK",W/2,1620,64)
    pill(ctx,"QOLIP",W/2,560,60)
def s_drop(ctx,t,T):
    bg(ctx,t,(0.06,0.06,0.1))
    ctx.rectangle(0,1350,W,50); ctx.set_source_rgb(0.25,0.27,0.32); ctx.fill()
    random.seed(9)
    for i in range(10):
        ph=(t*1.1+i/10)%1; x=150+i*85; y=650+ease(min(1,ph*1.6))*600
        brick(ctx,x,y,32,COLS[i%5],2,2)
    n=min(7,int(t/T*8)+1)
    ctx.arc(880,760,90,0,2*math.pi); ctx.set_source_rgb(1,1,1); ctx.set_line_width(10); ctx.stroke()
    text(ctx,f"{n} S",880,785,64,col=Y)
    pill(ctx,"SOVIYDI VA TUSHADI",W/2,560,54)
def s_speed(ctx,t,T):
    bg(ctx,t,(0.1,0.04,0.08))
    random.seed(4)
    for i in range(40):
        ph=(t*1.8+random.random())%1; x=random.random()*W; y=600+ph*1300
        brick(ctx,x,y,22,random.choice(COLS),2,1,a=0.8)
    n=int(36000*ease(t/2.5)); s=f"{n:,}".replace(',',' ')
    text(ctx,s,W/2,1100,200,col=Y); text(ctx,"DETAL / DAQIQA",W/2,1230,80)
    pill(ctx,"ZAVOD TEZLIGI",W/2,560,56)
def s_answer(ctx,t,T):
    bg(ctx,t,(0.12,0.03,0.03))
    if t<0.5: pill(ctx,"JAVOB...",W/2,900,80,a=ease(t/0.25))
    k=ease((t-0.6)/0.5)
    if k>0:
        for i,c in enumerate(COLS[:4]):
            kk=ease((t-0.6-i*0.15)/0.4); brick(ctx,W/2-60,780-i*85-(1-kk)*400,55,c,4,2,a=kk)
        text(ctx,"LEGO",W/2,1130,190,col=Y,a=k)
    k2=ease((t-1.8)/0.5)
    if k2>0:
        tyre(ctx,W/2,1380,110*k2+1,t*3)
        text(ctx,"318 MLN SHINA / YIL",W/2,1600,72,col=Y,a=k2)
        text(ctx,"GINNES REKORDI",W/2,1690,50,a=k2)
    k3=ease((t-(T-2.2))/0.4)
    pill(ctx,"KEYINGISI NIMA? IZOHDA YOZING",W/2,560,46,a=k3)
SC=[s_hook,s_gran,s_press,s_prec,s_drop,s_speed,s_answer]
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
