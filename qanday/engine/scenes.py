import numpy as np, math, cairocffi as cairo, subprocess, sys, json
from ball import draw_ball, FACES
W,H,FPS=1080,1920,30
FONT='Poppins'
def ease(t): t=min(max(t,0),1); return t*t*(3-2*t)
def bg(ctx,t,hue=(0.05,0.07,0.16)):
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,*[c*1.6 for c in hue]); g.add_color_stop_rgb(1,*hue)
    ctx.set_source(g); ctx.paint()
    ctx.set_source_rgba(1,1,1,0.05); ctx.set_line_width(2)
    off=(t*40)%120
    for x in range(-120,W+120,120): ctx.move_to(x+off,0); ctx.line_to(x+off,H); ctx.stroke()
    for y in range(-120,H+120,120): ctx.move_to(0,y+off); ctx.line_to(W,y+off); ctx.stroke()
def text(ctx,s,x,y,size,col=(1,1,1),a=1.0,anchor='c',bold=True):
    ctx.select_font_face(FONT,0,1 if bold else 0); ctx.set_font_size(size)
    ex=ctx.text_extents(s); w=ex[4]
    tx=x-w/2 if anchor=='c' else x
    ctx.move_to(tx,y); ctx.text_path(s)
    ctx.set_source_rgba(0,0,0,0.6*a); ctx.set_line_width(size*0.12); ctx.stroke_preserve()
    ctx.set_source_rgba(*col,a); ctx.fill()
def pill(ctx,s,x,y,size,fill=(1,0.84,0),fg=(0.05,0.05,0.1),a=1):
    ctx.select_font_face(FONT,0,1); ctx.set_font_size(size); w=ctx.text_extents(s)[4]
    pad=size*0.5; h=size*1.5
    r=h/2; x0=x-w/2-pad; x1=x+w/2+pad; y0=y-h/2
    ctx.new_path(); ctx.arc(x0+r,y0+r,r,math.pi/2,3*math.pi/2); ctx.arc(x1-r,y0+r,r,-math.pi/2,math.pi/2); ctx.close_path()
    ctx.set_source_rgba(*fill,a); ctx.fill()
    ctx.move_to(x-w/2,y+size*0.35); ctx.set_source_rgba(*fg,a); ctx.show_text(s)
def mini_ball(ctx,x,y,r,dark=False,a=1):
    ctx.arc(x,y,r,0,2*math.pi); ctx.set_source_rgba(*((0.35,0.35,0.4) if dark else (1,1,1)),a); ctx.fill()
    ctx.arc(x,y,r*0.35,0,2*math.pi); ctx.set_source_rgba(0.1,0.1,0.12,a); ctx.fill()

def s_hook(ctx,t,T):
    bg(ctx,t)
    R=330+20*math.sin(t*2); draw_ball(ctx,W/2,900,R,0.4+t*0.6,t*1.4)
    k=ease(t/1.5)
    for i in range(10):
        x=W/2-405+i*90; on=i<7
        mini_ball(ctx,x,1450,34,dark=not on,a=k)
    text(ctx,"10 TA TO'PDAN",W/2,1580,64,a=k); text(ctx,"7 TASI — BITTA SHAHARDA",W/2,1670,64,col=(1,0.84,0),a=k)
    pill(ctx,"QAYSI SHAHAR?",W/2,420,58,a=ease((t-1.5)/0.5))
def s_bladder(ctx,t,T):
    bg(ctx,t,(0.08,0.05,0.12))
    s=0.25+0.75*ease(t/(T*0.7)); R=360*s
    g=cairo.RadialGradient(W/2-R*0.35,900-R*0.4,R*0.05,W/2,900,R)
    g.add_color_stop_rgb(0,0.45,0.45,0.5); g.add_color_stop_rgb(1,0.08,0.08,0.1)
    ctx.arc(W/2,900,R,0,2*math.pi); ctx.set_source(g); ctx.fill()
    ctx.rectangle(W/2-18,900-R-30,36,40); ctx.set_source_rgb(0.15,0.15,0.17); ctx.fill()
    for i in range(6):
        ph=(t*2+i/6)%1; ctx.arc(W/2,900-R-60-ph*120,10*(1-ph),0,2*math.pi); ctx.set_source_rgba(0.6,0.85,1,1-ph); ctx.fill()
    pill(ctx,"KAMERA: BUTIL / LATEKS",W/2,420,50)
