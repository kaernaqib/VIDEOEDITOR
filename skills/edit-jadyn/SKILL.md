---
name: edit-jadyn
description: Gaya EDITING rupa Jadyn (dikaji dari reel @jadyncsmith, Dis 2026) - tajuk 3 lapis bersilang (italic kecil, Anton besar kuning krim, italic pink) atas kepala, subtitle SATU perkataan sekali huruf kecil putih dengan pop kecil, kata penekanan italic, jump cut laju, kad bukti di skrin. Skrip Python + ffmpeg untuk render tajuk dan subtitle. BUKAN gaya default; default dia ialah highlight-pause (V5). Guna HANYA bila dia sebut dengan jelas "edit gaya jadyn", "rupa jadyn", "subtitle satu perkataan macam jadyn", "tajuk 3 lapis", "/edit-jadyn". Untuk idea, format dan script guna content-jadyn.
---

# edit-jadyn (gaya editing Jadyn)

Rupa sahaja. Isi, format dan script: `content-jadyn`. Kalau dia tak sebut rupa Jadyn, **berhenti dan guna `highlight-pause` (V5)**. Jangan campur dua gaya dalam satu reel.

Brand: `skills/brand-style/brand/jadyn/STYLE.md` dalam repo VIDEOEDITOR. Butiran penuh (fon, palet, kedudukan, rentak potongan): `references/visual-edit.md`, wajib baca sebelum edit.

## Cara guna

1. Potong jeda dahulu. Suara dipotong **di titik senyap sahaja**, jangan tengah sebutan.
2. Transcribe video yang dah dipotong: JSON `[{"w","s","e"}]`; betulkan ejaan BM.
3. Salin `templates/plan.json` ke folder kerja, isi tajuk, `emphasis` dan palet.
4. Semak satu frame, kemudian render:

```
PY scripts/jadyn_captions.py plan.json --still 2.0
PY scripts/jadyn_captions.py plan.json
```

`PY` = `~/.claude/skills/video-effect/.venv/Scripts/python.exe`. Perlu ffmpeg. Skrip ni TIDAK memotong video. Fon dalam `fonts/` (SIL OFL 1.1).

## Semakan

- [ ] Subtitle bawah muka, tak bertindih tajuk atau bukti?
- [ ] Latar cerah: guna warna gelap, bukan krim / pink?
- [ ] Zoom 105-115% hanya pada pendapat / reaksi?
- [ ] Dakwaan dalam tajuk benar, tiada angka rekaan?
- [ ] Satu sampel dulu?
