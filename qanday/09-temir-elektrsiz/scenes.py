import math, cairocffi as cairo, subprocess, sys
sys.path.insert(0,'/home/claude/top')
from scenes import W,H,FPS,ease,text,pill
Y=(1,0.84,0)
IM={i:cairo.ImageSurface.create_from_png(f't{i}.png') for i in range(1,8)}
def photo(ctx,i,z,fx=0.5,fy=0.5,dx=0,dy=0):
    s=IM[i]; iw,ih=s.get_width(),s.get_height(); base=max(W/iw,H/ih)*z
    ctx.save(); ctx.translate(W/2+dx,H/2+dy); ctx.scale(base,base); ctx.translate(-iw*fx,-ih*fy)
    ctx.set_source_surface(s,0,0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint(); ctx.restore()
def shade(ctx,k=0.85):
    g=cairo.LinearGradient(0,1150,0,H); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,0,0,0,k); ctx.set_source(g); ctx.paint()
    g=cairo.LinearGradient(0,0,0,500); g.add_color_stop_rgba(0,0,0,0,0.55); g.add_color_stop_rgba(1,0,0,0,0); ctx.set_source(g); ctx.paint()
def big(ctx,a,b,t,y=1560,ta=0):
    if t<ta: return
    k=ease((t-ta)/0.25); ctx.save(); ctx.translate(W/2,y); ctx.scale(0.75+0.25*k,0.75+0.25*k)
    text(ctx,a,0,0,92,a=k); text(ctx,b,0,110,108,col=Y,a=k); ctx.restore()
def tag(ctx,s,t):
    k=ease(t/0.3); pill(ctx,s,W/2,1420,44,a=k)
def flash(ctx,t,d=0.35,c=(0,0,0)):
    if t<d: ctx.set_source_rgba(*c,1-t/d); ctx.paint()
def s0(ctx,t,T):
    z=1.15+0.55*ease(t/0.9) if t<0.9 else 1.70+0.03*(t-0.9)
    photo(ctx,1,z,0.58,0.36); shade(ctx); big(ctx,"AGAR ELEKTR","O'CHSA-CHI?",t,ta=0.15)
def s1(ctx,t,T):
    photo(ctx,2,1.18+0.15*t/T,0.55,0.38); shade(ctx); flash(ctx,t,0.5,(1,1,0.9)); tag(ctx,"1-SONIYA",t); big(ctx,"SHAHAR","ZIMISTONDA",t,ta=0.3)
def s2(ctx,t,T):
    photo(ctx,3,1.18+0.12*t/T,0.55,0.35,dx=-30*t/T); shade(ctx); tag(ctx,"1-SOAT",t); big(ctx,"SVETOFOR","ISHLAMAYDI",t,ta=0.3)
def s3(ctx,t,T):
    photo(ctx,4,1.2+0.2*ease(t/T),0.6,0.45); shade(ctx); tag(ctx,"4-SOAT",t)
    if t<1.9: big(ctx,"MUZLATKICH","ILIYDI",t,ta=0.3)
    else: big(ctx,"XAYR,","MUZQAYMOQ!",t,ta=1.9)
def s4(ctx,t,T):
    photo(ctx,5,1.7-0.5*ease(t/T),0.5,0.3); shade(ctx); tag(ctx,"YARIM TUN",t); big(ctx,"OSMONDA","SOMON YO'LI",t,ta=0.8)
def s5(ctx,t,T):
    photo(ctx,6,1.18+0.08*t/T,0.55,0.4); shade(ctx); flash(ctx,t,0.4,(1,1,0.95)); tag(ctx,"ERTASI KUNI",t); big(ctx,"CHIROQ","QAYTDI!",t,ta=0.2)
def s6(ctx,t,T):
    z=1.18+0.25*ease(t/T); photo(ctx,7,z,0.45,0.5)
    dark=ease((t-0.9)/0.6)*0.45; ctx.set_source_rgba(0,0,0,dark); ctx.paint()
    shade(ctx); big(ctx,"TEMIR UNI","O'ZI O'CHIRDI",t,ta=0.3)
def s7(ctx,t,T):
    photo(ctx,7,1.9+0.15*t/T,0.72,0.33); ctx.set_source_rgba(0,0,0,0.35); ctx.paint(); shade(ctx)
    big(ctx,"SIZ BIR KUN","CHIDARMIDINGIZ?",t,ta=0.15)
    if t>1.6: text(ctx,"@qandayyasaladi.uz",W/2,1800,46,a=ease((t-1.6)/0.3))
SC=[s0,s1,s2,s3,s4,s5,s6,s7]
ST=[0,3.35,7.05,11.05,14.7,18.35,20.25,23.5]; TOTAL=26.7; XF=0.35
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
