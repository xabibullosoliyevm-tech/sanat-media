#!/usr/bin/env python3
"""Original 2D cartoon scenes of al-Biruni, drawn in code (SVG -> rsvg-convert -> ffmpeg).
Usage: python3 cartoon_beruniy.py OUT_DIR   -> s1.mp4 ... s6.mp4 (1080x1920, 30 fps, 5 s each, silent)"""
import math, os, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
W, H, FPS, SEC = 1080, 1920, 30, 5
N = FPS * SEC
random.seed(7)
STARS = [(random.uniform(0, W), random.uniform(0, 1100), random.uniform(2, 6), random.uniform(0, 6.28)) for _ in range(90)]

def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)

def sky(top, bot, t, star_alpha=1.0):
    s = [f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
         f'<stop offset="1" stop-color="{bot}"/></linearGradient>'
         '<radialGradient id="glow"><stop offset="0" stop-color="#ffe9a8" stop-opacity="0.9"/>'
         '<stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></radialGradient></defs>',
         f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']
    for x, y, r, ph in STARS:
        a = star_alpha * (0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * 3 + ph)))
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#ffd86b" opacity="{a:.2f}"/>')
    return "".join(s)

def frame_border():
    return (f'<rect x="22" y="22" width="{W-44}" height="{H-44}" rx="30" fill="none" stroke="#d9a93a" stroke-width="10"/>'
            f'<rect x="44" y="44" width="{W-88}" height="{H-88}" rx="22" fill="none" stroke="#d9a93a" stroke-width="3" opacity="0.7"/>')

def astrolabe(cx, cy, r, rot):
    g = [f'<g transform="translate({cx},{cy})">',
         f'<circle r="{r+18}" fill="url(#glow)"/>',
         f'<circle r="{r}" fill="#c9922c" stroke="#ffe08a" stroke-width="6"/>',
         f'<circle r="{r*0.78}" fill="#1c3f7d" stroke="#ffe08a" stroke-width="3"/>',
         f'<g transform="rotate({rot})">']
    for k in range(6):
        g.append(f'<line x1="0" y1="0" x2="{r*0.75*math.cos(k*math.pi/3):.1f}" y2="{r*0.75*math.sin(k*math.pi/3):.1f}" '
                 f'stroke="#ffe08a" stroke-width="3"/>')
    g.append(f'<circle cx="{r*0.25}" cy="0" r="{r*0.42}" fill="none" stroke="#ffe08a" stroke-width="3"/></g>')
    g.append(f'<rect x="-8" y="{-r-34}" width="16" height="22" rx="5" fill="#ffe08a"/>'
             f'<circle cy="{-r-40}" r="12" fill="none" stroke="#ffe08a" stroke-width="5"/></g>')
    return "".join(g)

