# Susun Klip dari Google Drive (sesi cloud)

Untuk bila dia letak footage dalam Google Drive dan buka Claude dari phone / device lain (claude.ai/code, container Linux, tiada D: atau G:). Sesi local di PC pun boleh guna cara ni.

Susun Klip: https://claude.ai/artifact/U4ZW7AYfZRFRzamG6KkYKN · Agent Studio: https://claude.ai/artifact/KaAo8haEaqFCnNngfYV4WR

## Syarat

- Folder Drive dikongsi **"Anyone with the link"** (gdown tak boleh baca fail peribadi).
- Subfolder pun dimuat turun sekali (laluan disimpan dalam nama klip). gdown lama hadkan 50 fail satu folder (versi 6.x yang diuji baca 80); kalau ada amaran 50 fail: senaraikan folder dengan connector Google Drive (`search_files`, parent = id folder), tulis `files.json` `[{"id","name"}]`, dan guna `--list files.json`.
- Sesi cloud bermula kosong: footage asal dimuat turun semula setiap sesi. Masa render, ambil klip yang dipakai dalam timeline sahaja (`fetch --timeline`).

- **Gambar** (jpg, png, heic, webp) pun diambil. Setiap gambar jadi preview "video pegun" 8 s (`"kind": "photo"`): dalam Susun Klip label FOTO, ditambah 3 s, boleh trim sampai 8 s. Masa render, `render_timeline.py` guna gambar asal (tegak ikut EXIF, HEIC melalui pillow-heif) dengan zoom perlahan. Skill gaya lain: anggap klip `photo` sebagai gambar pegun, bukan video.
- Fail sampah macOS (`._IMG.MOV`) diabaikan.

## Aliran dalam chat cloud

1. Dia tampal arahan "Cadang video" + link Drive (salin dari kad Agent Studio, atau taip sendiri). Buat bahagian 1, kemudian `suggest` ikut PECAH.md. Kalau kad belum ada, buat kad dulu.
2. Dia tanda video dan beritahu dalam chat. Edit dan render SATU sampel ikut bahagian 2, tulis doc editor ikut EDITOR.md.
3. Dia pinda dalam Susun Klip, kemudian taip **"pindaan <projek>"** atau **"lulus <projek>"** dalam chat cloud ni. Butang dalam halaman mungkin hantar komen ke chat PC, jadi jangan tunggu komen: baca terus `timelines/<projek>` (`status`, `changes`, `note`). Semak `draft.at` dulu: kalau lebih baru dari `sentAt`, chat lain dah siapkan.

## 1. Sediakan footage (komen `[Agent Studio · Sediakan Susun Klip]` dengan "link Google Drive")

```bash
PY=$(bash tools/susun-klip/cloud_setup.sh)
W=$HOME/kerja/<key>            # cloud. Di PC: D:/CLAUDE/kerja/<key>/susun
$PY tools/susun-klip/prep_footage.py ingest --drive "<link folder>" --work $W --title "<tajuk>" [--list files.json]
```

Output: `$W/library.json` (url kosong), `$W/uploads.json`, `$W/sprite.jpg`, `$W/proxy/cNNN.mp4` (360p), dan ringkasan JSON (bilangan klip, fail rosak, MB).

2. Muat naik `uploads.json` ke Susun Klip dengan `upload_asset` (slug `U4ZW7AYfZRFRzamG6KkYKN`, 10 fail satu panggilan, path penuh). Tulis `{ "sprite.jpg": url, "proxy/c000.mp4": url, ... }` ke `$W/urls.json`.
3. `$PY tools/susun-klip/prep_footage.py finalize --work $W --urls $W/urls.json` (mesti `"ok": true`).
4. `db_write` Susun Klip `library/<key>` = isi `library.json` (ada `source.type = "gdrive"` dan `gid` setiap klip, untuk render kemudian).
5. Agent Studio `projects/<id>`: `susun = <key>`, `susunStatus` ("N video dari Drive, M rosak"). Balas dalam thread komen.

