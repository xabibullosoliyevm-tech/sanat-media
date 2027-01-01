import math, cairocffi as cairo, subprocess, sys, json
sys.path.insert(0,'/home/claude/top')
from scenes import W,H,FPS,ease,text
Y=(1,0.84,0)
IM={i:cairo.ImageSurface.create_from_png(f'muz{i}.png') for i in range(1,6)}
def photo(ctx,i,z,fx=0.5,fy=0.5,dx=0,dy=0):
    s=IM[i]; iw,ih=s.get_width(),s.get_height(); base=max(W/iw,H/ih)*z
    ctx.save(); ctx.translate(W/2+dx,H/2+dy); ctx.scale(base,base); ctx.translate(-iw*fx,-ih*fy)
    ctx.set_source_surface(s,0,0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint(); ctx.restore()
def shade(ctx):
    g=cairo.LinearGradient(0,1250,0,H); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,0,0,0,0.8); ctx.set_source(g); ctx.paint()
    g=cairo.LinearGradient(0,0,0,650); g.add_color_stop_rgba(0,0,0,0,0.6); g.add_color_stop_rgba(1,0,0,0,0); ctx.set_source(g); ctx.paint()
def big(ctx,a,b,t,y=1620,ta=0):
    if t<ta: return
    k=ease((t-ta)/0.25); ctx.save(); ctx.translate(W/2,y); ctx.scale(0.7+0.3*k,0.7+0.3*k)
    text(ctx,a,0,0,96,a=k)
    if b: text(ctx,b,0,112,112,col=Y,a=k)
    ctx.restore()
def ring(ctx,x,y,r,t,col=(1,0.2,0.2)):
    for k in range(2):
        ph=(t*1.2+k*0.5)%1; ctx.arc(x,y,r*(1+ph*1.2),0,2*math.pi); ctx.set_source_rgba(*col,1-ph); ctx.set_line_width(10); ctx.stroke()
def arrows(ctx,t,x0,y0,dx,dy,col,n=4):
    for i in range(n):
        ph=(t*0.9+i/n)%1; x=x0+dx*ph; y=y0+dy*ph; a=math.atan2(dy,dx)
        ctx.save(); ctx.translate(x,y); ctx.rotate(a); ctx.move_to(30,0); ctx.line_to(-30,-26); ctx.line_to(-30,26); ctx.close_path()
        ctx.set_source_rgba(*col,math.sin(ph*math.pi)); ctx.fill(); ctx.restore()
def s0(ctx,t,T):
    z=1.15+0.5*ease(t/0.9) if t<0.9 else 1.65+0.04*(t-0.9)
    photo(ctx,1,z,0.5,0.35); shade(ctx); ring(ctx,W/2,760,110,t,(0.5,0.85,1))
    if t<2.35: big(ctx,"SOVUQ","YARATMAYDI!",t,ta=0.25)
    else: big(ctx,"ISSIQNI","CHIQARADI!",t,ta=2.35)
def s1(ctx,t,T):
    photo(ctx,2,1.16+0.12*t/T,0.5,0.45); shade(ctx)
    if t>0.6: arrows(ctx,t,W/2-40,700,-260,0,(0.5,0.85,1))
    big(ctx,"SOVUTUVCHI","ISSIQNI YUTADI",t,ta=0.4)
def s2(ctx,t,T):
    photo(ctx,3,1.18+0.15*t/T,0.5,0.55); shade(ctx); ring(ctx,W/2+20,1000,170,t,(1,0.55,0.1))
    big(ctx,"KOMPRESSOR","SIQADI",t,ta=0.3)
def s3(ctx,t,T):
    photo(ctx,4,1.16+0.12*t/T,0.55,0.45); shade(ctx)
    for k in range(3): arrows(ctx,t+k*0.3,W/2-200+k*200,1050,0,-420,(1,0.5,0.1),3)
    big(ctx,"ORQASI","ILIQ!",t,ta=0.4) if t<3.9 else big(ctx,"ISSIQ","OSHXONAGA",t,ta=3.9)
def s4(ctx,t,T):
    photo(ctx,5,1.16+0.1*t/T,0.5,0.5,dx=-30*t/T); shade(ctx); ring(ctx,W/2+320,800,120,t,(1,0.5,0.1))
    big(ctx,"OSHXONA","ISIYDI!",t,ta=0.8)
def s5(ctx,t,T):
    photo(ctx,1,1.7-0.5*ease(t/T),0.5,0.4); shade(ctx)
    big(ctx,"SIZ","BILARMIDINGIZ?",t,ta=0.2)
SC=[s0,s1,s2,s3,s4,s5]
ST=[0,5.15,11.2,14.55,21.25,25.75]; TOTAL=28.8; XF=0.4
if __name__=='__main__':
    still = len(sys.argv)>1 and sys.argv[1]=='still'
    def frame(ctx,t):
        k=max(i for i in range(len(ST)) if ST[i]<=t); e=(ST[k+1] if k+1<len(ST) else TOTAL)
        ctx.set_source_rgb(0,0,0); ctx.paint(); SC[k](ctx,t-ST[k],e-ST[k])
        if k>0 and t-ST[k]<XF:
            ctx.push_group(); ctx.set_source_rgb(0,0,0); ctx.paint(); SC[k-1](ctx,t-ST[k-1],ST[k]-ST[k-1]); ctx.pop_group_to_source(); ctx.paint_with_alpha(1-(t-ST[k])/XF)
    surf=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); ctx=cairo.Context(surf)
    if still:
        for tt in sys.argv[2:]:
            frame(ctx,float(tt)); surf.write_to_png(f'still_{tt}.png')
        sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','nomix.mp4'],stdin=subprocess.PIPE)
    for f in range(int(TOTAL*FPS)):
        ctx.save(); frame(ctx,f/FPS); ctx.restore(); surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait(); print('done')
