import math, cairocffi as cairo, subprocess, sys, json, random, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
from scenes import W, H, FPS, ease, text, pill, bg
Y = (1, 0.84, 0)
# 06 — Mikroto'lqinli pech ovqatni ichidan isitmaydi (cairo grafika; AI Studio rasm limiti tugagan kun)

def cam(ctx, z, cx=W/2, cy=980):
    ctx.translate(cx, cy); ctx.scale(z, z); ctx.translate(-cx, -cy)

def rrect(ctx, x, y, w, h, r):
    ctx.new_path(); ctx.arc(x+w-r, y+r, r, -math.pi/2, 0); ctx.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    ctx.arc(x+r, y+h-r, r, math.pi/2, math.pi); ctx.arc(x+r, y+r, r, math.pi, 3*math.pi/2); ctx.close_path()

def shade(ctx):
    g = cairo.LinearGradient(0, 1350, 0, H); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.7)
    ctx.set_source(g); ctx.paint()

def big(ctx, a, b, t, y=1640, ta=0):
    if t >= ta:
        k = ease((t-ta)/0.25)
        ctx.save(); ctx.translate(W/2, y); ctx.scale(0.7+0.3*k, 0.7+0.3*k)
        text(ctx, a, 0, 0, 92, a=k)
        if b: text(ctx, b, 0, 112, 108, col=Y, a=k)
        ctx.restore()

def steam(ctx, x, y, t, n=4, a=0.5):
    for i in range(n):
        ph = (t*0.6 + i/n) % 1
        ctx.save(); ctx.translate(x + (i-(n-1)/2)*38 + 18*math.sin(t*2+i), y - ph*180)
        ctx.move_to(0, 0)
        for s in range(6):
            ctx.rel_curve_to(14, -10, -14, -20, 0, -30)
        ctx.set_source_rgba(1, 1, 1, a*(1-ph)); ctx.set_line_width(8); ctx.set_line_cap(1); ctx.stroke(); ctx.restore()

def bowl(ctx, x, y, s, t, hot=(1, 0.55, 0.15)):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.save(); ctx.scale(1, 0.28); ctx.arc(0, 60/0.28, 190, 0, 2*math.pi); ctx.restore()
    ctx.set_source_rgba(0.75, 0.85, 0.95, 0.35); ctx.fill()  # turntable glass
    ctx.move_to(-140, 0); ctx.curve_to(-130, 110, 130, 110, 140, 0); ctx.close_path()
    g = cairo.LinearGradient(-140, 0, 140, 0); g.add_color_stop_rgb(0, 0.85, 0.85, 0.9); g.add_color_stop_rgb(0.5, 1, 1, 1); g.add_color_stop_rgb(1, 0.7, 0.7, 0.78)
    ctx.set_source(g); ctx.fill()
    ctx.save(); ctx.scale(1, 0.25); ctx.arc(0, 0, 140, 0, 2*math.pi); ctx.restore()
    ctx.set_source_rgb(*hot); ctx.fill()
    ctx.restore()
    steam(ctx, x, y-20*s, t, a=0.55)

def microwave(ctx, x, y, w, h, t, glow=1.0, door=True):
    # body
    rrect(ctx, x, y, w, h, 36)
    g = cairo.LinearGradient(0, y, 0, y+h); g.add_color_stop_rgb(0, 0.82, 0.84, 0.88); g.add_color_stop_rgb(1, 0.55, 0.57, 0.62)
    ctx.set_source(g); ctx.fill()
    # window
    wx, wy, ww, wh = x+50, y+50, w*0.66, h-100
    rrect(ctx, wx, wy, ww, wh, 20)
    rg = cairo.RadialGradient(wx+ww/2, wy+wh*0.55, 20, wx+ww/2, wy+wh*0.55, ww*0.7)
    rg.add_color_stop_rgb(0, 1.0*glow+0.1, 0.78*glow+0.1, 0.35*glow+0.1); rg.add_color_stop_rgb(1, 0.35*glow+0.05, 0.22*glow+0.05, 0.08+0.05)
    ctx.set_source(rg); ctx.fill_preserve()
    ctx.set_source_rgb(0.15, 0.15, 0.18); ctx.set_line_width(10); ctx.stroke()
    # control panel
    px = wx+ww+40
    rrect(ctx, px, wy, x+w-50-px, wh, 16); ctx.set_source_rgb(0.2, 0.21, 0.24); ctx.fill()
    rrect(ctx, px+20, wy+26, x+w-90-px, 70, 10); ctx.set_source_rgb(0.05, 0.12, 0.08); ctx.fill()
    ctx.select_font_face('Poppins', 0, 1); ctx.set_font_size(46); ctx.set_source_rgb(0.3, 1, 0.5)
    sec = max(0, 30 - int(t)); ctx.move_to(px+36, wy+78); ctx.show_text(f"0:{sec:02d}")
    for i in range(3):
        for j in range(3):
            ctx.arc(px+50+j*((x+w-90-px)/3), wy+160+i*80, 22, 0, 2*math.pi); ctx.set_source_rgb(0.55, 0.57, 0.62); ctx.fill()
    return wx, wy, ww, wh

