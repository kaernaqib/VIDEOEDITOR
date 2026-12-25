---
name: video-editor
description: Edit satu video bercakap (talking head) dari rakaman mentah sampai siap 9:16 dengan tiga tempat semakan - rough cut atas timeline, storyboard, dan editor ikut beat - di mana tukar satu beat cuma render beat tu sahaja. Guna bila dia kata "video editor", "rough cut", "potong senyap / ayat berulang", "storyboard dulu", "edit ikut beat", "tukar beat 3", atau hantar rakaman mentah dan nak motion graphics HyperFrames. Bukan untuk vlog tanpa orang bercakap (beat-montage) atau klip kempen (clipper-agent).
---

# Video editor: rough cut → storyboard → beat

Ikut aliran dalam reel "How to build your own Claude video editor" (5 prompt asal: `references/prompts.md`). Kod dibina sendiri dalam repo ni.

Balas BM santai dan ringkas. Peraturan dalam `CLAUDE.md` (satu sampel dulu, subtitle bawah muka, tiada B-roll stok untuk vlog peribadi, tempat simpan video) menang atas fail ni. **Jangan sentuh video asal.**

`E` = `python <folder skill>/scripts/editor.py`. Perlu ffmpeg, Node 22.19+, `faster-whisper`, dan skill `hyperframes` di sebelah folder ni. `E doctor` untuk semak; beritahu dia apa yang tiada, kemudian pasang.

Folder projek = folder kerja (`D:\CLAUDE\kerja\<projek>\` di PC, scratchpad di cloud), bukan dalam repo.

## Tiga pintu
Berhenti dan tunggu dia OK di setiap satu: **rough cut**, **storyboard**, **video akhir**. `render` menolak selagi dua yang pertama belum lulus. `--force` untuk ujian sahaja, bukan untuk langkau dia. Jangan tulis `approved: true` sendiri kecuali dia dah kata OK dalam chat.

## 1. Setup
`E init <projek> [--template nama]` buat `raw/`, `references/`, `b-roll/`, `style.css`.

## 2. Rough cut
1. `E transcribe <projek> <video> --lang ms` (model lebih tepat: `--model medium`). Betulkan ejaan nama dalam `words.json`; jangan ubah masa.
2. `E roughcut <projek>` buang senyap, filler dan ayat diulang (simpan take terakhir) → `cuts.json`. Baca senarai yang dicetak lawan transkrip: heuristik boleh silap dengan ayat yang sengaja diulang dan tak kesan ayat yang ditukar perkataan. Baiki `keep` / `unsure` dalam `cuts.json`. `segments` mesti sambung-menyambung dari 0 sampai `dur`.
3. Tunjuk halaman `cut` (lihat bawah). Beritahu bahagian yang kau tak pasti.

## 3. Storyboard (serentak dengan langkah 2)
Tulis `beats.json`, satu idea satu beat (biasanya 2-8 saat):
```json
{"approved": false, "beats": [
 {"id": "tools", "first": "kita perlu empat tool", "layout": "split",
  "visual": "4 kad tool", "motion": "kad pop ikut sebutan", "needs": ""}]}
```
- `first`: beberapa perkataan pertama beat, sebiji macam transkrip. Masa dikira dari sini, jadi beat ikut bila potongan berubah.
- `layout`: `split` (grafik atas 1080x900, muka bawah), `full` (muka penuh; landskap dapat latar blur), `graphic` (tiada muka).
- `needs`: apa yang dia kena bagi. Pilihan: `focus` [x,y] 0-1 untuk crop muka, `captions: false`, `still_at` (saat).

Tulis `beats/<id>/graphic.html` (serpihan HTML + `<style>`, id unik) **tanpa animasi dulu**. `E stills <projek>` → tengok gambar dalam `stills/` sendiri → tunjuk halaman `board`. Jangan animasi sebelum dia OK.

## 4. Editor
1. Lepas OK, tambah animasi dalam `graphic.html`. Dah tersedia: `tl` (timeline GSAP, jangan buat baru), `D` (panjang beat), `at("perkataan", n)` (saat perkataan tu disebut). Media letak dalam `beats/<id>/assets/`, laluan `assets/x.png`. Peraturan HyperFrames terpakai: tiada `Date.now`, timer, `repeat: -1` atau CSS `transform` pada benda yang GSAP gerakkan. `index.html` dijana: jangan ubah.
2. `E render <projek>` render beat yang berubah sahaja, cantum, -14 LUFS, dan gagal kalau bilangan frame atau bunyi lari pada sambungan. `--quality draft` untuk cepat, `delivery` untuk final.
3. Tengok frame dari setiap beat sebelum tunjuk: muka tertutup? teks terkeluar?
4. Tunjuk halaman `edit`. Dia tulis nota ikut beat → `notes.json`. Ubah beat tu sahaja, `E render <projek>` lagi, tanda `done: true`, tunjuk semula.

Kosongkan `needs` dan `note` yang dah selesai.

**Lagu + SFX (pilihan):** `audio.json` dalam projek, dicampur setiap kali cantum (tukar bunyi tak render semula gambar):
```json
{"music": {"file": "audio/lagu.wav", "under": 11, "duck": 4, "fade_out": 0.5},
 "sfx": [{"beat": "buat", "file": "audio/impact.mp3", "word": "dulu", "n": 1, "offset": 0.1, "db": -13}]}
```
- `under` = berapa LU lagu bawah suara, `duck` = turun lagi berapa dB masa dia bercakap. `db` = puncak SFX (-13 kuat, -21 halus). SFX jatuh ikut puncak bunyi; `"align": "start"` untuk bunyi panjang macam pen. Tanpa `word` = mula beat.
- SFX: jana dengan ElevenLabs `POST /v1/sound-generation` (pilihan pertama; dia kata SFX pustaka "tak cun", 25 Dis). Hentaman yang dijana hampir semuanya bass, tak bunyi di speaker phone: gabung dengan lapisan "clap" / "slam" yang di-highpass 300 Hz, dan ukur tahap SFX lawan suara selepas highpass 250 Hz. Transkrip semula hasil akhir untuk pastikan SFX tak makan perkataan. Sandaran: `../media-use/audio/assets/sfx/` (lesen Pixabay). Lagu: fail dia sendiri, atau jana dengan kod dalam repo. Jangan guna fail preview Epidemic Sound (tak berlesen).

## Cara tunjuk halaman (`cut`, `board`, `edit`)
- **PC:** `E serve <projek>` di latar belakang, beri `http://localhost:5188/cut` (`/board`, `/edit`). Simpan terus ke fail. Hentikan server bila habis.
- **Cloud / phone:** `E page <projek> cut` buat satu HTML siap video 480p. Terbitkan sebagai Artifact (peribadi). Dia tekan Simpan / OK, salin teks, tampal dalam chat → simpan ke fail → `E apply <projek> fail.json`. Video panjang tak muat satu halaman: guna PC.

## 5. Templat
Lepas video akhir lulus, tanya: nak simpan gaya ni (fon, warna, caption, gerakan) sebagai templat? Kalau ya: `E template <projek> <nama> [id beat ...]`, kemudian `init --template <nama>`.
