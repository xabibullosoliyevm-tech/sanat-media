segs=[(0.05,4.36,"Dunyodagi har o'nta futbol to'pidan yettitasi bitta shaharda yasaladi!"),
(4.76,5.48,"Qaysi shaharda?"),(5.75,6.64,"Oxirigacha ko'ring!"),
(7.0,8.67,"To'pning ichida rezina kamera bor."),(8.98,11.97,"U butil yoki lateksdan qilinadi va havoni ushlab turadi."),
(12.35,13.92,"Ustki qismi sun'iy charmdan."),(14.16,18.64,"Bir necha qatlam bir-biriga yopishtiriladi, ustidan esa suv o'tkazmaydigan qoplama suriladi."),
(19.11,20.49,"Keyin u bo'laklarga kesiladi."),(20.67,26.18,"Klassik to'pda 20 ta olti burchak va 12 ta besh burchak, jami 32 bo'lak!"),
(26.48,31.25,"Oddiy to'plar qo'lda tikiladi. Bir usta 8 soatda o'rtacha atigi 2 ta to'p tikadi."),
(31.70,35.61,"Jahon chempionati to'plari esa tikilmaydi, bo'laklar issiqlik bilan yopishtiriladi."),
(35.88,42.34,"Tayyor to'pning aylanasi 68–70 santimetr, og'irligi 410–450 gramm bo'lishi shart."),
(42.72,43.52,"Javob esa:"),(43.81,45.70,"Pokistonning Sialkot shahri!"),
(46.04,49.95,"2026-yilgi Jahon chempionati to'pi ham aynan o'sha yerda yasalgan."),
(50.36,52.69,"Keyingi qaysi narsa qanday yasalishini ko'rmoqchisiz?"),(52.95,53.7,"Izohda yozing!")]
def ts(t): return f"0:{int(t//60):02d}:{t%60:05.2f}"
head="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: K,Poppins,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,6,2,8,60,60,290,1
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
