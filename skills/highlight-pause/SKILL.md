---
name: highlight-pause
description: GAYA BRAND dia, default untuk edit semua reel orang bercakap, gaya "V5" (dikunci 30 Dis 2026 pada reel AmCELL kopi petang, asal rujukan iklan REVENGE TRADE) - orang bercakap 9:16 yang berhenti sekejap pada point penting, zoom hentak tepat pada kata kunci, tajuk 2 baris putih + emas di atas kepala, subtitle Montserrat dengan kata kunci emas, bilik digelapkan ala sinematik, light leak merah-oren antara babak, B-roll motion graphics hitam-emas, muzik tegang jadi ceria dan SFX yang semuanya dijana kod (bebas hak cipta). Suara dipotong hanya di titik senyap dan disemak automatik. Tiada cut-out badan. Python + ffmpeg + Chrome, satu fail reel.json. Guna bila dia minta edit reel talking head tanpa sebut gaya lain, atau kata "gaya brand aku", "gaya V5", "gaya AmCELL", "gaya revenge trade", "highlight pause", "talent pause kejap", "zoom dekat point", "/highlight-pause", atau nak iklan / soft-sell talking head yang dramatik.
---

# highlight-pause (gaya V5)

Rujukan siap: `D:\Video\content-jadyn\amcell-kopi-petang.mp4`. Config sebenar: `examples/amcell_v5.json` + `examples/amcell_v5.words.json`.

**Ini gaya brand dia** (`skills/brand-style/brand/v5/STYLE.md`): rupa video. **Bukan `edit-jadyn`** (rupa Jadyn, hanya bila dia sebut) dan bukan `content-jadyn` (cara buat content: format, script, shot list). Script dari `content-jadyn` tetap diedit guna skill ni; jangan campur fon, tajuk 3 lapis atau subtitle Jadyn. Folder bernama `content-jadyn` dalam D: cuma lokasi fail lama.

## Rupa

| Elemen | Nilai |
|---|---|
| Pause highlight | 0.4-1.0 s, footage sebenar diperlahankan (v 0.3-0.8); bunyi bilik SATU aras sepanjang reel (desis klip dibersihkan); muzik turun maks 2.5 dB, landai |
| Zoom point | 1.09-1.20, hentak 0.2 s dengan terlajak sikit, kemudian merangkak. Footage sahaja, tajuk tak ikut |
| Tajuk | Montserrat 900, baris 1 putih (y 300), baris 2 emas (y 492), kabur→tajam 0.24 s pada masa disebut; potong merah untuk "STOP ..." |
| Subtitle | Montserrat 700 66 px, y 1592, 2-4 perkataan terkumpul ikut sebutan, kata kunci emas |
| Cahaya | tengah terang, atas dan tepi gelap, TETAP (tak ikut badan); `merah` untuk saat masalah |
| Light leak | merah-oren 0.5 s, hanya pada pertukaran babak |
| B-roll | hitam-emas, setiap 5-10 s, mula tepat pada perkataan berkaitan |
| Bunyi | muzik 92 BPM, tegang → ceria pada `jatuh` (saat solusi keluar), RATA sepanjang orang bercakap (jangan naik turun di jeda: dia tolak 30 Dis); SFX lembut; suara mesti di depan: muzik ~17 dB dan SFX jelas di bawah suara pada setiap perkataan |

## Peraturan (dari pembetulan dia, jangan langgar)

1. **Tiada masking / cut-out orang.** V3 ditolak: tepi badan nampak berbulu dan herot.
2. **Potong suara di titik senyap sahaja**, jangan tengah sebutan (blip). `potong.py` ukur sendiri; mesti `bermasalah: 0`. Masa tamat perkataan dari Whisper TAK boleh dipercayai untuk memotong. Jangan potong kalau tak perlu.
3. **Kekalkan tempo suara asal.** Versi dilajukan (V6) tak dipilih. Laju hanya kalau dia minta.
4. **Zoom pada kata yang dia nak tekankan**, bukan setiap ayat. Pause 4-8 kali seminit, hanya pada point.
5. Tajuk atas kepala, subtitle bawah muka. Kalau subtitle bertindih benda di tangan masa zoom, ubah `subtitle_y` atau `titik_zoom`.
6. Satu sampel dulu, tunggu OK. Footage dia sendiri; tiada stok untuk vlog peribadi.
7. Tiada angka, testimoni atau dakwaan rekaan dalam tajuk / B-roll. Graf tanpa data sebenar kekal berlabel "ilustrasi". Amway: organic sahaja, dakwaan ikut bahan rasmi, gambar produk jangan masuk repo.
8. Muzik dijana kod. Kalau nak lagu lain, dia bagi fail yang dia ada lesen.

## Cara guna

