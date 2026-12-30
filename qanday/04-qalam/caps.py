import sys
sys.argv=[0]
exec(open('../engine/caps.py').read().split('def ts')[0].replace('segs=','_old=',1)) if False else None
segs=[(0.0,1.64,"Qalam ichida qo'rg'oshin yo'q!"),(2.05,5.61,"Yiliga ikki milliarddan ortiq qalam yasaydigan kompaniya qaysi?"),
(6.05,6.7,"Oxirigacha ko'ring!"),(7.24,10.61,"Avval grafit kukuni loy va suv bilan aralashtiriladi."),
(10.93,14.96,"Massa ingichka sterjenlarga siqiladi va o'choqda pishiriladi."),(15.33,18.85,"Grafit qancha ko'p bo'lsa, qalam shuncha yumshoq va qora."),
(19.69,22.41,"Keyin kedr taxtachasiga sakkizta ariqcha kesiladi."),(22.94,26.67,"Sterjenlar ariqchalarga qo'yiladi, ustidan ikkinchi taxta yopishtiriladi."),
(27.21,29.68,"Mashina bu sendvichni sakkizta qalamga bo'ladi."),(30.2,32.53,"So'ng bir necha qavat bo'yoq va o'chirg'ich."),
(32.88,35.98,"Bitta qalam ellik olti kilometrlik chiziq chiza oladi!"),(36.55,37.04,"Javob:"),(37.28,39.7,"Germaniyaning Faber-Castell kompaniyasi!"),
(40.3,41.25,"Keyingi qaysi narsa?"),(41.73,42.24,"Izohda yozing!")]
src=open('../engine/caps.py').read()
src=src[src.index('def ts'):]
exec(src)