def s_layers(ctx,t,T):
    bg(ctx,t,(0.04,0.08,0.12))
    names=["SUN'IY CHARM","MATO QATLAMI","MATO QATLAMI","SUV O'TKAZMAYDI"]
    cols=[(0.95,0.95,0.97),(0.85,0.75,0.55),(0.85,0.75,0.55),(0.4,0.75,1)]
    for i,(n,c) in enumerate(zip(names,cols)):
        k=ease((t-i*0.6)/0.8); y=1250-i*150-(1-k)*500; x0=180+i*30
        ctx.save(); ctx.translate(0,0)
        pts=[(x0,y),(x0+720,y),(x0+800,y-70),(x0+80,y-70)]
        ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]; ctx.close_path()
        ctx.set_source_rgba(*c,k); ctx.fill_preserve(); ctx.set_source_rgba(0,0,0,0.4*k); ctx.set_line_width(3); ctx.stroke()
        ctx.rectangle(x0,y,720,26); ctx.set_source_rgba(c[0]*0.7,c[1]*0.7,c[2]*0.7,k); ctx.fill()
        ctx.restore()
        text(ctx,n,W/2,y+90-10,40,a=k*0.9) if i==0 else None
    pill(ctx,"QATLAMLAR YOPISHTIRILADI",W/2,420,48)
    if t>T*0.6: text(ctx,"+ SUV O'TKAZMAYDIGAN QOPLAMA",W/2,1450,44,col=(0.5,0.85,1),a=ease((t-T*0.6)/0.6))
def hexagon(ctx,x,y,r,n,rot=0):
    for i in range(n):
        a=rot+2*math.pi*i/n; px,py=x+r*math.cos(a),y+r*math.sin(a)
        ctx.line_to(px,py) if i else ctx.move_to(px,py)
    ctx.close_path()