def xmark(ctx, x, y, r, k):
    ctx.set_source_rgba(1, 0.2, 0.2, k); ctx.set_line_width(26); ctx.set_line_cap(1)
    ctx.move_to(x-r, y-r); ctx.line_to(x+r, y+r); ctx.move_to(x+r, y-r); ctx.line_to(x-r, y+r); ctx.stroke()

def arrow(ctx, x0, y0, x1, y1, col, a=1, wdt=14):
    ang = math.atan2(y1-y0, x1-x0)
    ctx.set_source_rgba(*col, a); ctx.set_line_width(wdt); ctx.set_line_cap(1)
    ctx.move_to(x0, y0); ctx.line_to(x1-30*math.cos(ang), y1-30*math.sin(ang)); ctx.stroke()
    ctx.save(); ctx.translate(x1, y1); ctx.rotate(ang); ctx.move_to(0, 0); ctx.line_to(-44, -26); ctx.line_to(-44, 26); ctx.close_path(); ctx.fill(); ctx.restore()

# ---------- scenes ----------
def s_hook(ctx, t, T):
    bg(ctx, t)
    z = 1.0 + 0.45*ease(t/1.0) + 0.03*t  # fast zoom in first second
    ctx.save(); cam(ctx, z, W/2, 1000)
    wx, wy, ww, wh = microwave(ctx, 90, 700, 900, 600, t, glow=0.9+0.1*math.sin(t*8))
    bowl(ctx, wx+ww/2, wy+wh*0.62, 0.9, t)
    ctx.restore()
    # "inside -> out" arrows crossed
    if t > 1.4:
        k = ease((t-1.4)/0.3); cx, cy = W/2-60, 1060
        for i in range(6):
            a = i*math.pi/3
            arrow(ctx, cx+40*math.cos(a), cy+40*math.sin(a), cx+190*math.cos(a), cy+190*math.sin(a), (1, 0.6, 0.2), k, 12)
        if t > 2.2: xmark(ctx, cx, cy, 150, ease((t-2.2)/0.25))
    shade(ctx)
    big(ctx, "ICHIDAN", "ISITMAYDI!", t, ta=0.9)

def magnetron(ctx, x, y, s):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for i in range(7):
        rrect(ctx, -110, -90+i*26, 220, 12, 4); ctx.set_source_rgb(0.7, 0.72, 0.76); ctx.fill()
    rrect(ctx, -70, -110, 140, 220, 20)
    g = cairo.LinearGradient(-70, 0, 70, 0); g.add_color_stop_rgb(0, 0.55, 0.3, 0.15); g.add_color_stop_rgb(0.5, 0.95, 0.6, 0.3); g.add_color_stop_rgb(1, 0.5, 0.28, 0.14)
    ctx.set_source(g); ctx.fill()
    rrect(ctx, -25, -170, 50, 70, 10); ctx.set_source_rgb(0.85, 0.85, 0.9); ctx.fill()
    ctx.restore()

