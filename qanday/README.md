# qandayyasaladi.uz — "Qanday yasaladi?" seriyasi

Instagram: https://www.instagram.com/qandayyasaladi.uz/ (Chrome orqali Instagram saytidan joylanadi; Buffer'da joy yo'q)

## Engine (engine/)
- ball.py — cairo 3D (football misoli: kesik ikosaedr, painter sort, Lambert yorug'lik)
- scenes.py — 1080x1920, 30fps, Poppins; bg() navy gradient+grid, text(), pill(); har sahna funksiya s_*(ctx,t,T);
  `python3 scenes.py still i t T` (kadr tekshirish), `python3 scenes.py r '<durs json>' 0 1 ..` -> s{i}.mp4
- music.py — sintez elektron musiqa 112 bpm -> music.wav (mualliflik huquqi yo'q)
- caps.py — ASS karaoke (Poppins 74, joriy so'z sariq, tepada MarginV 290)
- Yig'ish: xfade 0.5 sahna kesimlarida, ass filtr, "AI yordamida yaratilgan" drawtext, ovoz*1.4 + musiqa*0.2 + alimiter
- Instagram uchun fayl <= 3.8 MB: `-crf 28 -maxrate 420k -bufsize 840k -b:a 80k`

## Formula (tonyshev.motion uslubi)
Hook savol (0-3s) -> 5-7 bosqich koddan chizilgan 3D/infografika -> javob oxirida -> "Keyingisi nima? Izohda yozing"
