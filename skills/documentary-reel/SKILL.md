---
name: documentary-reel
description: Siri reel dokumentari 9:16 dari footage dia sendiri (hiking, air terjun, travel, trip) - suara AI ElevenLabs (DakStone), hook padat, fakta yang disahkan, peta 3D bergerak, kad info, gambar beku, sari kata 69% tinggi skrin, warna natural, muzik perlahan. Guna bila dia kata "gaya doku", "dokumentari", "siri Part 1-5", "macam video Irau / Strata", "voice over + footage vlog", atau nak vlog lama jadi cerita yang mengajar.
---

# Documentary reel

Gaya yang dia luluskan untuk siri Gunung Irau (5 part) dan Strata Waterfall (3 part), Dis 2026.
Brand: `skills/brand-style/brand/dokumentari/STYLE.md` (baca dulu) + `style.json` (dibaca terus oleh skrip; ubah warna, fon, suara atau kedudukan di situ sahaja).

## Aliran

1. **Tengok semua footage** (thumbnail + masa sebenar + metadata jam / GPS). Transkrip mana yang ada orang bercakap. Baca papan tanda dekat-dekat: "Puncak Mini Irau" bukan puncak sebenar.
2. **Kaji tempat** di web, minimum dua sumber untuk setiap nombor. Simpan sumber dalam `sources`. Tak pasti = jangan sebut.
3. **Pecah 3-5 part**, 50-90 saat setiap satu: hook 3 saat, cerita ikut masa, satu ilmu baru, cliffhanger ke part seterusnya. Part akhir: pengajaran + soalan untuk komen.
4. **Tulis VO** ikut `STYLE.md` bahagian Bahasa, kemudian jalankan skill `humanizer`. Tunjuk skrip pada dia dulu.
5. **Render Part 1 sahaja**, hantar, tunggu OK. Baru buat part lain.
6. Setiap part satu kad Agent Studio. Sebelum post: sahkan akaun, caption, masa.

## Render

```bash
python skills/documentary-reel/scripts/doc_reel.py plan.json 1 <folder footage> part1.mp4 --work <kerja>/p1
```

- `--tts-only` jana suara dulu untuk semak panjang. Suara disimpan dalam `<kerja>/tts_cache`, ayat sama tak dibayar dua kali. Semak baki kredit ElevenLabs sebelum mula.
- Key: `ELEVENLABS_API_KEY` di PC; sesi cloud diisi proxy. Jangan tulis key dalam plan.
- Setiap bahagian dicache: render semula hanya buat yang berubah. Peta 3D paling lambat (beberapa minit untuk 10 saat), jadi jalankan di belakang.
- Perlu: ffmpeg, numpy, pillow, opencv-python-headless, numba, scipy, onnxruntime (untuk `look` moody). Skill lain yang mesti ada bersebelahan: `brand-style`, `clipper-agent` (fon), `cinematic-quote` (bunyi muzik).
- Diuji di sesi cloud (Linux). Di Windows belum diuji: laluan `D:\` dalam filter ffmpeg (`ass`, `lut3d`) mungkin perlu dibetulkan.

## Plan

Contoh penuh: `examples/irau_plan.json` (peta, gambar beku) dan `examples/strata_plan.json` (versi terbaru: kad atas footage bergerak). Lagu Strata (`on-and-on-inst.wav`, NCS) tak disertakan.

```json
{"project": "nama", "brand": "dokumentari", "geo": "geo.json", "sources": [],
 "parts": [{"id": "1", "badge": "SIRI 3 PART", "headline": ["NAMA TEMPAT", "PART 1: TAJUK"],
   "music": {"style": "folk", "drop": 6, "seed": 7},
   "beats": [
     {"vo": "Tinggi {2,110|dua ribu seratus sepuluh} meter.", "hl": ["2,110"], "clips": [["IMG_7494", 0, 3.5]]},
     {"vo": "...", "freeze": ["IMG_7453", 0.5], "card": {"type": "note", "kicker": "Tips", "title": "Tajuk", "lines": ["satu", "dua"]}},
     {"vo": "...", "map": {"cam": [[0, 4.52, 101.38, 9000, -25, 62]], "lines": [], "labels": []}},
     {"nat": ["IMG_7490", 1.0, 5.0, {"vol": 1.2}], "voice": true, "subs": [[1.2, 3.0, "teks", "kata"]]}]}]}
```

- `{paparan|sebutan}`: nombor dipapar sebagai digit, disebut penuh.
- Kad: `note`, `stats`, `bars`. Letak `card` pada beat `clips` + `card_at` untuk kad atas footage bergerak (lebih disukai dari gambar beku).
- `music.file` + `start` untuk lagu sedia ada; kalau tiada, `folk` / `epic` / `tropical` dijana kod. Tukar `style` antara part supaya bunyi tak sama.
- `look`: `natural` (default), `cine` (kontras, sejuk), `wide` / `near` (moody), `none`.
- Gambar pegun: `photo2clip.py`.

## Peta 3D

```bash
python skills/documentary-reel/scripts/geo_make.py geo.json --origin 4.5290,101.3652 --line trail=jejak.gpx --line road=osm:12345
```

`cam` = `[saat, lat, lon, jarak m, pusing, condong]`; `lines[].path` = nama garisan dalam fail geo; semak bingkai dulu: `map_anim.py plan.json <part> <beat> out.jpg 1 3 5`.
