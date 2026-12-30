---
name: flash-cut-reel
description: Reel pendek 14 atau 30 saat gaya "A day in LOS ANGELES" (rujukan 30 Dis 2026) - tajuk besar merah gelap di BELAKANG pokok/orang, tulisan tangan di atasnya, objek dan huruf menyala putih satu-satu ikut beat, siluet putih orang dari shot seterusnya, dan potongan laju 0.12 s sebelum shot penutup. Guna bila dia minta video "macam yang ni" untuk vlog travel/hiking tanpa suara.
---

# Flash-cut reel

Diluluskan dan dipost 30 Dis 2026 (versi 30 saat). Brand: `skills/brand-style/brand/flash-cut/STYLE.md` + `style.json` (warna dibaca terus oleh skrip).

- Contoh penuh: `examples/irau.py <src> <work> <out.mp4>` (salin dan tukar `SHOTS`, titik cut-out dan tajuk untuk trip lain); `--still t1 t2` untuk semak bingkai dulu, `ONLY=16` untuk render semula satu shot.
- `examples/berekeh.py` (30 saat, 30 Dis, menunggu semakan): guna semula enjin `irau.py`, cuma `SHOTS`, titik dan tajuk baru. Sumber boleh proxy 360p Susun Klip (draf) atau footage asal di D: (final), nombor IMG sama.
- Perlu skill `documentary-reel` (grade) dan `brand-style` bersebelahan.
- `scripts/score.py`: muzik 86 BPM + bunyi dijana kod (tiada isu hak cipta). `scripts/sam.py`: cut-out ikut titik (SlimSAM ONNX, `SAM_DIR` = folder `vision_encoder.onnx` + `prompt_encoder_mask_decoder.onnx` dari Hugging Face `Xenova/slimsam-77-uniform`).
- Fon: Archivo Black (tajuk), Reenie Beanie (tulisan tangan), dua-dua OFL.

- Versi 30 saat: `VERSI=30 ... examples/irau.py` (172 langkah). Jangan regangkan shot; tambah bab: naik hutan (72-98), tajuk kedua (98-120), potongan laju (120-126), puncak dengan angka di belakang orang (126-146), makan (146-158), penutup dengan tajuk keluar semula (158-172).
- Baca papan tanda dekat-dekat sebelum tulis tajuk: papan "Puncak Mini Irau" bukan puncak sebenar.

## Susunan 14 saat (langkah = 1/16 pada 86 BPM = 0.174 s, jumlah 80)

| Langkah | Isi |
|---|---|
| 0-20 | Shot pembuka lapang (langit/kabus). Tajuk masuk di 2; objek menyala 8, 9, 10; huruf menyala 12-18 |
| 20-32 | Orang dari sisi, kemudian 4 potongan pantas |
| 32-38 | Shot ramai, 3 objek menyala |
| 38-48 | 3 shot perjalanan |
| 48-58 | Bingkai beku, huruf papan tanda menyala; 56-58 siluet orang shot seterusnya |
| 58-64 | Shot hero |
| 64-72 | 12 potongan 0.12 s |
| 72-80 | Penutup (puncak) |

## Pengajaran

- Letak tajuk di bahagian langit yang kosong; pokok cukup tutup hujung satu dua huruf sahaja supaya nama masih boleh dibaca.
- Matte pokok ikut kecerahan (gelap depan kabus cerah); orang ikut SAM.
- Topeng objek besar perlu `solid()` supaya tak berlubang.
- Guna proses `spawn`, bukan fork (ONNX tersekat), dan tulis setiap shot terus ke fail (memori).
