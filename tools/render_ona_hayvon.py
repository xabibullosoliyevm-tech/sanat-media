import re, json, subprocess, math, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
D = '/home/claude/work/burgut/'
FONT = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
TEXT = open(D + 'script.txt', encoding='utf-8').read().strip()
DUR_VOICE = 50.33
TOTAL = 51.8

# ---------- word timings ----------
sil = []
out = subprocess.run(['ffmpeg', '-hide_banner', '-i', D + 'voice.wav', '-af', 'silencedetect=noise=-38dB:d=0.12', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
starts = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', out)]
ends = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', out)]
sil = list(zip(starts, ends))
# speech intervals
speech = []
t = 0.0
first_speech = 0.05
for s, e in sil:
    if s > t + 0.02:
        speech.append((max(t, first_speech), s))
    t = e
if t < DUR_VOICE - 0.1:
    speech.append((t, DUR_VOICE - 0.05))
speech_total = sum(e - s for s, e in speech)

def speech_time(frac):
    target = frac * speech_total
    acc = 0
    for s, e in speech:
        if acc + (e - s) >= target:
            return s + (target - acc)
        acc += e - s
    return speech[-1][1]

words = TEXT.replace('—', ' ').split()
def weight(w):
    core = re.sub(r"[^A-Za-z'ʻ’-]", '', w)
    v = len(re.findall(r'[aeiouAEIOU]', core))
    pw = 0.0
    if re.search(r'[.!?]$', w): pw = 1.0
    elif re.search(r'[,]$', w): pw = 0.5
    return max(v, 1) + 0.15 * len(core) * 0.2, pw
ws = [weight(w)[0] for w in words]
# anchors: sentence-end word -> long silence
long_sil = [(a, b) for a, b in sil if b - a >= 0.25]
ends_idx = [i for i, w in enumerate(words) if re.search(r'[.!?]$', w)]
ANCH = {"tug'iladi?": (3.939, 4.552), "shohi!": (6.698, 7.060), "qiladi?": (9.872, 10.488), "quradi.": (16.037, 16.702), "ishlatadi.": (20.117, 20.847), "yotadi.": (25.344, 25.800), "beradi!": (27.716, 28.144), "chiqadi.": (33.095, 33.483), "boqadi.": (36.228, 36.757), "uchadi.": (40.569, 41.208), "taqiqlangan.": (46.066, 46.462), "bo'lsin?": (48.945, 49.366)}
anchors = [(-1, 0.0, speech[0][0])]
for i in ends_idx:
    if words[i] in ANCH: anchors.append((i, ANCH[words[i]][0], ANCH[words[i]][1]))
anchors.append((len(words) - 1, DUR_VOICE - 0.05, DUR_VOICE))
def sp_range(t0, t1):
    return [(max(s, t0), min(e, t1)) for s, e in speech if min(e, t1) > max(s, t0)]
timed = []
for (ia, _, ta), (ib, tb, _) in zip(anchors[:-1], anchors[1:]):
    seg = sp_range(ta, tb); stot = sum(e - s for s, e in seg)
    def stime(x):
        acc = 0
        for s, e in seg:
            if acc + (e - s) >= x - 1e-9: return s + (x - acc)
            acc += e - s
        return seg[-1][1]
    idx = list(range(ia + 1, ib + 1)); tw = sum(ws[i] for i in idx); acc = 0
    for i in idx:
        st = stime(acc / tw * stot); acc += ws[i]; en = stime(acc / tw * stot)
        timed.append((words[i], st, en))
json.dump(timed, open(D + 'timed.json', 'w'), ensure_ascii=False, indent=0)

# sentence -> scene starts
sent_starts = [timed[0][1]]
for i, (w, s, e) in enumerate(timed[:-1]):
    if re.search(r'[.!?]$', w):
        sent_starts.append(timed[i + 1][1])
# sentence index (0-based) where each scene starts
scene_sent = [0, 3, 5, 7, 8, 9, 10]
scene_t = [0.0] + [sent_starts[i] - 0.15 for i in scene_sent[1:]] + [TOTAL]
print('scenes', [round(x, 2) for x in scene_t])

# ---------- ASS karaoke ----------
def ts(x):
    h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
    return f'{h}:{m:02d}:{s:05.2f}'
ass = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
       "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: K,Poppins,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,6,3,2,60,60,330,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
# chunks of 3 words, never across sentence end
chunks = []; cur = []
for item in timed:
    cur.append(item)
    if len(cur) == 3 or re.search(r'[.!?]$', item[0]):
        chunks.append(cur); cur = []
if cur: chunks.append(cur)
for ci, ch in enumerate(chunks):
    cs = ch[0][1]; ce = ch[-1][2] + 0.15
    if ci + 1 < len(chunks): ce = min(ce, chunks[ci + 1][0][1])
    for wi, (w, s, e) in enumerate(ch):
        we = ch[wi + 1][1] if wi + 1 < len(ch) else ce
        parts = []
        for wj, (w2, _, _) in enumerate(ch):
            if wj == wi: parts.append('{\\c&H00D7FF&}' + w2 + '{\\c&HFFFFFF&}')
            else: parts.append(w2)
        ass.append(f"Dialogue: 0,{ts(s if wi else cs)},{ts(we)},K,,0,0,0,,{' '.join(parts)}")
open(D + 'subs.ass', 'w', encoding='utf-8').write('\n'.join(ass) + '\n')

# ---------- overlay (title, badge, watermark) ----------
ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
dr = ImageDraw.Draw(ov)
badge = "O'ZBEKISTON HAYVONLARI · 5-QISM"
bf = ImageFont.truetype(FONT, 34)
bw = dr.textlength(badge, font=bf)
bx0 = (W - bw) / 2 - 30; by0 = 70
dr.rounded_rectangle([bx0, by0, bx0 + bw + 60, by0 + 62], radius=31, fill=(30, 120, 230, 235))
dr.text((W / 2, by0 + 31), badge, font=bf, fill='white', anchor='mm')
title = "ONA BURGUT"
size = 104
while True:
    tf = ImageFont.truetype(FONT, size)
    if dr.textlength(title, font=tf) < W - 90: break
    size -= 2
dr.text((W / 2, 225), title, font=tf, fill=(255, 214, 0), anchor='mm', stroke_width=9, stroke_fill=(40, 25, 0))
wf = ImageFont.truetype(FONT, 30)
dr.text((W - 50, H - 70), "AI yordamida yaratilgan", font=wf, fill=(255, 255, 255, 230), anchor='rm', stroke_width=3, stroke_fill=(0, 0, 0, 160))
ova = np.array(ov).astype(np.float32)
ov_rgb = ova[:, :, :3][:, :, ::-1]; ov_a = ova[:, :, 3:4] / 255.0

# ---------- frames ----------
imgs = [cv2.imread(D + f'img/s{i}.png', cv2.IMREAD_COLOR) for i in range(1, 8)]
imgs = [cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4) for im in imgs]
moves = [  # (z0, z1, dx0, dx1, dy0, dy1) offsets in fraction of free space
    (1.13, 1.24, 0, 0, 0, 0),
    (1.24, 1.13, -0.5, 0.5, 0, 0),
    (1.13, 1.25, 0, 0.3, 0.2, 0),
    (1.22, 1.13, 0, 0, -0.4, 0.3),
    (1.13, 1.24, 0.4, -0.3, 0, 0),
    (1.14, 1.25, 0, 0, 0, -0.3),
    (1.13, 1.26, 0, 0, 0.1, 0),
]
def kb(img, p, mv):
    z0, z1, dx0, dx1, dy0, dy1 = mv
    e = 0.5 - 0.5 * math.cos(math.pi * p)
    z = z0 + (z1 - z0) * e
    dx = dx0 + (dx1 - dx0) * e; dy = dy0 + (dy1 - dy0) * e
    cw, chh = W / z, H / z
    cx = W / 2 + dx * (W - cw) / 2; cy = H / 2 + dy * (H - chh) / 2
    M = np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

rng = np.random.default_rng(7)
NP = 70
px = rng.uniform(0, W, NP); py = rng.uniform(0, H, NP)
pr = rng.uniform(2, 6, NP); pv = rng.uniform(15, 45, NP); ph = rng.uniform(0, 6.28, NP)

nfr = int(TOTAL * FPS)
proc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', D + 'video_noaudio.mp4'], stdin=subprocess.PIPE)
XF = 0.45
for f in range(nfr):
    t = f / FPS
    k = max(i for i in range(7) if scene_t[i] <= t)
    s0, s1 = scene_t[k], scene_t[k + 1]
    fr = kb(imgs[k], (t - s0) / (s1 - s0 + XF), moves[k]).astype(np.float32)
    if k > 0 and t - s0 < XF:
        pk0, pk1 = scene_t[k - 1], scene_t[k]
        prev = kb(imgs[k - 1], (t - pk0) / (pk1 - pk0 + XF), moves[k - 1]).astype(np.float32)
        a = (t - s0) / XF
        fr = prev * (1 - a) + fr * a
    # particles (warm floating pollen/sparkles)
    lay = np.zeros((H, W), np.float32)
    yy = (py - pv * t) % H
    xx = (px + 20 * np.sin(t * 0.8 + ph)) % W
    for i in range(NP):
        cv2.circle(lay, (int(xx[i]), int(yy[i])), int(pr[i]), 0.55 + 0.45 * math.sin(t * 2 + ph[i]), -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 2.2)[:, :, None]
    fr = fr + lay * np.array([170, 235, 255], np.float32)
    # fade in/out
    g = min(1, t / 0.4, (TOTAL - t) / 0.6)
    fr = fr * g
    fr = fr * (1 - ov_a) + ov_rgb * ov_a
    proc.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
proc.stdin.close(); proc.wait()

# ---------- music (synth marimba) ----------
SR = 44100
n = int(TOTAL * SR)
mus = np.zeros(n, np.float32)
bpm = 112; beat = 60 / bpm
def note(freq, t0, dur=0.6, amp=0.5):
    i0 = int(t0 * SR); L = int(dur * SR)
    if i0 >= n: return
    L = min(L, n - i0)
    tt = np.arange(L) / SR
    env = np.exp(-tt * 7) * (1 - np.exp(-tt * 400))
    s = np.sin(2 * np.pi * freq * tt) + 0.35 * np.sin(2 * np.pi * freq * 4 * tt) * np.exp(-tt * 20) + 0.15 * np.sin(2 * np.pi * freq * 10 * tt) * np.exp(-tt * 40)
    mus[i0:i0 + L] += amp * env * s
def hz(m): return 440 * 2 ** ((m - 69) / 12)
prog = [(60, [60, 64, 67]), (67, [55, 59, 62]), (69, [57, 60, 64]), (65, [53, 57, 60])]  # C G Am F
mel = [[72, 76, 79, 76, 74, 76, 72, 67], [71, 74, 79, 74, 71, 74, 67, 71], [72, 76, 81, 76, 72, 76, 69, 72], [72, 77, 81, 77, 74, 72, 69, 67]]
bar = 0; t0 = 0.0
while t0 < TOTAL:
    root, ch = prog[bar % 4]
    note(hz(root - 24), t0, 1.2, 0.55); note(hz(root - 24), t0 + 2 * beat, 1.2, 0.45)
    for j in range(4):
        for c in ch: note(hz(c), t0 + j * beat + beat / 2, 0.4, 0.12)
    for j, m in enumerate(mel[bar % 4]):
        if bar % 2 == 1 and j in (3, 7): continue
        note(hz(m), t0 + j * beat / 2, 0.5, 0.32)
    t0 += 4 * beat; bar += 1
mus /= np.abs(mus).max()
fade = np.ones(n, np.float32); fl = int(1.5 * SR); fade[-fl:] = np.linspace(1, 0, fl)
mus *= fade
with wave.open(D + 'music.wav', 'wb') as wf_:
    wf_.setnchannels(1); wf_.setsampwidth(2); wf_.setframerate(SR)
    wf_.writeframes((mus * 0.9 * 32767).astype(np.int16).tobytes())
print('done')