def s_magnetron(ctx, t, T):
    bg(ctx, t)
    ctx.save(); cam(ctx, 1.05+0.06*t/T)
    # cutaway cavity
    cx0, cy0, cw, ch = 110, 620, 600, 700
    rrect(ctx, cx0, cy0, cw, ch, 24); ctx.set_source_rgba(0.6, 0.65, 0.75, 0.18); ctx.fill_preserve()
    ctx.set_source_rgb(0.75, 0.78, 0.85); ctx.set_line_width(12); ctx.stroke()
    # waveguide
    rrect(ctx, cx0+cw-10, 760, 240, 90, 12); ctx.set_source_rgb(0.45, 0.47, 0.52); ctx.fill()
    magnetron(ctx, 880, 980, 1.0)
    # waves into cavity
    for k in range(5):
        ph = (t*1.6 + k/5) % 1
        xx = cx0+cw-20 - ph*(cw-80)
        ctx.set_source_rgba(1, 0.84, 0, 1-ph); ctx.set_line_width(8)
        for yy in range(-3, 4):
            yv = 805 + yy*0
        ctx.move_to(xx, 680)
        for s in range(60):
            yy = 680 + s*10; ctx.line_to(xx + 18*math.sin(s*0.9 + t*20), yy)
        ctx.stroke()
    bowl(ctx, cx0+cw/2, cy0+ch-160, 0.85, t)
    ctx.restore()
    pill(ctx, "MAGNETRON", 880, 1200, 54, a=ease((t-0.3)/0.3))
    arrow(ctx, 880, 1150, 880, 1100, Y, ease((t-0.3)/0.3), 10)
    shade(ctx)
    if t < 2.1: big(ctx, "ICHIDA", "MAGNETRON", t, ta=0.2)
    else: big(ctx, "SONIYASIGA", "2,5 MILLIARD", t, ta=2.1)

def molecule(ctx, x, y, r, ang, heat):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    for s in (-1, 1):
        hx, hy = s*r*0.95*math.cos(0.9), r*0.95*math.sin(0.9)
        ctx.arc(hx, hy, r*0.55, 0, 2*math.pi); ctx.set_source_rgb(0.95, 0.95, 1); ctx.fill()
    ctx.arc(0, 0, r, 0, 2*math.pi)
    rg = cairo.RadialGradient(-r*0.3, -r*0.3, 2, 0, 0, r); rg.add_color_stop_rgb(0, 1, 0.55+0.3*(1-heat), 0.5); rg.add_color_stop_rgb(1, 0.85, 0.12, 0.12)
    ctx.set_source(rg); ctx.fill(); ctx.restore()

def s_molecules(ctx, t, T):
    heat = min(1, t/T*1.3)
    bg(ctx, t, hue=(0.05+0.12*heat, 0.05, 0.12-0.05*heat))
    random.seed(3)
    ctx.save(); cam(ctx, 1.1-0.05*t/T)
    # field waves
    for k in range(3):
        ctx.set_source_rgba(1, 0.84, 0, 0.25); ctx.set_line_width(6); ctx.move_to(0, 560+k*330)
        for xx in range(0, W+20, 20): ctx.line_to(xx, 560+k*330 + 30*math.sin(xx*0.02 - t*12))
        ctx.stroke()
    for i in range(14):
        x = 150 + (i % 4)*260 + random.uniform(-40, 40); y = 620 + (i//4)*230 + random.uniform(-30, 30)
        spd = 6 + 26*heat
        ang = math.sin(t*spd + i)*1.2
        jx = math.sin(t*37+i*3)*12*heat; jy = math.cos(t*41+i*5)*12*heat
        if heat > 0.35:
            ctx.arc(x+jx, y+jy, 95, 0, 2*math.pi); ctx.set_source_rgba(1, 0.4, 0.1, 0.18*(heat-0.35)/0.65); ctx.fill()
        molecule(ctx, x+jx, y+jy, 46, ang, heat)
    ctx.restore()
    shade(ctx)
    if t < 2.5: big(ctx, "SUV", "SILKINADI", t, ta=0.2)
    else: big(ctx, "ISHQALANIB", "QIZIYDI", t, ta=2.5)

def slab(ctx, cx, cy, rx, ry, t, band_k, cond_k):
    # food cross-section: core colour shifts with conduction
    core = (0.35+0.4*cond_k, 0.55-0.2*cond_k, 0.95-0.6*cond_k)
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 2*math.pi); ctx.restore()
    ctx.set_source_rgb(0.98, 0.45, 0.12); ctx.fill()
    inner = 1 - 0.28*band_k
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx*inner, ry*inner)
    rg = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    rg.add_color_stop_rgb(0, *core); rg.add_color_stop_rgb(max(0.01, 0.6+0.3*(1-cond_k)), *core); rg.add_color_stop_rgb(1, 0.98, 0.55, 0.2)
    ctx.arc(0, 0, 1, 0, 2*math.pi); ctx.set_source(rg); ctx.fill(); ctx.restore()

