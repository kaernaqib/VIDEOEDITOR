# Apa yang diambil dari setiap video

## 1. "Color Grading 101" (Film Riot, youtu.be/pAh83khT1no)

Dibaca dari transkrip video (17:42), bukan dari gambar dalam video.

| Dalam video | Dalam skill ni |
|---|---|
| Correction dulu (WB, exposure, samakan shot), grading kemudian | `correct()` sebelum `look()` |
| Look dibuat masa shoot; grading cuma sentuhan akhir | had pembetulan kecil, tiada "selamatkan" footage |
| LOG mesti ditukar ke Rec.709; kerja dibuat sebelum penukaran supaya highlight kekal | `to_709()` atau `--input-lut` |
| LUT = jadual RGB ke RGB; tak boleh bawa grain, vignette, noise reduction | warna dalam `.cube`, glow / grain / vignette dalam ffmpeg |
| LUT kreatif 25-50% sahaja | `--strength 0.4` |
| Jangan percaya mata; guna waveform, parade, vectorscope | `check` |
| Kulit duduk pada skin tone line | `--skin`, perlindungan kulit dalam look |
| Hue vs Sat, Hue vs Hue, Hue vs Luma, Luma vs Sat | `bands` dan `ls` dalam `LOOKS` |
| Contoh akhir: LOG ke 709, WB, look 50%, highlight hangat, kurang tepu, betulkan kulit, glow | urutan `run` |

## 2-5. Empat video tambahan (25 Dis 2026, dari transkrip)

- A: "5 Color Grading Secrets" (Dante Pascarella, youtu.be/-k87m157X4I)
- B: "Give Me 45 Minutes" (Declan Jenkinson, youtu.be/MaYTfj5yG9Q)
- C: "The Lazy Color Grading Workflow" (Waqas Qazi, youtu.be/fjU6olBZciw)
- D: "How to Color Grade like a Pro" (Andrew, youtu.be/RNwucCAbc-Q)

| Diambil | Dari | Dalam skill |
|---|---|---|
| Tepu subtractive dalam HSV: gain (warna tepu) dan gamma (warna pudar) | A, B | `dense()`, `--sat`, `--vibrance` |
| WB dan exposure dalam linear, sebelum convert dari LOG | A, B, C | `solve_light()` |
| Exposure yang tak anjak hitam (HDR global) | B | `--exposure` dalam stop |
| Contrast dengan pivot middle gray | B | `--contrast` |
| Bayang diangkat + highlight ditekan, S-curve lembut | A, D | `--highlights`, `--shadows`, `dense-film` |
| Mampat gamut supaya warna LED tak pecah | B | `decode()` |
| Kulit sebagai rujukan white balance | B | `--skin` bila tiada kelabu |
| Color Slice: ubah satu warna | A | `--slice` |
| Semua redup, satu warna menyerlah | D | `--pop` |
| Grain kurang di midtone, ikut jenis lensa | D | grain dalam `render()`, `--grain-size` |

Tak diambil:
- **Dah ada:** look selepas convert, tetrahedral, LUT separuh kuat, kurva Hue vs Sat, lindung kulit (layer node), samakan shot, aliran tetap boleh guna semula (skrip ni sendiri).
- **Tetapan DaVinci sahaja:** group, power grade, DaVinci Wide Gamut, Rec.709-A untuk Mac.
- **Iklan:** pek LUT, RapidGrade, One-Click Grade. Tak perlu beli; kalau dia ada, guna `--look-lut`.
- **WB kamera 4600 dengan lampu 5600** (D): look sejuk yang disengajakan. Lawan white balance auto, jadi kalau dia rakam macam tu guna `--wb 0`.

## Had skill

ACES, Rec.2020 / P3, masking yang mengikut muka, dan warna satu objek sahaja tak dibuat: guna DaVinci.
