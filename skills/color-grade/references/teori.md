# Apa yang diambil dari "Color Grading 101" (Film Riot, youtu.be/pAh83khT1no)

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

Beza dari video: pembetulan dibuat **selepas** penukaran ke Rec.709 (video buat sebelum, dalam node). Untuk Reels bezanya kecil, tapi highlight LOG yang sangat cerah lebih baik dibuat dalam DaVinci. ACES, Rec.2020 / P3 dan masking yang mengikut muka tak dibuat.