def s_depth(ctx, t, T):
    bg(ctx, t)
    band = ease(t/1.2); cond = ease((t-3.6)/2.5)
    ctx.save(); cam(ctx, 1.0+0.08*t/T)
    cx, cy, rx, ry = W/2, 1000, 420, 330
    slab(ctx, cx, cy, rx, ry, t, band, cond)
    # incoming waves from outside
    for k in range(4):
        a = k*math.pi/2 + 0.6
        ph = (t*1.5 + k*0.25) % 1
        x0, y0 = cx + (rx+260)*math.cos(a), cy + (ry+220)*math.sin(a)
        x1, y1 = cx + (rx-90)*math.cos(a), cy + (ry-80)*math.sin(a)
        arrow(ctx, x0, y0, x0+(x1-x0)*(0.4+0.6*ph), y0+(y1-y0)*(0.4+0.6*ph), Y, 0.9*(1-cond*0.7), 12)
    # depth ruler on right edge
    if t > 0.8 and t < 3.6:
        k = ease((t-0.8)/0.3)
        ctx.set_source_rgba(1, 1, 1, k); ctx.set_line_width(6)
        ctx.move_to(cx+rx, cy); ctx.line_to(cx+rx*0.72, cy); ctx.stroke()
        for xx in (cx+rx, cx+rx*0.72):
            ctx.move_to(xx, cy-30); ctx.line_to(xx, cy+30); ctx.stroke()
        pill(ctx, "2–3 SM", cx+rx*0.86, cy-80, 50, a=k)
    # conduction arrows inward
    if cond > 0:
        for i in range(8):
            a = i*math.pi/4; ph = (t*0.7 + i*0.12) % 1
            r0 = 0.72 - 0.45*ph
            arrow(ctx, cx+rx*r0*math.cos(a), cy+ry*r0*math.sin(a), cx+rx*(r0-0.18)*math.cos(a), cy+ry*(r0-0.18)*math.sin(a), (1, 0.5, 0.2), cond*(1-ph), 10)
    ctx.restore()
    shade(ctx)
    if t < 3.6: big(ctx, "FAQAT", "2–3 SANTIMETR", t, ta=0.5)
    else: big(ctx, "O'RTASI", "SEKIN ISIYDI", t, ta=3.6)

def thermo(ctx, x, y, frac, col, a=1):
    rrect(ctx, x-22, y-180, 44, 200, 22); ctx.set_source_rgba(1, 1, 1, 0.9*a); ctx.fill()
    ctx.arc(x, y+30, 40, 0, 2*math.pi); ctx.set_source_rgba(*col, a); ctx.fill()
    rrect(ctx, x-11, y-170+160*(1-frac), 22, 170*frac+20, 11); ctx.set_source_rgba(*col, a); ctx.fill()

