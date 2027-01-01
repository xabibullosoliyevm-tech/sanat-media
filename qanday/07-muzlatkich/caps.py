segs=[(0.05,2.0,"Muzlatkich aslida sovuq ishlab chiqarmaydi!"),(2.37,4.87,"U ichkaridagi issiqni olib, tashqariga chiqarib tashlaydi."),
(5.25,7.99,"Ichidagi quvurlarda maxsus sovutuvchi suyuqlik aylanadi."),(8.16,11.15,"U bug'lanayotganda mahsulotlardan issiqni yutib oladi."),
(11.30,14.30,"Keyin kompressor bu bug'ni siqadi va u qiziydi."),(14.74,18.55,"Issiqlik orqa yoki yon devorlardagi quvurlardan oshxonaga chiqib ketadi."),
(18.87,21.10,"Shuning uchun muzlatkichning orqasi iliq bo'ladi."),(21.42,25.61,"Demak, eshigini ochiq qoldirsangiz, oshxona sovimaydi, aksincha isiydi!"),
(25.94,27.00,"Siz buni bilarmidingiz?"),(27.20,27.80,"Izohda yozing!")]
def ts(t): return f"0:{int(t//60):02d}:{t%60:05.2f}"
head="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: K,Poppins,70,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,6,2,8,60,60,230,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev=[]
for a,b,txt in segs:
    words=txt.split(); w=[len(x)+2 for x in words]; tot=sum(w); t=a; times=[]
    for x in w: d=(b-a)*x/tot; times.append((t,t+d)); t+=d
    chunks=[];cur=[]
    for i,x in enumerate(words):
        if cur and (len(cur)==3 or sum(len(words[j]) for j in cur)+len(x)>20): chunks.append(cur);cur=[]
        cur.append(i)
    chunks.append(cur)
    for ch in chunks:
        for i in ch:
            parts=[("{\\c&H00D7FF&\\fscx108\\fscy108}"+words[j].upper()+"{\\c&HFFFFFF&\\fscx100\\fscy100}") if j==i else words[j].upper() for j in ch]
            ev.append(f"Dialogue: 0,{ts(times[i][0])},{ts(times[i][1])},K,,0,0,0,,"+" ".join(parts))
open('cap.ass','w').write(head+"\n".join(ev)+"\n"); print(len(ev))
