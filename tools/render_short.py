#!/usr/bin/env python3
"""Render a 1080x1920 text-card Short from one portrait image.
Usage: python3 render_short.py IMAGE SPEC.json OUT.mp4
SPEC = {"duration": 20, "cards": [[start, end, "gold|white|red|green", ["Big line 1","Big line 2"], ["small Uzbek line", ...]], ...]}
Big lines: English (<= ~26 chars each, max 3). Small lines: Uzbek (<= ~40 chars each).
Music: synthesized ambient pad (no copyright)."""
import json, sys, os, subprocess, tempfile
img, spec_path, out = sys.argv[1:4]
spec = json.load(open(spec_path)); d = spec["duration"]
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; G = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
tmp = tempfile.mkdtemp(); parts = []; n = 0
def dt(text, a, b, font, size, y, col, bw):
    global n; n += 1; p = os.path.join(tmp, f"L{n}.txt"); open(p, "w").write(text)
    return (f"drawtext=fontfile={font}:textfile={p}:fontsize={size}:fontcolor={col}:x=(w-text_w)/2:y={y}"
            f":enable='between(t,{a},{b})':alpha='if(lt(t,{a}+0.3),(t-{a})/0.3,1)':borderw={bw}:bordercolor=black@0.8")
cols = {"gold": "0xFFD86B", "white": "white", "red": "0xFF7A6B", "green": "0x8FE3A0"}
for a, b, c, big, small in spec["cards"]:
    for i, t in enumerate(big): parts.append(dt(t, a, b, F, 58, 1480 + 75 * i, cols[c], 4))
    for i, t in enumerate(small): parts.append(dt(t, a, b, G, 40, 1680 + max(0, len(big) - 2) * 80 + 55 * i, "0xF2E3B3", 3))
vf = (f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:5,eq=brightness=-0.25[bg];"
      f"[1:v]scale=4000:-1,zoompan=z='min(1+0.00025*on,1.13)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={d*30}:s=1000x1241:fps=30[fg];"
      f"[bg][fg]overlay=40:150,drawbox=x=0:y=1420:w=1080:h=500:color=black@0.55:t=fill,{','.join(parts)},"
      f"fade=t=in:st=0:d=0.4,fade=t=out:st={d-0.5}:d=0.5,format=yuv420p[v]")
af = (f"aevalsrc='0.06*sin(2*PI*110*t)+0.05*sin(2*PI*164.8*t)+0.04*sin(2*PI*220*t)*(0.6+0.4*sin(2*PI*0.25*t))"
      f"+0.03*sin(2*PI*329.6*t)*(0.5+0.5*sin(2*PI*0.5*t))':s=44100:d={d},afade=t=in:d=1.5,afade=t=out:st={d-2}:d=2,lowpass=f=2000[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(d), "-i", img, "-loop", "1", "-t", str(d), "-i", img,
                "-filter_complex", vf + ";" + af, "-map", "[v]", "-map", "[a]", "-t", str(d), "-r", "30",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], check=True)
print(out)
