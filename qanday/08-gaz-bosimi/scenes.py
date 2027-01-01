import math, cairocffi as cairo, subprocess, sys
sys.path.insert(0,'/home/claude/top')
from scenes import W,H,FPS,ease,text
Y=(1,0.84,0)
IM={i:cairo.ImageSurface.create_from_png(f'gaz{i}.png') for i in range(1,6)}
def photo(ctx,i,z,fx=0.5,fy=0.5,dx=0,dy=0):
    s=IM[i]; iw,ih=s.get_width(),s.get_height(); base=max(W/iw,H/ih)*z
    ctx.save(); ctx.translate(W/2+dx,H/2+dy); ctx.scale(base,base); ctx.translate(-iw*fx,-ih*fy)
    ctx.set_source_surface(s,0,0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint(); ctx.restore()
def shade(ctx,k=0.8):
    g=cairo.LinearGradient(0,1200,0,H); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,0,0,0,k); ctx.set_source(g); ctx.paint()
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
def arrows(ctx,t,x0,y0,dx,dy,col,n=4,sz=1):
    for i in range(n):
        ph=(t*0.9+i/n)%1; x=x0+dx*ph; y=y0+dy*ph; a=math.atan2(dy,dx)
        ctx.save(); ctx.translate(x,y); ctx.rotate(a); ctx.scale(sz,sz); ctx.move_to(30,0); ctx.line_to(-30,-26); ctx.line_to(-30,26); ctx.close_path()
        ctx.set_source_rgba(*col,math.sin(ph*math.pi)); ctx.fill(); ctx.restore()
BLUE=(0.35,0.7,1)
def s0(ctx,t,T):   # hook: weak flame
    z=1.18+1.0*ease(t/0.8) if t<0.8 else 2.18+0.05*(t-0.8)
    photo(ctx,1,z,0.49,0.67); shade(ctx); ring(ctx,W/2,H/2,150,t,BLUE)
    if t<3.3: big(ctx,"GAZ NEGA","ZO'RG'A YONADI?",t,ta=0.15)
    else: big(ctx,"","NEGA?",t,ta=3.3,y=1560)
def s1(ctx,t,T):   # pipe like water
    photo(ctx,2,1.18+0.12*t/T,0.55,0.45); shade(ctx)
    arrows(ctx,t,300,1010,520,-250,BLUE,5)
    big(ctx,"GAZ SUVDEK","OQADI",t,ta=0.3)
def s2(ctx,t,T):   # whole mahalla
    photo(ctx,3,1.16+0.18*ease(t/T),0.5,0.5); shade(ctx)
    for x,y in [(300,700),(700,620),(520,980),(820,1050),(240,1150)]:
        ring(ctx,x,y,40,t+x*0.001,(1,0.6,0.2))
    big(ctx,"HAMMA BIRDAN","YOQADI!",t,ta=0.3)
def s3(ctx,t,T):   # counter 46 -> 72
    photo(ctx,3,1.5+0.1*t/T,0.5,0.6); ctx.set_source_rgba(0,0,0,0.6); ctx.paint()
    v=46+26*ease((t-0.6)/2.2)
    text(ctx,"KUNIGA",W/2,640,80,a=ease(t/0.3))
    text(ctx,f"{v:.0f}",W/2,900,300,col=(1,0.35,0.25) if v>=71.5 else (1,1,1),a=ease(t/0.3))
    text(ctx,"MLN M³",W/2,1120,110,col=Y,a=ease(t/0.3))
    if t>2.8:
        k=ease((t-2.8)/0.3); ctx.save(); ctx.translate(W/2,1320); ctx.scale(k,k); text(ctx,"46 → 72",0,0,90,a=k); ctx.restore()
def s4(ctx,t,T):   # start vs end of pipe
    photo(ctx,2,1.2+0.08*t/T,0.5,0.45,dx=-40*t/T); shade(ctx,0.9)
    x0,x1,y=140,940,1240; ctx.set_line_width(46); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    g=cairo.LinearGradient(x0,0,x1,0); g.add_color_stop_rgb(0,0.2,0.9,0.35); g.add_color_stop_rgb(0.5,1,0.8,0.1); g.add_color_stop_rgb(1,1,0.2,0.2)
    rev=ease((t-0.3)/1.2); ctx.move_to(x0,y); ctx.line_to(x0+(x1-x0)*rev,y); ctx.set_source(g); ctx.stroke()
    for i in range(6):
        ph=(t*0.7+i/6)%1; x=x0+(x1-x0)*ph
        if x<x0+(x1-x0)*rev: ctx.arc(x,y,20*(1-ph)+4,0,2*math.pi); ctx.set_source_rgba(1,1,1,0.9*(1-ph)); ctx.fill()
    text(ctx,"BOSHI",x0+40,y-90,56,col=(0.3,1,0.45),a=ease(t/0.4)); text(ctx,"OXIRI",x1-40,y-90,56,col=(1,0.35,0.35),a=ease((t-1.2)/0.4))
    big(ctx,"OXIRGI UYLARGA","BOSIM KAM",t,ta=1.6)
def s5(ctx,t,T):   # illegal pump
    photo(ctx,4,1.18+0.25*ease(t/1.0),0.5,0.53); shade(ctx); ring(ctx,W/2,H/2,190,t)
    if t<3.0: big(ctx,"NOQONUNIY","NASOS!",t,ta=0.3)
    else: big(ctx,"QO'SHNIDA","GAZ YO'Q",t,ta=3.0)
def s6(ctx,t,T):   # question
    photo(ctx,5,1.9-0.7*ease(t/T),0.51,0.62); shade(ctx)
    if t<3.0: big(ctx,"BOSHIDAMI YOKI","OXIRIDAMI?",t,ta=0.15)
    else: big(ctx,"IZOHDA","YOZING!",t,ta=3.0)
SC=[s0,s1,s2,s3,s4,s5,s6]
ST=[0,3.95,7.75,11.3,15.75,21.1,27.35]; TOTAL=32.0; XF=0.35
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
