import math, json, subprocess, sys, cairocffi as cairo
W,H,FPS=1080,1920,30
C=json.load(open('scenes.json')); T=C['T']; IW,IH=C['iw'],C['ih']; SC=C['scenes']
Y=(1,0.84,0); CY=(0.3,0.9,1)
def ease(t): t=min(max(t,0),1); return t*t*(3-2*t)
def zoom(keys,t):
    if t<=keys[0][0]: return keys[0][1]
    for (a,za),(b,zb) in zip(keys,keys[1:]):
        if t<=b: return za+(zb-za)*ease((t-a)/(b-a))
    return keys[-1][1]
def cam(s,t):
    z=zoom(s['keys'],t); base=max(W/IW,H/IH)*z
    hw=W/base/IW/2; hh=H/base/IH/2
    cx=min(max(s['fx'],hw),1-hw); cy=min(max(s['fy'],hh),0.94-hh)
    return z,base,cx,cy
def pt(s,t,px,py):
    z,base,cx,cy=cam(s,t); return W/2+(px-cx)*IW*base, H/2+(py-cy)*IH*base
def text(ctx,s,x,y,size,col=(1,1,1),a=1.0,sc=1.0):
    ctx.save(); ctx.translate(x,y); ctx.scale(sc,sc)
    ctx.select_font_face('Poppins',0,1); ctx.set_font_size(size); w=ctx.text_extents(s)[4]
    ctx.move_to(-w/2,0); ctx.text_path(s)
    ctx.set_source_rgba(0,0,0,0.75*a); ctx.set_line_width(size*0.14); ctx.set_line_join(1); ctx.stroke_preserve()
    ctx.set_source_rgba(*col,a); ctx.fill(); ctx.restore()
def big(ctx,a,b,t,ta,tb=99):
    if t<ta or t>tb: return
    k=ease((t-ta)/0.25); s=0.7+0.3*k
    if t>tb-0.15: k*=max(0,(tb-t)/0.15)
    text(ctx,a,W/2,1560,96,a=k,sc=s)
    if b: text(ctx,b,W/2,1690,112,col=Y,a=k,sc=s)
def ring(ctx,x,y,r,t,col=(1,0.25,0.2)):
    for k in range(2):
        ph=(t*1.2+k*0.5)%1
        ctx.arc(x,y,r*(1+ph*1.0),0,2*math.pi); ctx.set_source_rgba(*col,1-ph); ctx.set_line_width(10); ctx.stroke()
    ctx.arc(x,y,r,0,2*math.pi); ctx.set_source_rgba(*col,0.95); ctx.set_line_width(9); ctx.stroke()
def shade(ctx):
    g=cairo.LinearGradient(0,1250,0,H); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,0,0,0,0.8); ctx.set_source(g); ctx.rectangle(0,1250,W,H); ctx.fill()
    g=cairo.LinearGradient(0,0,0,560); g.add_color_stop_rgba(0,0,0,0,0.6); g.add_color_stop_rgba(1,0,0,0,0); ctx.set_source(g); ctx.rectangle(0,0,W,560); ctx.fill()
def molecule(ctx,x,y,r,ang,a):
    ctx.save(); ctx.translate(x,y); ctx.rotate(ang)
    for s in (-1,1):
        hx,hy=s*r*0.9,r*0.75
        ctx.set_source_rgba(1,1,1,a); ctx.set_line_width(r*0.25); ctx.move_to(0,0); ctx.line_to(hx,hy); ctx.stroke()
        ctx.arc(hx,hy,r*0.45,0,2*math.pi); ctx.fill()
    ctx.arc(0,0,r*0.7,0,2*math.pi); ctx.set_source_rgba(0.95,0.2,0.2,a); ctx.fill(); ctx.restore()
def arrowhead(ctx,x,y,ang,sz,col,a):
    ctx.save(); ctx.translate(x,y); ctx.rotate(ang); ctx.move_to(sz,0); ctx.line_to(-sz*0.6,-sz*0.7); ctx.line_to(-sz*0.6,sz*0.7); ctx.close_path(); ctx.set_source_rgba(*col,a); ctx.fill(); ctx.restore()
def scene_fx(ctx,i,lt):
    t=lt
    s=SC[i]
    if i==0:
        x,y=pt(s,lt,0.62,0.5); ring(ctx,x,y,170,lt)
    elif i==1:
        x,y=pt(s,lt,0.26,0.375); ring(ctx,x,y,130,lt,Y)
        if lt>2.1:
            for k in range(4):
                ph=((lt-2.1)*1.5+k*0.25)%1; r=150+ph*500
                ctx.arc(x,y,r,-0.6,0.6); ctx.set_source_rgba(1,0.84,0,(1-ph)*0.9); ctx.set_line_width(12); ctx.stroke()
    elif i==2:
        x,y=pt(s,lt,0.46,0.55)
        if lt<3.1:
            for k,(sx,sy) in enumerate([(120,520),(960,520),(120,1250),(960,1250)]):
                p=ease(((lt*1.3)+k*0.2)%1.0)
                mx,my=(sx+x)/2+(-80 if k%2 else 80),(sy+y)/2
                bx=sx+(mx-sx)*min(1,p*2); by=sy+(my-sy)*min(1,p*2)
                ctx.move_to(sx,sy); ctx.line_to(bx,by)
                if p>0.5: ctx.line_to(mx+(x-mx)*(p-0.5)*2, my+(y-my)*(p-0.5)*2)
                ctx.set_source_rgba(1,0.84,0,0.9); ctx.set_line_width(9); ctx.stroke()
                if p>0.5: arrowhead(ctx,mx+(x-mx)*(p-0.5)*2, my+(y-my)*(p-0.5)*2, math.atan2(y-my,x-mx),26,Y,0.95)
        else:
            a=ease((lt-3.1)/0.4)
            for k in range(8):
                ang=k*math.pi/4+lt*0.6; r=230+40*math.sin(lt*3+k)
                molecule(ctx,x+r*math.cos(ang),y+0.55*r*math.sin(ang),38,lt*9*(1 if k%2 else -1),a)
    elif i==3:
        x,y=pt(s,lt,0.6,0.535)
        if lt<3.1:
            a=ease(lt/0.3); ctx.set_dash([30,18]); ctx.arc(x,y,300,0,2*math.pi); ctx.set_source_rgba(1,0.45,0.1,a); ctx.set_line_width(16); ctx.stroke(); ctx.set_dash([])
            ctx.arc(x,y,190,0,2*math.pi); ctx.set_source_rgba(1,0.45,0.1,a*0.6); ctx.set_line_width(6); ctx.stroke()
        else:
            ring(ctx,x,y,120,lt,CY)
    elif i==4:
        x,y=pt(s,lt,0.62,0.5); r=330; st=lt*2.2
        ctx.arc(x,y,r,st,st+4.2); ctx.set_source_rgba(1,0.84,0,0.95); ctx.set_line_width(14); ctx.stroke()
        arrowhead(ctx,x+r*math.cos(st+4.2),y+r*math.sin(st+4.2),st+4.2+math.pi/2,34,Y,1)