def character(cx, cy, s, t, arm=20, look=0, blink=False, mouth="smile", astro=True, astro_rot=0):
    """cx,cy = feet centre; s = scale (1 => ~900 px tall)."""
    eye_h = 4 if blink else 30
    mouth_d = {"smile": "M-38,10 Q0,48 38,10", "open": "M-30,8 Q0,60 30,8 Z", "wow": "M-14,14 a16,20 0 1,0 28,0 a16,20 0 1,0 -28,0"}[mouth]
    bob = 6 * math.sin(t * 2.2)
    hx, hy = 0, -700 + bob
    ax, ay = 150, -470 + bob  # shoulder
    a = math.radians(-arm)
    hand = (ax + 190 * math.cos(a), ay + 190 * math.sin(a))
    g = [f'<g transform="translate({cx},{cy}) scale({s})">',
         '<ellipse cx="0" cy="0" rx="230" ry="28" fill="#000" opacity="0.25"/>',
         # robe
         f'<path d="M-170,{-520+bob} Q-260,-200 -240,0 L240,0 Q260,-200 170,{-520+bob} Q0,{-580+bob} -170,{-520+bob} Z" fill="#1f4e9c" stroke="#0e2a5c" stroke-width="8"/>',
         f'<path d="M0,{-560+bob} L0,0" stroke="#d9a93a" stroke-width="16"/>',
         '<path d="M-240,-10 L240,-10" stroke="#d9a93a" stroke-width="20"/>',
         f'<path d="M-160,{-300+bob} L160,{-300+bob}" stroke="#d9a93a" stroke-width="14" opacity="0.9"/>',
         # left arm (static)
         f'<path d="M-150,{-470+bob} Q-230,-330 -190,{-230+bob}" stroke="#1f4e9c" stroke-width="70" stroke-linecap="round" fill="none"/>',
         f'<circle cx="-190" cy="{-225+bob}" r="34" fill="#e8b98a"/>',
         # neck + head
         f'<rect x="-40" y="{hy+80}" width="80" height="70" fill="#d9a276"/>',
         f'<circle cx="{hx}" cy="{hy}" r="135" fill="#e8b98a" stroke="#b9845a" stroke-width="5"/>',
         f'<circle cx="-138" cy="{hy+10}" r="26" fill="#e0a97c"/><circle cx="138" cy="{hy+10}" r="26" fill="#e0a97c"/>',
         # beard
         f'<path d="M-120,{hy+20} Q-120,{hy+175} 0,{hy+195} Q120,{hy+175} 120,{hy+20} Q90,{hy+90} 0,{hy+95} Q-90,{hy+90} -120,{hy+20} Z" fill="#3b2a1e"/>',
         f'<path d="M-55,{hy+52} Q0,{hy+35} 55,{hy+52}" stroke="#3b2a1e" stroke-width="16" fill="none" stroke-linecap="round"/>',
         # mouth
         f'<g transform="translate(0,{hy+60})"><path d="{mouth_d}" fill="#7a2e2e" stroke="#5a1e1e" stroke-width="6" stroke-linecap="round"/></g>',
         # eyes
         f'<ellipse cx="-50" cy="{hy-10}" rx="28" ry="{eye_h}" fill="#fff"/><ellipse cx="50" cy="{hy-10}" rx="28" ry="{eye_h}" fill="#fff"/>']
    if not blink:
        g.append(f'<circle cx="{-50+look}" cy="{hy-5}" r="15" fill="#2a1a10"/><circle cx="{50+look}" cy="{hy-5}" r="15" fill="#2a1a10"/>'
                 f'<circle cx="{-44+look}" cy="{hy-11}" r="5" fill="#fff"/><circle cx="{56+look}" cy="{hy-11}" r="5" fill="#fff"/>')
    g += [f'<path d="M-82,{hy-52} Q-50,{hy-68} -20,{hy-52}" stroke="#3b2a1e" stroke-width="10" fill="none" stroke-linecap="round"/>',
          f'<path d="M20,{hy-52} Q50,{hy-68} 82,{hy-52}" stroke="#3b2a1e" stroke-width="10" fill="none" stroke-linecap="round"/>',
          f'<path d="M-8,{hy-5} Q-18,{hy+30} 4,{hy+32}" stroke="#b9845a" stroke-width="6" fill="none"/>',
          # turban
          f'<ellipse cx="0" cy="{hy-120}" rx="160" ry="95" fill="#f5f1e6" stroke="#cfc6b0" stroke-width="6"/>',
          f'<path d="M-150,{hy-100} Q0,{hy-170} 150,{hy-100}" stroke="#cfc6b0" stroke-width="6" fill="none"/>',
          f'<path d="M-140,{hy-140} Q0,{hy-200} 140,{hy-140}" stroke="#cfc6b0" stroke-width="6" fill="none"/>',
          f'<circle cx="0" cy="{hy-100}" r="16" fill="#2f6fd6" stroke="#d9a93a" stroke-width="5"/>',
          # right arm (animated)
          f'<line x1="{ax}" y1="{ay}" x2="{hand[0]:.1f}" y2="{hand[1]:.1f}" stroke="#1f4e9c" stroke-width="70" stroke-linecap="round"/>',
          f'<circle cx="{hand[0]:.1f}" cy="{hand[1]:.1f}" r="34" fill="#e8b98a"/>']
    if astro:
        g.append(astrolabe(hand[0], hand[1] - 95, 80, astro_rot))
    g.append('</g>')
    return "".join(g), (cx + s * hand[0], cy + s * (hand[1] - 95))

def mountain(color="#2b2350", peak_y=1300):
    return (f'<path d="M-50,{H} L-50,{peak_y+250} L300,{peak_y+40} L540,{peak_y} L800,{peak_y+60} L1130,{peak_y+260} L1130,{H} Z" fill="{color}"/>'
            f'<path d="M420,{peak_y+60} L540,{peak_y} L660,{peak_y+70}" stroke="#ffffff" stroke-opacity="0.25" stroke-width="10" fill="none"/>')

