---
name: color-grade
description: Colour grading video ikut aliran kerja colorist (5 video YouTube, senarai dalam references/teori.md) - betulkan warna dahulu (white balance, exposure, hitam / putih, samakan shot), kemudian beri look (natural, clean, teal-orange, warm-film, moody, golden, forest, dense-film, bw, atau LUT sendiri) pada kekuatan 25-50%, jaga warna kulit, tambah glow / grain / vignette, dan semak dengan scope (RGB parade + vectorscope). Terima Rec.709, HDR iPhone (HLG) dan LOG (S-Log3, Apple Log, V-Log, atau LUT rasmi kamera). Keluar MP4 dan fail .cube untuk CapCut / DaVinci / Premiere. Guna bila orang tu kata "colour grading", "color grade", "grade video", "betulkan warna", "warna pucat / kuning / biru", "bagi nampak cinematic", "teal and orange", "samakan warna klip", "tukar warna baju", "satu warna je menyerlah", "film look", "tiru warna video ni", "buat macam reference ni", "LUT", "S-Log", "D-Log", "/color-grade", atau bila footage dari beberapa kamera nampak tak sama.
---

# color-grade

Balas dalam BM santai. Buat kerja untuk dia; dia cuma pilih look.

`PY` = Python dengan numpy + pillow (PC: venv video-effect; cloud: output `bash tools/susun-klip/cloud_setup.sh`). ffmpeg mesti ada.

## Aliran (urutan ni penting)

1. **Ukur**: `PY scripts/grade.py check KLIP --out DIR`. Baca JSON dan **tengok** `*_scope.jpg` (asal, dibetulkan, look; parade dan vectorscope di bawah).
2. **Pilih look**: `PY scripts/grade.py looks KLIP --at SAAT --out DIR` buat satu gambar dengan semua look. Hantar pada dia, cadangkan satu.
3. **Satu sampel dulu**: `PY scripts/grade.py run KLIP --look forest --ss 10 --t 6 --out DIR`. Tunggu dia OK, baru render penuh / semua.
4. **Render**: buang `--ss --t`. Beberapa klip boleh dalam satu arahan.

