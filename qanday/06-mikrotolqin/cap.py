segs=[(0.0,4.3,"Mikroto'lqinli pech ovqatni ichidan isitmaydi! Siz ham noto'g'ri o'ylaysiz."),
(4.68,6.38,"Ichida magnetron degan lampa bor."),
(6.66,10.66,"U soniyasiga qariyb ikki yarim milliard marta tebranadigan to'lqin chiqaradi."),
(11.06,13.36,"To'lqin ovqatdagi suv molekulalarini silkitadi,"),
(13.6,15.26,"ular bir-biriga ishqalanib qiziydi."),
(15.64,18.76,"Lekin to'lqin atigi ikki-uch santimetr chuqurlikkacha kiradi."),
(19.1,21.74,"O'rtasi esa tashqi qavatdan asta-sekin isiydi."),
(22.04,25.3,"Shuning uchun chetlari qaynaydi, o'rtasi sovuq qoladi."),
(25.68,27.52,"Aylanuvchi tarelka ham shuning uchun kerak:"),
(27.9,29.92,"pech ichida issiq va sovuq nuqtalar bor."),
(30.26,31.18,"Siz buni bilarmidingiz?"),(31.46,32.14,"Izohda yozing!")]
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
