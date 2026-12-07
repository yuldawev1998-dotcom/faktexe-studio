# Fakt.exe studiya

Kundalik 35–60 soniyalik o'zbekcha tech-fakt videolari uchun kod (1080x1920, 60 fps).

## Tarkib
- `lib/lib.js` — umumiy Canvas2D kutubxona (matn, HUD, captions, glitch, outro)
- `tools/render.py` — sahnani Playwright orqali kadrma-kadr chizib, ffmpeg bilan MP4 qiladi: `python3 render.py FPS OUT [jsfile]`
- `tools/snap.py` — tanlangan soniyalardan kadr olish (tekshiruv uchun)
- `tools/audio.py` — ovoz ishlovi, SFX, ducking, loudnorm -14 LUFS
- `tools/cover.py` — muqova
- `templates/` — tayyor videolar sahnalari (namuna)
- `fonts/` — Montserrat, JetBrains Mono (SIL OFL)
- `topics/` — mavzular rejasi va ssenariylar
- `setup.sh` — yangi seansda muhitni tayyorlash

## Ish tartibi
1. Ssenariy → Telegram'da tasdiq
2. Ovoz (ElevenLabs, Davronbek — Journalist)
3. Materiallar: faqat public domain / rasmiy manbalar (NASA, NHTSA, Wikimedia PD …)
4. Ovozga moslab montaj, captions (silencedetect)
5. Yakuniy video → Telegram'da tasdiq → YouTube / Instagram / Facebook / Telegram
6. Oxirgi gap: "Fakt.exe'ga obuna bo'ling — har kuni yangi fakt."

Kodda parol yoki API kalitlari saqlanmaydi.