## 2. Render projek editor (`"edit": 1`: pindaan, lulus, sampel baru)

Diuji 24 Dis 2026 dengan `lata-perangin-r02` (di PC, fail dari Drive, tanpa D:). `render_edit.py` diuji dalam container Linux 25 Dis (footage ujian).

1. Ambil data dengan `as_file: true` dan salin ke folder kerja: `db_get timelines/<projek>` → `tl.json`, `db_get library/<key>` → `lib.json` (kalau `library/<projek>` cuma ada `alias`, ambil library alias tu), `db_list music` → `songs.json`. Skrip baca fail tu terus.
2. Lagu: `music/<id>.url` = `/_blob/<opaque_id>`. Ambil dengan `read_asset` (slug Susun Klip, `max_bytes` 4194304) dan salin jadi `song.mp4`. Jalan untuk semua lagu, tanpa D: atau Drive.
3. Render:

```bash
PY=$(bash tools/susun-klip/cloud_setup.sh)
W=$HOME/kerja/<key>
$PY tools/susun-klip/prep_footage.py fetch --lib $W/lib.json --timeline $W/tl.json --dest $W/src
$PY tools/susun-klip/render_edit.py check  $W/tl.json $W/lib.json $W/songs.json
$PY tools/susun-klip/render_edit.py render $W/tl.json $W/lib.json $W/songs.json $W/out.mp4 --folder $W/src --song $W/song.mp4 --draft
```

4. Tengok contact sheet, buat salinan 540p bawah 8 MB, `upload_asset`, tulis `draft` + `base` ikut EDITOR.md. Bila lulus, buang `--draft` dan ikut bahagian 3.

Pindaan seterusnya dalam sesi yang sama cuma render bahagian yang berubah (`$W/_cache`). Container baru = cache kosong, render pertama penuh semula.

Lagu baru untuk projek: tambah `music/<id>` + asset macam yang sedia ada. Render makan masa: jalankan di latar belakang.

## 2b. Projek lama (tiada `edit`: dia tekan Edit dalam Susun Klip)

```bash
PY=$(bash tools/susun-klip/cloud_setup.sh)
# db_get library/<key> -> lib.json, timelines/<projek> -> tl.json
$PY tools/susun-klip/prep_footage.py fetch --lib lib.json --timeline tl.json --dest $HOME/kerja/<key>/src
```

Kemudian edit guna skill gaya yang dipilih (beat-montage, cinematic-quote, ...) dengan `footage` = folder yang `fetch` cetak, atau `render_timeline.py tl.json lib.json out.mp4 --draft --folder <folder>`. Fon diambil dari `assets/fonts/` dalam repo bila D: tiada (atau env `VE_FONTS`).

Skill yang dah boleh baca fon tanpa D:: `beat-montage` (montage.py), `cinematic-quote`, `render_timeline.py`. Skill lain (cinematic-text, motion-broll-reel, poster-frame-reel) masih guna `D:\CLAUDE\kerja\_fonts`, `_icons`, `_sfx`: render di PC, atau tukar laluan dulu.

## 3. Hasil

- Draf 720p: muat naik sebagai asset Susun Klip, tulis `timelines/<projek>.draft` macam biasa.
- Final dari cloud tak boleh masuk `D:\Video`. Terus lepas lulus, muat naik fail penuh ke storan Zernio (`media_get_media_presigned_url` + PUT), tulis `publicUrl` ke `projects/<id>.mediaUrl`, dan `draft {final: true, ...}` ke timeline (tanpa `file`). Container cloud hilang bila sesi tamat, jadi jangan tangguh. Kalau connector Zernio tiada dalam sesi, beritahu dia; jangan kata final dah siap dipost.
- URL storan Zernio yang ada `/temp/` mungkin tamat tempoh: kalau post jauh hari, semak pautan masih hidup sebelum post.
- Jangan simpan video dalam Drive kecuali dia minta.
- Bila dia buka sesi PC kemudian, final boleh dirender semula di PC dan disalin ke `D:\Video\<projek>\`.
