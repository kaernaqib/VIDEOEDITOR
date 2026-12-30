---
name: video-animasi
description: Buat video animasi 9:16 (Reels / TikTok / Shorts) tanpa muka dan tanpa footage - lukisan pensel dilukis pen satu demi satu, teks besar ikut sebutan, foto produk atau makanan sebenar, voiceover AI ElevenLabs (suara DakStone), subtitle, SFX dan muzik dijana, kad nama 3D + nombor WhatsApp di hujung. Guna bila orang tu kata "video animation", "video animasi", "macam video takaful / probiotic / Bio C tu", "video lukisan", "explainer", "/video-animasi", atau minta video produk / servis (Amway, takaful, apa-apa niche) tanpa rakam diri.
---

# video-animasi

Gaya ni lahir dari sampel takaful (25 Dis 2026), kemudian probiotic v5 dan Bio C (26 Dis 2026). Dia minta simpan jadi skill 30 Dis 2026. 40 hingga 60 saat, 1080x1920, 30 fps.

## Yang perlu ada

- Topik atau skrip. Kalau dia bagi skrip sendiri, itu ayat dia: betulkan fakta sahaja.
- Untuk kad hujung: gambar muka, nama, gelaran, nombor telefon. **Tak disimpan dalam repo** (privasi), jadi minta kalau belum ada dalam chat. Tanpa gambar, kad papar huruf pertama nama.
- Pilihan dia setakat ni: nama dieja "Kaer Naqib", disebut "Khair Naqib"; gelaran "Your Trusted Buddy" (bukan "Pengedar Amway").
- Suara orang sebenar hanya boleh ditiru kalau tuan suara izinkan. Default guna suara stok DakStone.

## Langkah

`S` = folder skill ni, `J` = folder kerja (PC: `D:\CLAUDE\kerja\<projek>\`, cloud: scratchpad). Di Windows jalankan dalam Git Bash.

1. **Fakta.** Baca page rasmi produk. Angka dan claim mesti ada sumber. Jangan reka.
2. **Skrip** → `J/skrip.txt`. Baca `social-video-scripts` (niche + `compliance.md`) dulu, lepas tulis jalankan `humanizer`. BM santai macam borak: "you / I", "je", "tu", "takda". Hook soalan, satu idea satu babak, satu bahagian jujur ("Tapi jujur eh..."), CTA tanya dulu. Tulis nombor dengan perkataan ("lima ratus miligram").
3. **Mula folder**: `bash $S/scripts/setup.sh $J`, salin `scenes.js` + `job.json` dari contoh paling dekat:
   - `contoh-bio-c`: senarai sebab, foto produk, carta masa, bar perbandingan. Permulaan paling senang.
   - `contoh-probiotic`: foto makanan, senarai pagi / tengah hari / malam, bakteria.
   - `contoh-takaful`: orang, bangunan, kad, dokumen (perlu `photo.png` dan `logo.png`).
4. **Suara**: `python3 $S/scripts/suara.py $J`. Ia jana suara, dengar balik guna STT, dan cetak masa setiap perkataan. Banding "DENGAR BALIK" dengan skrip. Guna `--baru` hanya bila skrip berubah (makan kredit).
5. **Babak** → `J/scenes.js` (rujukan di bawah).
6. **Semak susunan**: `bash $S/scripts/buat.sh $J stills 0,5,12.4,...` satu masa untuk setiap babak, dekat hujung babak. TENGOK `sheet.png`: teks terkeluar, bertindih, gambar terpotong, cop tertutup.
7. **Render**: `bash $S/scripts/buat.sh $J penuh $J/hasil.mp4` (beberapa minit, 4 proses serentak). TENGOK `semakan.png`; bunyi patut dekat -14 LUFS, peak bawah -1.
8. Hantar **satu** video. Lepas dia OK baru 3 caption (A hook, B pendek, C cerita).

## job.json

`tema`: `merah` / `hijau` / `oren` / `biru` (tambah dalam `TEMA` di `suara.py`). `eja`: {"sebutan": "ejaan"} untuk subtitle. `photo`: fail gambar kad. `disc`: ayat kecil bawah. `kuning`: perkataan subtitle yang jadi kuning (huruf kecil). `suara`: id suara ElevenLabs lain. `bahasa`: default `ms`.

## scenes.js

Semua gerakan ikut masa sebutan, jadi jangan taip saat sendiri:

- `W('kata', selepas)`: saat perkataan pertama yang mengandungi `kata` selepas masa tu. `throw 'tiada ...'` = perkataan tak wujud dalam skrip.
- `scene(mula, tamat, s => {...})`. Mula babak = `W(...) - .28`. Babak terakhir tamat `JOB.dur`.
- `s.text(html, y, saiz, masa)`: `<span class=k>` = kotak gelap. Saiz selamat: 12 huruf ~110, 20 huruf ~70, 28 huruf ~54.
- `s.pic(y, lukisan, masa, tempoh, tinggi)`: kad putih 860 lebar, pen melukis ikut susunan. Siap melukis sebelum babak tamat, dan label mesti keluar masa ia disebut.
- `putih(s, y, tinggi)`: kad putih kosong untuk foto sahaja. `foto(e, fail, x, y, w, h, masa, {pos, r})`: masa `null` = terus ada.
- `s.stamp(teks, x, y, masa, sudut, saiz)`: cop. `kadNama(s, {t, tb, nama, gelaran, baris, telefon, nota, butang})`: kad hujung.
- Warna label ikut tema: `col:PEN`, bukan kod warna.
- Lukisan siap dalam `lukisan.js`: orang, kepala, badan, bangunan, kad, mangkuk, bakteria, sitrus, biji, tandas, pinggan, makanan, daun, anak (panah). `R()` kotak, `O()` bulat, `T(x,y,skala,[...])` alih.
- Saat 0 mesti dah ada tajuk + gambar (thumbnail), jadi guna masa `-1` dalam babak pertama.
- Kawasan y 1440 ke bawah milik subtitle dan disclaimer.

## Gambar

- Dia suka **gambar sebenar** untuk produk dan makanan; lukisan untuk konsep (badan, masa, perbandingan).
- Produk: gambar rasmi dari page jenama. Pastikan pek sama dengan yang dijual di Malaysia. Latar putih elok atas kad putih.
- Makanan: gambar dia sendiri paling bagus. Kalau tiada, Wikimedia Commons: CC0 atau CC BY sahaja (elak SA, NC, ND). Minta perlahan, ikut `retry-after`. Tulis kredit dalam `KREDIT.md` dan bagi baris kredit untuk caption.

## Sebelum post

- Amway: organic sahaja, tiada claim penyakit, sebut yang dia jual Amway (dalam video atau caption). Iklan suplemen di Malaysia ada nombor kelulusan KKLIU; ingatkan dia semak dengan Amway dulu.
- Nombor telefon dan gambar muka jangan masuk git. Dalam contoh, tulis `01X-XXX XXXX`.
- Di cloud, salinan hilang bila sesi tamat: suruh dia download, atau ikut `docs/claude/simpan-video.md`.