def city(y=1500, scale=1.0):
    p = [f'<g transform="translate(540,{y}) scale({scale}) translate(-540,0)">', f'<rect x="-200" y="120" width="1480" height="600" fill="#140f2e"/>']
    for x, w, h, dome in [(60, 140, 260, True), (220, 110, 180, False), (360, 200, 340, True), (580, 120, 210, False),
                          (720, 170, 300, True), (900, 120, 200, False)]:
        p.append(f'<rect x="{x}" y="{120-h}" width="{w}" height="{h}" fill="#1d1640"/>')
        if dome:
            p.append(f'<ellipse cx="{x+w/2}" cy="{120-h}" rx="{w/2}" ry="{w/2.2}" fill="#2a5db0"/>')
        for k in range(2):
            p.append(f'<rect x="{x+w*0.25+k*w*0.3}" y="{120-h+h*0.35}" width="{w*0.15}" height="{h*0.2}" rx="8" fill="#ffd86b" opacity="0.8"/>')
    p.append('<rect x="490" y="-420" width="60" height="540" fill="#1d1640"/><ellipse cx="520" cy="-420" rx="40" ry="30" fill="#2a5db0"/></g>')
    return "".join(p)

def earth(cx, cy, r, t, alpha=1.0):
    rot = (t * 40) % 360
    s = [f'<g opacity="{alpha:.2f}"><circle cx="{cx}" cy="{cy}" r="{r+40}" fill="url(#glow)" opacity="0.6"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#2f6fd6" stroke="#ffe08a" stroke-width="6"/>',
         f'<clipPath id="ec"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath><g clip-path="url(#ec)">']
    for k in range(4):
        x = cx - r + ((k * r * 0.7 + t * 90) % (2.8 * r)) - 0.4 * r
        s.append(f'<ellipse cx="{x:.0f}" cy="{cy - r*0.3 + k*r*0.25:.0f}" rx="{r*0.32:.0f}" ry="{r*0.2:.0f}" fill="#4caf6a"/>')
    for k in range(-2, 3):
        s.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{abs(r*math.cos(math.radians(rot + k*36))):.0f}" ry="{r}" fill="none" stroke="#ffe08a" stroke-opacity="0.45" stroke-width="2"/>')
    s.append(f'<line x1="{cx-r}" y1="{cy}" x2="{cx+r}" y2="{cy}" stroke="#ffe08a" stroke-opacity="0.5" stroke-width="2"/></g></g>')
    return "".join(s)

