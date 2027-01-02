# qandayyasaladi.uz — "Qanday yasaladi?" seriyasi

Instagram: https://www.instagram.com/qandayyasaladi.uz/ — Buffer kanali 6b340deaff36e1dda230741d (30-dek 2026 dan; YouTube Buffer'dan uzildi, YouTube'ga Studio orqali joylanadi)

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

## Repost (har bir yangi rolik)
1. Video GitHub'ga push → raw URL: https://raw.githubusercontent.com/xabibullosoliyevm-tech/sanat-media/media/qanday/NN-mavzu/<fayl>.mp4
2. Buffer (org 6b13be4959200caf1c0169fc): upload_asset(url) →
   - IG ai.paints.ancestors 6b13c0798541f09ecb5260ed: FAQAT STORIY (type story, shouldShareToFeed false, stickerFields.text "Yangi sahifa: @qandayyasaladi.uz"), shareNow
   - FB sahifa 6b13c8698541f09ecb52e43f: facebook.type reel, shareNow
3. YouTube: Buffer bepul rejada YouTube'ga avtomatik joylamaydi → Chrome'da youtube.com/upload (AI Paints Its Ancestors kanali), hidden file-input ga file_upload, sarlavha/tavsif JS execCommand('insertText') bilan, "Нет, это видео не для детей", Далее×3, PUBLIC, Сохранить.
4. xabibullo.soliyev.m storiysi: Instagram saytida "История" yo'q — kompyuterdan qilib bo'lmaydi; foydalanuvchiga telefondan ulashishni eslat.

## Statistika saboqlari
- 01-futbol (54 s): 1 soatda 1324 ko'rish, 940 odam, 22 layk, lekin o'rtacha ko'rish 0:08 → keyingilari 35–40 s, birinchi 2 s da kuchli harakat, kadr har 2–3 s.

## Ovozni olish (connected folder yo'q bo'lsa) — 30-dek kechqurun saboqi
- Downloads papkasi sessiyaga ulanmagan bo'lsa, .tmp faylni olib bo'lmaydi. Ishlagan yo'l: ovozsiz videoni (musiqa+karaoke) GitHub'ga push → AI Studio sahifasida JS: raw.githubusercontent'dan videoni fetch, ovoz data:audio/wav dan, AudioContext (MediaElementSource + ovoz*1.4 → DynamicsCompressor) + video.captureStream → MediaRecorder 'video/mp4;codecs=avc1.640028,mp4a.40.2' (real vaqt, ~45 s). AudioContext uchun sahifaga tugma qo'shib computer click bilan bosish kerak.
- Karaoke vaqtlari: AI Studio sahifasida RMS (-38 dB, 0.22 s pauza) bilan segmentlar JSON qilib olinadi.
- Blob'ni boshqa saytga o'tkazish: tugma bosib window.open('https://publish.buffer.com/') → yangi tabda message listener → postMessage(blob). Buffer'da Idea oynasidagi input[type=file] ga DataTransfer bilan qo'yiladi → list_ideas dan asset id → create_post.
- uploads.buffer.com PUT brauzerdan CORS sabab ishlamaydi; sandbox Buffer/HF ga chiqa olmaydi.


