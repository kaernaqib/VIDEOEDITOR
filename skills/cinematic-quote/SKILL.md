---
name: cinematic-quote
description: Reel hiking 9:16 gaya "hiking aesthetic" b-roll (rujukan 5 reel @hikingaesthetics, 4 Dis 2026) - shot pemandangan tenang dan stabil, quote inspiring dalam serif Playfair Display (perenggan rata kiri dengan satu frasa italic, ATAU frasa pendek bertukar di tengah skrin), grade bermood (tepu rendah, bayang teal, rumput olive, langit digelapkan macam penapis ND, vignette, grain, glow), lagu tenang dijana kod ikut lagu dalam rujukan (piano lo-fi A major 86 BPM / pad + hujan / petikan emosi) pada -14 LUFS. Python + ffmpeg, tiada app edit. Guna bila orang tu kata "cinematic quote", "/cinematic-quote", "hiking aesthetic", "trail reel", "b-roll hiking", "quote hiking", "video gunung dengan quote", "reel mood", atau nak reel pendek 7-15 s yang tenang dan inspiring dari footage hiking / alam (bukan montaj laju: itu beat-montage).
---

# cinematic-quote

Nama dipilih dia 4 Dis 2026 (dulu `trail-reel`). Gaya diluluskan 4 Dis: sampel q01, p01 dan versi 37 s L01 (Berekeh).