def scene(n, i):
    t = i / FPS; p = i / N
    blink = (i % 75) in (0, 1, 2)
    body = []
    if n == 1:  # mountain sunrise
        body.append(sky("#1a1446", "#f08a4b", t, 0.6))
        sun_y = 1330 - 160 * ease(p)
        body.append(f'<circle cx="540" cy="{sun_y:.0f}" r="260" fill="url(#glow)"/><circle cx="540" cy="{sun_y:.0f}" r="120" fill="#ffd27a"/>')
        body.append(mountain())
        z = 0.92 + 0.08 * p
        c, _ = character(540, 1330, 0.62 * z, t, arm=10, look=12, blink=blink, astro_rot=t * 30)
        body.append(c)
    elif n == 2:  # wave hello
        body.append(sky("#0b1033", "#2a2470", t))
        body.append(f'<circle cx="540" cy="1000" r="520" fill="url(#glow)" opacity="0.35"/>')
        wave = 60 + 35 * math.sin(t * 9)
        c, _ = character(540, 1700, 0.95, t, arm=wave, blink=(i > 95 and i < 104), mouth="open", astro=False)
        body.append(c)
        for k in range(10):
            ang = t * 1.5 + k * 0.63
            body.append(f'<circle cx="{540+420*math.cos(ang):.0f}" cy="{900+300*math.sin(ang):.0f}" r="9" fill="#ffd86b"/>')
    elif n == 3:  # measuring the horizon
        body.append(sky("#10184a", "#e07a4a", t, 0.5))
        body.append(f'<rect x="0" y="1180" width="{W}" height="6" fill="#ffe08a" opacity="0.8"/>')
        body.append(f'<path d="M0,1186 L{W},1186 L{W},{H} L0,{H} Z" fill="#3a2a5c"/>')
        body.append(mountain("#241c48", 1380))
        c, (hx, hy) = character(380, 1420, 0.55, t, arm=25, look=20, blink=blink, astro_rot=t * 50)
        body.append(c)
        L = ease(min(1, p * 1.6))
        tx, ty = hx + (1040 - hx) * L, hy + (1183 - hy) * L
        body.append(f'<line x1="{hx:.0f}" y1="{hy:.0f}" x2="{tx:.0f}" y2="{ty:.0f}" stroke="#ffe08a" stroke-width="7" stroke-dasharray="22 14"/>')
        body.append(f'<line x1="{hx:.0f}" y1="{hy:.0f}" x2="{hx+700*L:.0f}" y2="{hy:.0f}" stroke="#ffffff" stroke-opacity="0.6" stroke-width="4"/>')
        if p > 0.55:
            a = ease((p - 0.55) / 0.3)
            body.append(f'<path d="M{hx+170},{hy} A170,170 0 0,1 {hx+166},{hy+34}" stroke="#ffd86b" stroke-width="8" fill="none" opacity="{a:.2f}"/>')
    elif n == 4:  # earth hologram + number
        body.append(sky("#070b26", "#141a4a", t))
        body.append(earth(540, 720, 300, t))
        cnt = int(6340 * ease(min(1, p * 1.4)))
        body.append(f'<text x="540" y="1150" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="120" fill="#ffd86b" stroke="#000" stroke-width="4">~{cnt:,} km</text>'.replace(",", " "))
        body.append(f'<line x1="540" y1="720" x2="840" y2="720" stroke="#ffd86b" stroke-width="8"/><circle cx="540" cy="720" r="12" fill="#ffd86b"/>')
        c, _ = character(820, 1900, 0.5, t, arm=40, look=-18, blink=blink, mouth="wow", astro_rot=t * 40)
        body.append(c)
    elif n == 5:  # 500 years later
        body.append(sky("#1b1230", "#3d2a55", t, 0.4))
        yrs = int(1000 + 600 * ease(p))
        body.append(f'<text x="540" y="430" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="150" fill="#ffd86b" stroke="#000" stroke-width="5">{yrs}</text>')
        body.append(f'<rect x="140" y="560" width="800" height="16" rx="8" fill="#ffffff" opacity="0.2"/><rect x="140" y="560" width="{800*ease(p):.0f}" height="16" rx="8" fill="#ffd86b"/>')
        # scroll
        sw = 200 + 420 * ease(min(1, p * 2))
        body.append(f'<rect x="{540-sw/2:.0f}" y="760" width="{sw:.0f}" height="460" fill="#f3e2b8" stroke="#b8925a" stroke-width="6"/>'
                    f'<rect x="{540-sw/2-30:.0f}" y="740" width="40" height="500" rx="20" fill="#9a6b3a"/>'
                    f'<rect x="{540+sw/2-10:.0f}" y="740" width="40" height="500" rx="20" fill="#9a6b3a"/>')
        if p > 0.35:
            body.append(earth(540, 990, 140, t, ease((p - 0.35) / 0.3)))
        c, _ = character(540, 1900, 0.42, t, arm=15, blink=blink, astro_rot=t * 30)
        body.append(c)
    elif n == 6:  # Khwarezm city, pull back
        body.append(sky("#0a0d2e", "#2b2470", t))
        body.append(f'<circle cx="830" cy="330" r="150" fill="url(#glow)"/><circle cx="830" cy="330" r="85" fill="#fff4cf"/><circle cx="865" cy="305" r="80" fill="#2b2470" opacity="0.0"/>')
        z = 1.15 - 0.2 * ease(p)
        body.append(city(1450, z))
        c, _ = character(540, 1780, 0.62 * z, t, arm=55, blink=blink, astro_rot=t * 35)
        body.append(c)
    body.append(frame_border())
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{"".join(body)}</svg>'

def render(n):
    d = tempfile.mkdtemp()
    def one(i):
        sv = os.path.join(d, f"{i:04d}.svg"); open(sv, "w").write(scene(n, i))
        subprocess.run(["rsvg-convert", "-o", os.path.join(d, f"{i:04d}.png"), sv], check=True)
    with ThreadPoolExecutor(4) as ex: list(ex.map(one, range(N)))
    out = os.path.join(OUT, f"s{n}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(d, "%04d.png"),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], check=True)
    subprocess.run(["rm", "-rf", d]); print(out, flush=True)

if __name__ == "__main__":
    which = [int(x) for x in sys.argv[2:]] or range(1, 7)
    for n in which: render(n)