def s_plate(ctx, t, T):
    bg(ctx, t)
    ctx.save(); cam(ctx, 1.12-0.06*t/T)
    cx, cy = W/2, 980
    ctx.arc(cx, cy, 420, 0, 2*math.pi); ctx.set_source_rgb(0.93, 0.94, 0.96); ctx.fill()
    ctx.arc(cx, cy, 330, 0, 2*math.pi)
    rg = cairo.RadialGradient(cx, cy, 20, cx, cy, 330)
    rg.add_color_stop_rgb(0, 0.25, 0.55, 1.0); rg.add_color_stop_rgb(0.45, 0.35, 0.6, 0.95); rg.add_color_stop_rgb(0.75, 1.0, 0.55, 0.15); rg.add_color_stop_rgb(1, 0.95, 0.2, 0.1)
    ctx.set_source(rg); ctx.fill()
    random.seed(7)
    for i in range(26):  # bubbles on the hot rim
        a = random.uniform(0, 2*math.pi); r = random.uniform(250, 320); ph = (t*1.3 + random.random()) % 1
        ctx.arc(cx+r*math.cos(a), cy+r*math.sin(a), 6+16*ph, 0, 2*math.pi); ctx.set_source_rgba(1, 0.9, 0.6, 0.8*(1-ph)); ctx.set_line_width(4); ctx.stroke()
    steam(ctx, cx+260, cy-260, t, 3, 0.6); steam(ctx, cx-280, cy-200, t+0.4, 3, 0.6)
    ctx.restore()
    k = ease((t-0.3)/0.3)
    thermo(ctx, 150, 860, 0.92, (0.95, 0.2, 0.1), k); thermo(ctx, 930, 860, 0.18, (0.25, 0.55, 1.0), ease((t-1.6)/0.3))
    # ring around cold centre
    if t > 1.6:
        ph = (t*1.2) % 1
        ctx.arc(W/2, 980, 120*(1+ph*0.6), 0, 2*math.pi); ctx.set_source_rgba(0.4, 0.8, 1, 1-ph); ctx.set_line_width(10); ctx.stroke()
    shade(ctx)
    big(ctx, "CHETI QAYNAYDI,", "O'RTASI SOVUQ", t, ta=0.2)

def s_turntable(ctx, t, T):
    bg(ctx, t)
    ctx.save(); cam(ctx, 1.0+0.06*t/T)
    x0, y0, s = 140, 560, 800
    rrect(ctx, x0, y0, s, s, 30); ctx.set_source_rgb(0.2, 0.22, 0.28); ctx.fill()
    # standing-wave hot/cold map
    for i in range(5):
        for j in range(5):
            hot = (i+j) % 2 == 0
            x, y = x0+80+i*160, y0+80+j*160
            rg = cairo.RadialGradient(x, y, 5, x, y, 110)
            c = (1, 0.35, 0.1) if hot else (0.2, 0.5, 1)
            pul = 0.55+0.25*math.sin(t*4+i+j)
            rg.add_color_stop_rgba(0, *c, pul); rg.add_color_stop_rgba(1, *c, 0)
            ctx.set_source(rg); ctx.arc(x, y, 110, 0, 2*math.pi); ctx.fill()
    # rotating plate
    cx, cy = x0+s/2, y0+s/2; ang = t*1.3
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(ang)
    ctx.arc(0, 0, 300, 0, 2*math.pi); ctx.set_source_rgba(0.85, 0.92, 1, 0.35); ctx.fill_preserve()
    ctx.set_source_rgba(1, 1, 1, 0.8); ctx.set_line_width(6); ctx.stroke()
    for k in range(3):
        ctx.arc(0, 0, 250, k*2.09, k*2.09+0.8); ctx.set_source_rgba(1, 0.84, 0, 0.9); ctx.set_line_width(12); ctx.stroke()
    ctx.arc(150, 0, 60, 0, 2*math.pi); ctx.set_source_rgb(0.98, 0.98, 1); ctx.fill()
    ctx.restore()
    ctx.restore()
    shade(ctx)
    if t < T-2.6: big(ctx, "ISSIQ VA SOVUQ", "NUQTALAR", t, ta=0.2)
    else: big(ctx, "SIZ BILARMIDINGIZ?", "IZOHDA YOZING!", t, ta=T-2.6)

SC = [s_hook, s_magnetron, s_molecules, s_depth, s_plate, s_turntable]

def render(i, dur, out):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(int(dur*FPS)):
        ctx.save(); ctx.set_source_rgb(0, 0, 0); ctx.paint(); SC[i](ctx, f/FPS, dur); ctx.restore(); surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    if sys.argv[1] == 'still':
        for spec in sys.argv[2:]:
            i, t, T = spec.split(':'); surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf); SC[int(i)](ctx, float(t), float(T)); surf.write_to_png(f'still{i}_{t}.png')
    else:
        d = json.loads(sys.argv[2])
        for i in [int(a) for a in sys.argv[3:]]: render(i, d[i], f's{i}.mp4'); print('s', i, flush=True)
