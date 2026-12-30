import math, cairocffi as cairo, subprocess, sys, json, random
sys.path.insert(0,'/home/claude/top')
from scenes import W,H,FPS,ease,text,pill
Y=(1,0.84,0)
IM={i:cairo.ImageSurface.create_from_png(f'sam{i}.png') for i in range(1,5)}
def photo(ctx,i,z,fx=0.5,fy=0.5,dx=0,dy=0):
    s=IM[i]; iw,ih=s.get_width(),s.get_height()
    base=max(W/iw,H/ih)*z
    ctx.save(); ctx.translate(W/2+dx,H/2+dy); ctx.scale(base,base); ctx.translate(-iw*fx,-ih*fy)
    ctx.set_source_surface(s,0,0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint(); ctx.restore()
def shade(ctx,a=0.35):
    g=cairo.LinearGradient(0,1300,0,H); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,0,0,0,0.75)
    ctx.set_source(g); ctx.paint()
    g=cairo.LinearGradient(0,0,0,600); g.add_color_stop_rgba(0,0,0,0,0.55); g.add_color_stop_rgba(1,0,0,0,0)
    ctx.set_source(g); ctx.paint()
def big(ctx,a,b,t,y=1640,ta=0):
    if t>=ta:
        k=ease((t-ta)/0.25)
        ctx.save(); ctx.translate(W/2,y); ctx.scale(0.7+0.3*k,0.7+0.3*k)
        text(ctx,a,0,0,96,a=k); 
        if b: text(ctx,b,0,110,110,col=Y,a=k)
        ctx.restore()
def ring(ctx,x,y,r,t):
    for k in range(2):
        ph=(t*1.2+k*0.5)%1
        ctx.arc(x,y,r*(1+ph*1.2),0,2*math.pi); ctx.set_source_rgba(1,0.2,0.2,1-ph); ctx.set_line_width(10); ctx.stroke()
def s_hook(ctx,t,T):
    z=1.15+2.2*ease(t/1.0)  # fast zoom to hole in first second
    if t>1.0: z=3.35+0.15*(t-1.0)
    photo(ctx,1,z,0.495,0.495)
    shade(ctx)
    ring(ctx,W/2,H/2,120,t)
    big(ctx,"BU NUQSON","EMAS!",t,ta=2.3)
def s_panes(ctx,t,T):
    photo(ctx,2,1.15+0.1*t/T); shade(ctx)
    big(ctx,"SHISHA EMAS:","3 QAVAT AKRIL",t,ta=0.6)
def s_finger(ctx,t,T):
    photo(ctx,3,1.15+0.12*t/T,0.55,0.55); shade(ctx)
    big(ctx,"HAVO","SO'RILMAYDI",t,ta=1.0)
def s_plane(ctx,t,T):
    photo(ctx,4,1.15+0.1*t/T,0.5,0.5,dx=-40*t/T); shade(ctx)
    # pressure arrows outward
    for i in range(8):
        a=i*math.pi/4; ph=(t*0.8+i*0.1)%1
        r1=200+ph*260; x,y=W/2+r1*math.cos(a),980+r1*math.sin(a)*0.6
        ctx.save(); ctx.translate(x,y); ctx.rotate(a); ctx.move_to(0,0); ctx.line_to(-60,-32); ctx.line_to(-60,32); ctx.close_path()
        ctx.set_source_rgba(1,0.84,0,1-ph); ctx.fill(); ctx.restore()
    big(ctx,"ICHKARIDA BOSIM","KATTA",t,ta=0.4)
def s_load(ctx,t,T):
    photo(ctx,2,1.35,0.5,0.5); shade(ctx)
    # highlight outer (top) and middle panes
    k=ease(t/0.4)
    ctx.set_line_width(8); ctx.set_source_rgba(1,0.84,0,k)
    ctx.arc(W/2+30,560,200,0,2*math.pi); ctx.stroke()
    if t>2.2:
        ctx.set_source_rgba(0.4,0.9,1,ease((t-2.2)/0.3)); ctx.arc(W/2,1000,180,0,2*math.pi); ctx.stroke()
    big(ctx,"YUK TASHQI","QAVATDA",t,ta=0.3) if t<3.2 else big(ctx,"O'RTADAGISI","ZAXIRA",t,ta=3.2)
def s_fog(ctx,t,T):
    photo(ctx,1,1.6-0.4*ease(t/T),0.5,0.5)
    fog=max(0,1-t/2.5)
    if fog>0:
        ctx.set_source_rgba(0.85,0.9,0.95,0.6*fog); ctx.paint()
    shade(ctx)
    big(ctx,"OYNA","TERLAMAYDI",t,ta=0.3) if t<T-2.3 else big(ctx,"SIZ BILARMIDINGIZ?","",t,ta=T-2.3)
SC=[s_hook,s_panes,s_finger,s_plane,s_load,s_fog]
def render(i,dur,out):
    surf=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); ctx=cairo.Context(surf)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for f in range(int(dur*FPS)):
        ctx.save(); ctx.set_source_rgb(0,0,0); ctx.paint(); SC[i](ctx,f/FPS,dur); ctx.restore(); surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait()
if __name__=='__main__':
    if sys.argv[1]=='still':
        for spec in sys.argv[2:]:
            i,t,T=spec.split(':'); surf=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); ctx=cairo.Context(surf); SC[int(i)](ctx,float(t),float(T)); surf.write_to_png(f'still{i}.png')
    else:
        d=json.loads(sys.argv[2])
        for i in [int(a) for a in sys.argv[3:]]: render(i,d[i],f's{i}.mp4'); print('s',i,flush=True)