## Brauzerda yig'ish (Downloads ulanmagan bo'lsa) — 1-yanvar saboqi (06-mikroto-lqinli-pech)
- Ovoz: AI Studio TTS tugagach `document.querySelector('audio').src` = to'liq data:audio/wav (download tugmasi .tmp ni Downloads'ga tashlaydi — kerak emas). RMS segmentlar JS bilan.
- Rasmlar: AI Studio image chat, img data URL ni IndexedDB 'qy' (aistudio origin) ga saqla — hamma aistudio tablari o'qiy oladi.
- Sandbox: overlay.py → overlay.webm (VP9 ALFA: matn, halqa, karaoke, "AI yordamida", musiqa) → GitHub push. Brauzerda compose (canvas: rasm zoom + overlay.webm, WebAudio ovoz*1.4 + musiqa*0.18 + kompressor, MediaRecorder mp4). rec.start() ni play() DAN KEYIN chaqir (aks holda 0,5 s bo'sh bosh).
- eval fetch qilingan matnga Trusted Types sabab ishlamaydi — kodni to'g'ridan javascript_tool ga ber.
- Buffer: aistudio tabida tugma → window.open(publish.buffer.com) → postMessage(blob) → Idea oynasidagi input[type=file] ga DataTransfer → list_ideas dan asset id. Blobni Buffer IndexedDB ('qy','vid') ga ham saqla.
- YouTube Studio COOP sabab aistudio'dan opener yo'q: YouTube tabida tugma → window.open(publish.buffer.com) → o'sha Buffer popup IndexedDB'dan 'vid' ni o'qib window.opener.postMessage(blob) qiladi → YouTube input[type=file] ga DataTransfer. To'liq 24 MB nusxa ham yuklanadi.

## YANGI FORMULA (31-dek 2026 dan) — tonyshev.motion top roliklari tahlili
- Top: kofe kapsulasi 2 mln, uzatmalar qutisi 1,5 mln, samolyot qo'ndirish 1,4 mln, rentgen 1 mln; oddiy tushuntirish (samolyot navbati) 10 ming.
- 1-gap AFSONA-BUZAR: "X aslida Y emas!" / "Siz ham noto'g'ri qilasiz". "Qaysi shahar?" formati YO'Q.
- Ekranda 2–3 so'z, kalit so'z sariq (masalan: "BU NUQSON / EMAS!").
- Vizual: Google AI Studio (Nano Banana 2 Lite, bepul) da 4 ta HAQIQIYGA O'XSHASH rasm (makro, kesim/exploded view, qo'l bilan harakat, umumiy plan) + cairo zoom/pan, halqa, strelkalar. Birinchi 1 s da tez zoom. Gemini belgisi kesilsin (zoom >= 1.15). Namuna: 05-samolyot-deraza/scenes.py
- 30–35 s, 3–5 qadam, oxiri: "Siz buni bilarmidingiz? Izohda yozing!"
- Rasm limiti: AI Studio kuniga ~5–8 rasm (SANAT bilan bo'lishiladi). Limit tugasa — cairo grafika bilan.

## MAVZULAR NAVBATI (tartib bilan, topics.md dagilarni o'tkazib yubor)
1. (o'tkazildi) Lift
2. ✅ Samolyot derazasidagi teshik
3. ✅ Mikroto'lqinli pech ovqatni ichidan isitmaydi!
4. ✅ Muzlatkich sovuq ishlab chiqarmaydi — issiqni olib chiqib ketadi!
5. Mashina kaliti eshikni qanday "taniydi"?
6. Telefon 80% dan keyin nega sekin zaryadlanadi?
7. Choynak qaynashidan OLDIN shovqin qiladi, qaynaganda tinchiydi — nega?
8. Svetofor sizni "ko'radi": chorrahadagi yashirin datchik
### YANGI NAVBAT (1-yan 2027, Tony Shev usuli: "odamni qiynaydigan muammo → o'tkir savol", foydalanuvchi tasdiqladi) — 5–8 dan OLDIN shulardan ol:
A. ✅ Gaz bosimi: qishda qo'shnida yonadi, sizda zo'rg'a (08-gaz-bosimi)
B. E'londa 500 km, yo'lda 350 — elektromobil aldaydimi? (ayonvizual 5K layk — sinalgan)
C. Nega chiroq aynan kechqurun o'chadi? (cho'qqi yuklama)
D. Telefonni 100% gacha zaryadlash batareyani buzadimi?
E. 92 o'rniga 80 benzin quysangiz motorda nima bo'ladi? (detonatsiya)
F. Nega bahorda krandagi suv loyqa bo'ladi?
G. Issiq ovqatni muzlatkichga qo'ysa, u buziladimi?
H. Nega kechqurun internet sekinlashadi?
Har bir mavzu oldidan: shu mavzuda boshqa mualliflarda ko'rish yig'ilganini #bilasizmi / bila.sizmi1 da tekshir (bila.sizmi1: "X qanday qilib Y ga aylanadi?" formati 1–1,7 mln). Faktlarni o'zbek rasmiy manbalari bilan tekshir.
Qo'shimcha format (har 3-roliк): "X qanday qilib Y ga aylanadi?" — qum→telefon ekrani, paxta→futbolka, bug'doy→tandir noni, neft→benzin.

Navbat tugasa — xuddi shu formula bo'yicha yangi afsona-buzar mavzular top (kundalik narsalar, mashina, samolyot, telefon, uy jihozlari).

## O'SISH QOIDALARI (1-yanvar 2027, foydalanuvchi tasdiqlagan) — HAR ROLIKDA MAJBURIY
Statistika (29-dek – 1-yan): futbol 1448 ko'rish / 10 ulashish (yagona "hit"); qolganlari 58–191 ko'rish, saqlash ≈ 0, ulashish ≈ 1. O'rtacha ko'rish: qanday 10–19 s (33 s roliklarda), hayvonlar (ai.paints) 11–13 s (50 s roliklarda) — rolik uzun.
1. Instagram reel'da hamkorlik: qandayyasaladi.uz postlarida create_post metadata.instagram.collaborators = ["ai.paints.ancestors", "xabibullo.soliyev.m"] (1-yan 2027 dan, foydalanuvchi sorovi); ai.paints.ancestors reel'larida = ["qandayyasaladi.uz"]. Rolik ikkala profil lentasida chiqadi (birinchi marta taklifni foydalanuvchi telefonda qabul qiladi).
2. Post matnida savoldan keyin doim: "📌 Saqlab qo'ying va do'stingizga yuboring — u ham bilmasa kerak 😉" (hayvonlar uchun: "📌 Saqlab qo'ying va farzandingizga ko'rsating 😉"). Saqlash/ulashish — algoritm uchun eng kuchli signal.
3. Birinchi 1 soniya: eng kuchli kadr + ekranda katta 2–3 so'zli yozuv 0.3 s ichida chiqsin; ovozli ilmoq 2 s dan oshmasin.
4. Trend musiqa: search_instagram_audio (query bo'sh) → metadata.instagram.audio, audioVolume 12, videoVolume 100. HOZIR ISHLAMAYDI ("Connect this Instagram channel through Facebook Login") — xato bersa musiqasiz joyla, to'xtama.
5. Rasm limiti: AI Studio kunlik limiti tugasa gemini.google.com/app (yangi chat, '.ql-editor' ga insertText, button[aria-label="Отправить сообщение"]); yuklangan fayl Downloads'ga UUID.tmp nomi bilan tushadi — hajmi bo'yicha aniqla.

## "AGAR ... BO'LSA NIMA BO'LARDI?" SERIYASI (2-yan 2027, foydalanuvchi tasdiqladi)
- Qahramon: ROBOT TEMIR (Gayka rad etildi). Uslub: JIDDIY, fotoreal kino kadri (multfilm emas). Gemini prompt: "photorealistic cinematic film still ... TEMIR is a compact realistic household robot about 1 meter tall: brushed gunmetal and matte white panels with visible screws and worn edges, a dark glass visor face with two calm round cyan LED eyes (no mouth), a thin antenna with a small orange status light." Bitta Gemini chatida ketma-ket so'rab — robot bir xil chiqadi.
- Ovoz: Mako, QUVNOQ uslub (foydalanuvchiga jiddiy ovoz emas, quvnoq ovoz yoqdi).
- Musiqa: cmusic.py (kino uslubidagi pad + yurak urishi), diktor gapirganda sidechaincompress bilan pasayadi.
- Namuna: 09-temir-elektrsiz/ (scenes.py, cmusic.py).