def s_cut(ctx,t,T):
    bg(ctx,t,(0.06,0.06,0.1))
    ctx.rectangle(90,620,900,800); ctx.set_source_rgb(0.93,0.93,0.95); ctx.fill()
    nh=int(min(20,ease(t/(T*0.55))*20)); npn=int(min(12,ease((t-T*0.45)/(T*0.4))*12))
    k=0
    for r in range(5):
        for c in range(4):
            x=200+c*225+(r%2)*0; y=720+r*150
            if k<nh:
                hexagon(ctx,x,y,70,6,math.pi/6); ctx.set_source_rgb(1,1,1); ctx.fill_preserve(); ctx.set_source_rgb(0.3,0.3,0.35); ctx.set_line_width(4); ctx.stroke()
            k+=1
    for i in range(npn):
        x=150+(i%6)*155; y=1500+(i//6)*150
        hexagon(ctx,x,y,60,5,-math.pi/2); ctx.set_source_rgb(0.12,0.12,0.14); ctx.fill_preserve(); ctx.set_source_rgb(1,1,1); ctx.set_line_width(5); ctx.stroke()
    text(ctx,f"{nh} + {npn} = {nh+npn}",W/2,480,96,col=(1,0.84,0))
    if nh+npn==32: pill(ctx,"32 BO'LAK",W/2,1820,56)
def s_stitch(ctx,t,T):
    bg(ctx,t,(0.1,0.06,0.05))
    ex=1.4*(1-ease(t/(T*0.55)))
    draw_ball(ctx,W/2,920,330,0.5,0.3+t*0.5,explode=ex,stitch=ease((t-T*0.4)/(T*0.5)))
    pill(ctx,"QO'LDA TIKISH",W/2,420,54)
    if t>T*0.45:
        a=ease((t-T*0.45)/0.6); text(ctx,"8 SOAT ≈ 2 TA TO'P",W/2,1500,76,col=(1,0.84,0),a=a)
        # clock
        cx,cy=W/2,1700; ctx.arc(cx,cy,70,0,2*math.pi); ctx.set_source_rgba(1,1,1,a); ctx.set_line_width(8); ctx.stroke()
        ang=t*4; ctx.move_to(cx,cy); ctx.line_to(cx+55*math.sin(ang),cy-55*math.cos(ang)); ctx.stroke()
def s_heat(ctx,t,T):
    bg(ctx,t,(0.12,0.05,0.03))
    gl=0.5+0.5*math.sin(t*5)
    draw_ball(ctx,W/2,920,330,0.3,t*0.8,glow=ease(t/1)*gl,seam=0.4)
    for i in range(14):
        ph=(t*0.8+i/14)%1; x=W/2+math.cos(i*2.4)*420; y=1300-ph*700
        ctx.arc(x,y,6*(1-ph)+2,0,2*math.pi); ctx.set_source_rgba(1,0.6,0.2,1-ph); ctx.fill()
    pill(ctx,"JAHON CHEMPIONATI TO'PI",W/2,420,48,fill=(1,0.45,0.15),fg=(1,1,1))
    text(ctx,"TIKILMAYDI — ISSIQLIK BILAN",W/2,1480,58,a=ease((t-0.8)/0.6)); text(ctx,"YOPISHTIRILADI",W/2,1560,58,col=(1,0.6,0.2),a=ease((t-0.8)/0.6))
def s_measure(ctx,t,T):
    bg(ctx,t,(0.04,0.1,0.08))
    draw_ball(ctx,W/2,880,300,0.4,t*0.6)
    k=ease(t/1.2)
    ctx.set_source_rgba(1,0.84,0,1); ctx.set_line_width(14)
    ctx.save(); ctx.translate(W/2,880); ctx.scale(1,0.28); ctx.arc(0,0,315,0,2*math.pi*k); ctx.restore(); ctx.stroke()
    text(ctx,"68–70 SM",W/2,1330,90,col=(1,0.84,0),a=k)
    k2=ease((t-T*0.45)/0.8)
    ctx.rectangle(W/2-200,1450,400,40); ctx.set_source_rgba(0.8,0.8,0.85,k2); ctx.fill()
    text(ctx,"410–450 G",W/2,1600,90,a=k2)
    pill(ctx,"QOIDA BO'YICHA",W/2,420,54)
def s_answer(ctx,t,T):
    bg(ctx,t,(0.03,0.1,0.06))
    k=ease((t-1.2)/0.8)
    # map pin
    px,py=W/2,760
    ctx.arc(px,py-80*k,90,math.pi,0); ctx.line_to(px,py+60-80*k); ctx.close_path(); ctx.set_source_rgba(1,0.25,0.3,k); ctx.fill()
    ctx.arc(px,py-80*k,40,0,2*math.pi); ctx.set_source_rgba(1,1,1,k); ctx.fill()
    text(ctx,"SIALKOT",W/2,980,140,col=(1,0.84,0),a=k); text(ctx,"POKISTON",W/2,1080,64,a=k)
    k2=ease((t-3.5)/0.8)
    draw_ball(ctx,W/2,1420,180*max(k,0.01),0.3,t) if k>0.02 else None
    text(ctx,"2026 JAHON CHEMPIONATI TO'PI",W/2,1700,52,a=k2); text(ctx,"HAM SHU YERDA YASALGAN",W/2,1770,52,col=(1,0.84,0),a=k2)
    k3=ease((t-(T-4.3))/0.6)
    pill(ctx,"KEYINGISI NIMA? IZOHDA YOZING",W/2,560,46,a=k3)
    if t<1.2: pill(ctx,"JAVOB...",W/2,900,80,a=ease(t/0.4))
SC=[s_hook,s_bladder,s_layers,s_cut,s_stitch,s_heat,s_measure,s_answer]
def render(i,dur,out):
    surf=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); ctx=cairo.Context(surf)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    N=int(dur*FPS)
    for f in range(N):
        ctx.save(); SC[i](ctx,f/FPS,dur); ctx.restore(); surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait()
if __name__=='__main__':
    if sys.argv[1]=='still':
        i=int(sys.argv[2]); t=float(sys.argv[3]); T=float(sys.argv[4])
        surf=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); ctx=cairo.Context(surf); SC[i](ctx,t,T); surf.write_to_png(f'still{i}.png')
    else:
        d=json.loads(sys.argv[2])
        for i in [int(a) for a in sys.argv[3:]]: render(i,d[i],f's{i}.mp4'); print('s',i,flush=True)