Output pergi ke folder kerja (`D:\CLAUDE\kerja\<projek>\`). Skrip enggan tindih footage asal.

## Letak grade di mana

- **Terbaik: footage mentah, sebelum edit.** `run *.MOV --keep-name --out graded/`, kemudian render dengan `--folder graded` (Susun Klip `render_edit.py`) dan `grade: "none"`. Masa klip tak berubah, jadi titik potong kekal.
- **Video dah siap potong:** guna `--shots`. Setiap shot dibetulkan sendiri. Teks yang dah terbakar dalam video ikut berubah warna, jadi minta versi tanpa teks kalau ada.
- **Jangan grade dua kali.** Skill lain ada grade sendiri: `cinematic-quote` (`"grade": "none"`), Susun Klip (`"none"`), `poster-frame-reel` (`"grade": "null"`), `beat-montage` (tambah contrast + saturation sikit, tetap).
- **CapCut / DaVinci / Premiere:** `lut KLIP --look X` keluarkan `.cube`. LUT dah masuk pembetulan klip tu dan kekuatan look, jadi pasang pada 100% dan pada klip tu sahaja. LUT tak boleh bawa glow, grain atau vignette; tambah dalam app.

## Pilih look

| Footage | Look | Catatan |
|---|---|---|
| Vlog biasa, tak pasti | `natural` | kontras dan tepu sedikit |
| Talking head, The Rollers, Amway | `clean` | kulit natural, latar tenang |
| Hutan, air terjun | `forest` | hijau neon jadi olive, tanah dan kulit kekal |
| Bandar, malam, aksi | `teal-orange` | bayang teal, highlight hangat |
| Nostalgia, cerita | `warm-film` | hitam diangkat, highlight krim |
| "Film look", pekat dan redup | `dense-film` | highlight ditekan, warna padat; sedap dengan `--pop` |
| Hujan, sedih, serius | `moody` | tepu rendah, gelap |
| Senja, pagi | `golden` + `--wb 0.2` | jangan buang kuning semula jadi |
| Ayat reflektif | `bw` | sentiasa hitam putih penuh, kekuatan cuma ubah kontras |

Kekuatan asal 0.4. **Kekal 0.25-0.5**: silap biasa ialah look terlalu kuat.

## Tiru warna video rujukan

1. Dapatkan rujukan sebagai fail (Drive, muat naik) atau screenshot. Beberapa rujukan gaya sama boleh sekali: lebih tepat.
2. `PY scripts/grade.py learn RUJUKAN --name bali-senja --for KLIP_DIA --out DIR` (tambah `--shots` kalau klip dah siap potong, `--skin x,y,w,h` kalau ada muka).
3. **Tengok** `bali-senja_tiru.jpg` (rujukan, asal, hasil). Hantar pada dia.
4. Dia OK: `run ... --look bali-senja`. Kekuatan asal 0.85, sebab ini ukuran sebenar rujukan; turunkan ke 0.5-0.7 kalau berat.

- Look disimpan dalam `looks/<nama>.json` dan boleh dipakai pada semua video dia. Commit bila dia dah lulus. Tala tangan terus dalam JSON kalau perlu; `--replace` untuk belajar semula.
- **Sentiasa guna `--for`** kalau ada footage. Tanpanya skrip bandingkan dengan footage "biasa" rekaan, dan ralat lebih besar.
- Ditiru: hitam / putih, lengkung cerah (separuh di midtone), warna bayang / tengah / highlight, tepu, hue daun dan langit. **Tak ditiru**: glow, grain, vignette (tambah sendiri dengan mata), lampu, lokasi.
- Skrip tak boleh bezakan grade dengan warna babak: rujukan berdinding oren akan bagi rasa oren. Pilih rujukan yang babaknya dekat dengan footage dia, dan buang shot yang pelik.
- `jarak_selepas` patut jauh lebih kecil dari `jarak_sebelum`, tapi mata yang menentukan. Baca `amaran`.
- Bukan `--match`: tu untuk samakan dua kamera dalam babak yang sama.

## Pelarasan

- Muka penting: beri kotak muka `--skin x,y,w,h` (0-1, pipi / dahi, bukan topi atau baju). Hue kulit ditarik ke garisan kulit (123°), dan langit cerah tak menggelapkan muka. **Jangan cerahkan atau putihkan kulit orang**; hue sahaja.
- Dua kamera / dua angle: grade satu klip rujukan, kemudian `--match RUJUKAN` pada yang lain. Hanya untuk babak yang sama; babak lain cahaya memang berbeza. Rujukan yang ada warna look akan memindahkan warna tu juga, jadi guna rujukan dengan `--look none`.
- Lampu tungsten, lilin, neon, senja: `--wb 0.2` atau `0`.
- Tangan: `--temp` (+ hangat), `--tint` (+ magenta), `--contrast` (paksi middle gray, cerah keseluruhan tak lari). Mula dengan 0.1-0.3.
- `--exposure` dalam stop. Nampak nipis / murah? Cuba `-0.2` hingga `-0.4`, gambar gelap sikit nampak lebih kaya. Jangan kalau muka dah gelap.
- `--sat 0.2` = tepu cara filem (makin pekat makin gelap, tak jadi neon). `--vibrance 0.2` = angkat warna pudar sahaja.
- Bayang lembut "milky": `--highlights -0.4 --shadows 0.3 --contrast 0.2`.
- Satu warna mengganggu (baju, papan tanda, rumput): `--slice "hijau:hue=-15,sat=-0.3"`. Boleh ulang. Ia kena semua benda warna tu dalam frame, bukan satu objek.
- Satu warna menyerlah, lain redup: `--pop merah`. Sesuai kalau subjek pakai warna tu; kulit dijaga.
- LUT yang dia beli / muat turun: `--look-lut fail.cube`. Mesti LUT kreatif **Rec.709**. LUT "S-Log3 ke 709" masuk `--input-lut`.
- `--glow`, `--grain`, `--vignette` ikut look; `0` untuk tutup. Grain automatik kurang di midtone (muka kekal bersih), lebih di bayang dan highlight. Close-up boleh lebih (`--grain 6`), wide kurang (`--grain 2`), sebab detail kecil cepat rosak bila TikTok / IG mampatkan.

## LOG dan HDR

HLG / PQ dikenal sendiri. **LOG tak boleh dikenal dengan pasti**, tanya dia atau semak metadata kamera:
`--input slog3` (S-Gamut3.Cine), `applelog`, `vlog`. DJI D-Log M tiada formula awam: muat turun LUT rasmi DJI dan guna `--input-lut fail.cube`. Klip kelabu + 10-bit akan keluar amaran.
Dengan `--input`, white balance dan exposure auto dibuat dalam cahaya linear **sebelum** convert, jadi LOG yang terlebih dedah 1-2 stop boleh ditarik balik. Dengan `--input-lut`, pembetulan dibuat selepas LUT, jadi highlight kurang boleh dikejar.
Rakam baru: LOG boleh terlebih dedah +1.4 hingga +1.7 stop (bayang lebih bersih). **Rec.709 jangan**, highlight terus terbakar. LOG perlu 10-bit dan exposure betul. Kalau tak nak susah, Rec.709 dengan white balance terkunci dah cukup untuk Reels.

## Baca scope

- **Parade**: atas = putih, bawah = hitam. Merah, hijau, biru patut lebih kurang sama tinggi pada benda putih / kelabu. Rata di atas = terbakar, tak boleh diselamatkan.
- **Vectorscope**: jauh dari tengah = tepu. Kulit patut duduk pada garisan oren, semua tona kulit.
- Tiada benda kelabu dalam frame (hutan, dinding warna)? Beri `--skin`: white balance ikut garisan kulit.
- `amaran` dalam JSON: baca semuanya. Clipping bertambah = turunkan strength / contrast.

## Semak sebelum hantar

Contact sheet sebelum / selepas (1 fps). Kulit masih macam orang? Putih masih putih? Shot sebelah-menyebelah sepadan? Ada shot yang tiba-tiba lain warna (whip pan atau flash boleh terbaca sebagai potongan dalam `--shots`)?

Rujukan teori ringkas: `references/teori.md`. Look baru: tambah satu entri dalam `LOOKS` (`grade.py`), kemudian jalankan `looks` pada muka dan pada pemandangan.
