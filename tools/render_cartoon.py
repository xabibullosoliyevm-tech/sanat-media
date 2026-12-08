#!/usr/bin/env python3
"""Assemble a cartoon Short from Kling scene clips + per-scene voiceover (ElevenLabs).
Usage: python3 render_cartoon.py SPEC.json OUT.mp4
SPEC = {"scenes": [{"clip": "s1.mp4", "voice": "v1.mp3", "sub": ["Uzbek line 1", "line 2"]}, ...]}
- Each scene lasts max(clip length, voice length + 0.4 s); a short clip is slowed (max 1.6x) then frozen.
- Subtitles: Uzbek, <= ~32 chars per line, max 2 lines, lower third.
- Music: synthesized ambient pad under the voice (no copyright). Output 1080x1920, 30 fps."""
import json, sys, os, subprocess, tempfile
spec_path, out = sys.argv[1:3]
base = os.path.dirname(os.path.abspath(spec_path))
spec = json.load(open(spec_path))
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
tmp = tempfile.mkdtemp()

def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())

segs = []
for i, s in enumerate(spec["scenes"]):
    clip = os.path.join(base, s["clip"]); voice = os.path.join(base, s["voice"]) if s.get("voice") else None
    cl = dur(clip); vl = dur(voice) + 0.4 if voice else 0
    d = max(cl, vl); k = min(d / cl, 1.6)
    subs = []
    for j, t in enumerate(s.get("sub", [])):
        p = os.path.join(tmp, f"s{i}_{j}.txt"); open(p, "w").write(t)
        subs.append(f"drawtext=fontfile={F}:textfile={p}:fontsize=54:fontcolor=white:x=(w-text_w)/2:"
                    f"y={1420 + 75 * j}:borderw=5:bordercolor=black@0.9:box=0")
    vf = (f"setpts={k}*PTS,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,"
          f"tpad=stop_mode=clone:stop_duration={d},trim=duration={d},setpts=PTS-STARTPTS"
          + ("," + ",".join(subs) if subs else "") + ",format=yuv420p")
    seg = os.path.join(tmp, f"seg{i}.mp4")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", clip]
    if voice:
        cmd += ["-i", voice, "-filter_complex", f"[0:v]{vf}[v];[1:a]apad,atrim=duration={d},aresample=44100,"
                f"aformat=channel_layouts=stereo[a]", "-map", "[v]", "-map", "[a]"]
    else:
        cmd += ["-f", "lavfi", "-i", f"anullsrc=r=44100:cl=stereo:d={d}", "-filter_complex", f"[0:v]{vf}[v]",
                "-map", "[v]", "-map", "1:a"]
    cmd += ["-t", str(d), "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-c:a", "aac", "-b:a", "160k", seg]
    subprocess.run(cmd, check=True); segs.append((seg, d))

lst = os.path.join(tmp, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p, _ in segs))
total = sum(d for _, d in segs)
joined = os.path.join(tmp, "joined.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined], check=True)
pad = (f"aevalsrc='0.05*sin(2*PI*110*t)+0.04*sin(2*PI*164.8*t)+0.03*sin(2*PI*220*t)*(0.6+0.4*sin(2*PI*0.25*t))"
       f"+0.02*sin(2*PI*329.6*t)*(0.5+0.5*sin(2*PI*0.5*t))':s=44100:d={total},afade=t=in:d=1.5,"
       f"afade=t=out:st={max(total - 2, 0)}:d=2,lowpass=f=2000,volume=0.6[m]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", joined, "-filter_complex",
                f"{pad};[0:a][m]amix=inputs=2:duration=first:normalize=0[a];"
                f"[0:v]fade=t=in:st=0:d=0.3,fade=t=out:st={total - 0.4}:d=0.4[v]",
                "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], check=True)
print(out, f"{total:.1f}s")