TX=[(0.15,2.65,"ICHIDAN","ISITMAYDI!"),(2.7,4.3,"BU —","AFSONA!"),(4.35,6.35,"MAGNETRON","LAMPASI"),(6.4,10.1,"SEKUNDIGA","2,5 MILLIARD"),
(10.2,13.2,"DEVORLARDAN","QAYTADI"),(13.2,16.5,"SUV MOLEKULALARI","AYLANADI"),(16.5,17.9,"MANA SHU","ISSIQLIK!"),
(18.0,21.0,"FAQAT","2–3 SANTIMETR"),(21.0,24.4,"O'RTASI","SEKIN ISIYDI"),(24.5,27.15,"TARELKA","AYLANADI"),(27.2,30.0,"SIZ BILARMIDINGIZ?","IZOHDA YOZING!")]
# karaoke
words=[]
for a,b,txt in C['segs']:
    ws=txt.split(); wl=[len(x)+2 for x in ws]; tot=sum(wl); t=a
    idx0=len(words); chunk=[]; chunks=[]
    for x,l in zip(ws,wl):
        d=(b-a)*l/tot; words.append([x.upper(),t,t+d]); t+=d
    cur=[]
    for j in range(idx0,len(words)):
        if cur and (len(cur)==3 or sum(len(words[k][0]) for k in cur)+len(words[j][0])>18): chunks.append(cur); cur=[]
        cur.append(j)
    chunks.append(cur)
    for ch in chunks:
        for j in ch: words[j].append(ch)
def karaoke(ctx,t):
    cur=None
    for j,w in enumerate(words):
        if w[1]<=t<w[2]+0.12: cur=j
    if cur is None: return
    ch=words[cur][3]; ctx.select_font_face('Poppins',0,1); size=68
    ctx.set_font_size(size); sp=ctx.text_extents(' ')[4]
    ws=[ctx.text_extents(words[j][0])[4]*(1.08 if j==cur else 1) for j in ch]; tot=sum(ws)+sp*(len(ch)-1); x=W/2-tot/2
    for j,w in zip(ch,ws):
        text(ctx,words[j][0],x+w/2,300,size,col=Y if j==cur else (1,1,1),sc=1.08 if j==cur else 1); x+=w+sp
def frame(ctx,t):
    shade(ctx)
    i=max(k for k,s in enumerate(SC) if s['t0']<=t); lt=t-SC[i]['t0']
    if i>0 and lt<0.5:
        ctx.push_group(); scene_fx(ctx,i-1,t-SC[i-1]['t0']); ctx.pop_group_to_source(); ctx.paint_with_alpha(1-ease(lt/0.5))
        ctx.push_group(); scene_fx(ctx,i,lt); ctx.pop_group_to_source(); ctx.paint_with_alpha(ease(lt/0.5))
    else: scene_fx(ctx,i,lt)
    for a,b,s1,s2 in TX: big(ctx,s1,s2,t,a,b)
    karaoke(ctx,t)
    ctx.select_font_face('Poppins',0,0); ctx.set_font_size(30); ctx.move_to(40,1880); ctx.set_source_rgba(1,1,1,0.75); ctx.show_text("AI yordamida yaratilgan")

if __name__=='__main__':
    if sys.argv[1]=='still':
        for tt in sys.argv[2:]:
            surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); ctx=cairo.Context(surf); ctx.set_source_rgb(0.35,0.35,0.4); ctx.paint(); frame(ctx,float(tt)); surf.write_to_png(f'ov_{tt}.png')
    else:
        surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); ctx=cairo.Context(surf)
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','music.wav',
          '-c:v','libvpx-vp9','-pix_fmt','yuva420p','-b:v','2M','-deadline','realtime','-cpu-used','8','-row-mt','1','-auto-alt-ref','0',
          '-c:a','libopus','-b:a','96k','-t',str(T),'-shortest','overlay.webm'],stdin=subprocess.PIPE)
        for f in range(int(T*FPS)):
            ctx.save(); ctx.set_operator(cairo.OPERATOR_CLEAR); ctx.paint(); ctx.restore(); frame(ctx,f/FPS); surf.flush(); p.stdin.write(bytes(surf.get_data()))
        p.stdin.close(); p.wait(); print('done')