`PY` = `~/.claude/skills/video-effect/.venv/Scripts/python.exe`, `K` = folder `scripts` skill ni. Buat folder kerja `D:\CLAUDE\kerja\<projek>\` dan jalankan semua dari situ.

1. Tulis `reel.json` dengan `clips` sahaja, kemudian `PY K/reel.py transkrip`. Keluar `words.txt` (semua perkataan + saat) dan `words.json`.
2. Pilih take terbaik, tulis `segs`. Edit `words.json`: tinggalkan perkataan yang dipakai sahaja **ikut susunan segs**, betulkan ejaan. Dua perkataan yang disebut rapat boleh digabung ("yang jenis").
3. `PY K/reel.py potong`. Kalau ada `SEMAK`, alih julat `in` / `out` ke jeda berdekatan dan ulang.
4. Tulis tajuk, subtitle, zoom, kilat, B-roll, muzik.
5. `PY K/reel.py still 1.5,"211:13.4","geng<+0.2"` (selepas `reel.py broll` kalau ada B-roll): tengok `still.jpg`, betulkan.
6. `PY K/reel.py semua SAMPEL-<nama>.mp4`. Reel 42 s ambil ~5 minit, jadi jalankan di latar belakang. Berhenti sendiri kalau ada sambungan bermasalah; di hujung ia semak decode, jumlah frame dan LUFS (-14).
7. Tengok frame setiap tajuk / zoom / B-roll, kemudian hantar sampel. Beritahu dia yang Claude tak boleh dengar: minta dia dengar sambungan dan muzik.

Ubah satu bahagian sahaja: `reel.py broll`, `reel.py bunyi`, `reel.py render out.mp4`.

## reel.json

**Masa** boleh ditulis `"211:13.38"` (saat dalam klip sumber; ikut sendiri bila potongan berubah), `"geng<"` / `"geng>"` (mula / tamat pause), `"akhir"` (tamat footage), semua boleh `+0.2` / `-0.2`. Nombor biasa = saat dalam video siap. Kalau saat klip yang sama dipakai dua kali, guna nombor biasa.

| Medan | Isi |
|---|---|
| `clips` | `{id: {path, muka:[x,y] 0-1, besar:1.06, grade:"filter ffmpeg"}}`. Sumber menegak 9:16 |
| `segs` | `{clip, in, out}`: nombor (cari ±) atau julat `[a,b]` dalam jeda. `{pause:"nama", a, b, v, music}`: a-b = footage tanpa cakap, panjang = (b-a)/v |
| `tajuk` | `{l1:[teks,masa], l2:[teks,masa], e:tamat, potong:masa garis merah, anak_panah:1 (CTA bio), hentak:0-1, y:[300,492] (naikkan, cth. [225,395], kalau baris 2 kena rambut)}` |
| `subtitle` | kumpulan dipisah `\|`; `*` = emas, `_` = perkataan yang bergabung dalam words.json, `~` = langkau satu perkataan (dah ada dalam tajuk). Mesti meliputi semua perkataan |
| `zoom` | `[mula, tamat, besar, dari?]`; `dari` = zoom sedia ada kalau bersambung |
| `kilat`, `merah` | masa light leak; `[mula, tamat]` rona merah |
| `titik_zoom`, `cahaya`, `subtitle_y`, `subtitle_saiz` | `[640,600]`, `[.54,.60]`, 1592, 66 |
| `broll` | `{n, s, e, babak, o}` atau `{n, s, e, fail, dari}` untuk klip sendiri. `e:"tamat"` + `penutup` (saat) = kad akhir selepas footage |
| `gambar` | `{nama: path}` untuk babak produk / foto / penutup |
| `muzik` | `{bpm, jatuh, aras:-29, duck:5, sfx_had:-23, sfx_duck:8, mati:1}` |
| `sfx` | tambahan: `[nama, masa, kuat, argumen...]`: whoosh(saat,lo,hi), boom(saat,hz), riser(saat), pop(hz), down, shim, swipe, glug, heart(tamat). SFX tajuk / zoom / kilat automatik (`sfx_auto:false` untuk tutup) |

**Babak B-roll** (`o`): `banding` {l1,l2,label,bar1,bar2,nota}: cawan susut lawan bar kekal; `denyut` {l1,l2,t2}: jantung; `graf` {tajuk,l1,l2,jatuh,t2}: naik lalu jatuh; `produk` {l1,l2,gambar,potong,gambar2,potong2,dedah}: dedah produk, `dedah` = saat gelap sebelum keluar (mula B-roll `dedah` saat sebelum pause habis); `foto` {gambar} segi empat sama; `penutup` {teks,gambar}. Saiz teks `s1` / `s2`. Babak baru: tulis `S.nama=(t,d,o)=>{...}` dalam `broll/scenes.js` folder projek.

## Kalau silap

- `subtitle tak padan words.json`: kiraan atau susunan perkataan tak sama.
- `B-roll kurang frame`: potongan dah berubah, jalankan `reel.py broll` semula.
- Chrome tak jumpa: set env `CHROME`.
- Epidemic Sound tak boleh dimuat turun untuk akaun dia; jangan guna pratonton.