Gaya dari 5 reel rujukan yang dia bagi (4 Dis 2026). Nota penuh analisis: `references/rujukan.md`. Format 30 reel @hiking_aesthetics (28 Dis): `references/format-hiking-aesthetics-30.md`. Fail rujukan: `D:\CLAUDE\kerja\_ref\hiking\` (ref1-5.mp4 + contact sheet).

Bezanya dengan skill lain: **beat-montage** = laju ikut beat, banyak shot. **cinematic-quote** = perlahan, satu idea, satu quote, 7-15 s, dibuat untuk ditonton berulang (loop).

## Dua mod

| | `quote` (4 dari 5 rujukan) | `phrases` (ref 4) |
|---|---|---|
| Shot | 1 shot panjang 7-12 s (boleh 2) | 4-6 shot, 1.5-2.5 s setiap satu, potong keras |
| Teks | satu perenggan 25-45 perkataan, statik sepanjang video | 6-8 frasa 2-5 perkataan, bertukar setiap 0.8-1.8 s |
| Gaya teks | Playfair Display **Bold** 48 px, putih #F7F4EC, rata kiri x=0.235, lebar 0.54, mula y≈0.38-0.42, jarak baris 1.28, satu frasa *italic*, handle kecil di bawah (pilihan) | Playfair Display Medium 37 px, huruf kecil, tengah skrin y=0.50, hujung "..." kecuali frasa akhir |
| Grade biasa | `cinematic` (cerah) / `overcast` (hujan) | `moody` |
| Lagu biasa | `piano` | `emotive` |

### Versi panjang 30-45 s (dia minta 4 Dis, sampel `berekeh/trail/L01`)

Satu quote statik terlalu lama untuk 40 s, jadi pecah jadi **3 babak** (cerita: gelap/subuh → kabus/laluan → puncak/pemandangan). Setiap babak 2-3 shot dan satu quote 20-30 perkataan; `"quote"` jadi senarai dengan `t0`/`t1`, quote pudar masuk/keluar 0.6 s. Shot disambung dengan dissolve `"xfade": 0.7`: masa mula shot k = jumlah d sebelumnya − k × xfade, jadi kira sempadan babak ikut tu. Jumlah = Σd − (n−1) × xfade. 8 shot × 4-6.5 s ≈ 37 s. Contoh: `examples/long_berekeh.json`. Shot malam yang gelap: `"gamma": 1.5, "bright": 0.04`.

Teks tiada outline, cuma bayang kabur lembut. Atas latar terang (kabus, langit putih) skrip tambah **halo** gelap yang sangat lembut secara automatik (ukur kecerahan kawasan teks).

## Cara guna

PY = `python` (Python sistem ada numpy + Pillow). Venv video-effect dalam repo kadang rosak numpy; kalau `python` tiada numpy, guna `~/.claude/skills/video-effect/.venv/Scripts/python.exe`.
Skrip: `skills/cinematic-quote/scripts/cinematic_quote.py` (salinan di `~/.claude/skills/cinematic-quote/`).

1. **Footage** dalam `D:\CLAUDE\kerja\<projek>\footage\` (footage dia sendiri sahaja, tiada stok untuk vlog peribadi). Ikut senarai exclude projek (cth. Berekeh: klip #80 #46 #48 #84).
2. **Pilih shot yang tenang:** `PY cinematic_quote.py sheet <footage> <kerja>/trail/sheet.jpg --min 5` → contact sheet bernombor dengan tag STABIL / sederhana / goyang (+ `.json`). Untuk satu klip: `PY cinematic_quote.py steady <klip>` → skor goyang setiap saat; pilih julat yang skor < 10. Shot jalan sambil rakam (skor 25-35) TAK sesuai: gaya ni perlukan shot gimbal / tripod / pegun. Pilih pemandangan luas (awan atas lembah, kabus, laluan, puncak, air terjun, siluet pendaki dari belakang). Elak muka orang lain dan kumpulan duduk; kalau ada di tepi, buang dengan `zoom` + `fx`/`fy`.
3. **Tulis quote** ikut `references/quotes.md` (tulis sendiri, original, BM atau EN ikut akaun; jangan salin quote rujukan atau penulis terkenal). Mod quote: masa video ≈ perkataan ÷ 3.2 saat (minimum 7 s).
4. **Tulis plan** `D:\CLAUDE\kerja\<projek>\trail\<nama>.json` (contoh: `examples/quote_berekeh.json`, `examples/phrases_berekeh.json`).
5. **Render:** `PY cinematic_quote.py <plan.json>` → MP4 1080x1920 30 fps, -14 LUFS. Buat contact sheet 1 fps dan tengok sebelum hantar (teks terbaca? orang yang tak patut ada? shot goyang?).
6. **Satu sampel dulu.** Hantar satu reel, tunggu dia OK. Lepas lulus: salin ke `D:\Video\<projek>\`, salinan preview 540p bawah 8 MB untuk telefon / Agent Studio.

## Kunci plan

```json
{
  "out": "D:/CLAUDE/kerja/<projek>/trail/q01.mp4",
  "footage": "D:/CLAUDE/kerja/<projek>/footage",
  "mode": "quote",
  "shots": [
    {"file": "IMG_8551.MOV", "s": 0.3, "d": 7.0,
     "move": "push", "amount": 0.05, "zoom": 1.18, "fx": 0.5, "fy": 0.2, "speed": 1.0}
  ],
  "quote": {"text": "Ayat biasa. *Frasa italic* \u2014 sambungan.", "y": 0.42, "handle": "@akaun",
            "size": 48, "x": 0.235, "width": 0.54, "halo": "auto", "t0": 0, "t1": null, "fade": 0},
  "phrases": [{"t0": 0.0, "t1": 1.0, "text": "bila kau naik bukit..."}],
  "phrase_size": 37, "phrase_y": 0.50,
  "grade": "cinematic", "music": "piano",
  "music_vol": 1.0, "orig_vol": 0.0, "fade_in": 0, "fade_out": 0, "audio_fade_out": 1.0,
  "vignette": null, "grain": null, "glow": null, "sky": null, "sky_depth": 0.42, "seed": 11
}
```

- `move`: `push` (zum masuk perlahan, biasa), `pull`, `pan_l` / `pan_r` (klip landskap 16:9: sapu merentas, `pan` 0-1 = berapa jauh), `drift_up` / `drift_down`, `none`. `amount` 0.04-0.07 (perlahan, jangan ketara).
- `zoom` skala asas + `fx`/`fy` titik fokus (0..1): `zoom 1.18, fy 0.2` = potong bawah ~15% (buang orang di bawah frame).
- `speed` < 1 = slow-mo (elok kalau sumber 60 fps). `gamma` / `bright` per shot = cerahkan shot gelap sebelum grade.
- `xfade` (saat) = dissolve antara semua shot; 0 = potong keras.
- Klip landskap diisi penuh 9:16 (b-roll pemandangan, bukan talking head, jadi peraturan "muka jangan besar" tak terpakai).
- `*...*` dalam teks = italic. `\n` = baris baru paksa. Skrip elak satu perkataan tergantung di baris akhir.
- `grade`: `cinematic` | `moody` | `overcast` | `golden` | `none`. `vignette`/`grain`/`glow`/`sky` override nilai preset (null = ikut preset).
- `music`: `piano` | `rain` | `emotive` | path fail lagu. Dengar dulu: `PY cinematic_quote.py music piano 10 out.wav`. `seed` tukar variasi melodi.
- `orig_vol`: rujukan guna muzik sahaja (0). Naikkan 0.1-0.2 kalau ada bunyi alam yang elok (air terjun, angin), jangan kalau ada orang bercakap.
- Rujukan tiada fade video (reel loop); `fade_in`/`fade_out` pilihan.

## Grade (ukuran dari rujukan)

Rujukan: tepu rendah (SATAVG 9-14), purata Y gelap (70-102), langit teal, rumput olive keemasan, highlight pudar (ref 4 YMAX 183). Footage telefon (langit putih, mendung) jadi rata, jadi setiap preset ada:
- **sky**: gradien gelap di atas (macam penapis ND bergradien), 0.20-0.35.
- **glow**: bloom lembut pada highlight (cahaya "bermood").
- **vignette** + **grain** halus.

| Preset | Bila | Rasa |
|---|---|---|
| `cinematic` | hari cerah / separa mendung (ref 1, 2, 5) | kontras sederhana, teal + olive emas |
| `moody` | kabus, senja, frasa (ref 4) | pudar, hitam diangkat, highlight dipotong, kelabu-hijau |
| `overcast` | hujan, jalan basah, hutan gelap (ref 3) | gelap, biru sejuk |
| `golden` | matahari terbit / petang | highlight hangat, masih tepu rendah |

## Lagu (ikut rujukan)

Ref 1, 2, 5 guna **lagu yang sama**: piano lembut lo-fi, A major, ~86 BPM, bunyi hangat (centroid ~470 Hz), stabil (LRA 0.6). Ref 3: pad A minor + bunyi hujan. Ref 4: petikan emosi A minor, lebih terang. Semua -14 LUFS. Preset `piano` / `rain` / `emotive` dijana kod meniru rasa ni (bebas hak cipta, boleh post terus).

Kalau dia nak lagu trending yang sama macam rujukan: render dengan lagu kod (atau `music_vol: 0`), kemudian tambah lagu tu dalam app IG / TikTok masa post (lesen ikut perpustakaan app). Jangan rip lagu dari reel orang lain dan bakar dalam video. Kalau dia bagi fail lagu sendiri, letak path dalam `music`.

## Skrip lama

`scripts/trail_mood.py` (mod mood awal: quote kecil Inter di atas, bingkai blur untuk landskap) dipakai untuk `berekeh/trail/mood_01`. Diganti oleh `cinematic_quote.py`; simpan untuk render semula kerja lama sahaja.
