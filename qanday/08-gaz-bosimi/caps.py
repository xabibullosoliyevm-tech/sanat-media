segs=[(0.05,3.14,"Qishda qo'shningizda gaz yonadi, sizda esa zo'rg'a."),(3.37,3.85,"Nega?"),
(4.02,7.75,"Gaz quvurda xuddi suvdek oqadi: bosim katta joydan kichik joyga."),(7.9,11.14,"Sovuq tushsa, butun mahalla bir vaqtda pechkani yoqadi."),
(11.37,15.62,"Kunlik iste'mol 46 milliondan 72 million kub metrgacha oshib ketadi."),(15.83,20.93,"Quvur boshidagi uylar gazni birinchi oladi, oxirgi uylarga esa bosim kam yetib boradi."),
(21.17,22.08,"Yana bir sabab:"),(22.30,27.21,"kimdir noqonuniy nasos qo'ysa, u gazni so'rib oladi va qo'shnilarda bosim tushib ketadi."),
(27.49,30.25,"Sizning uyingiz quvurning boshidami yoki oxiridami?"),(30.51,31.15,"Izohda yozing!")]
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
