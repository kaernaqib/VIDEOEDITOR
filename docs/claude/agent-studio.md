# Agent Studio: butiran penuh

- `tools/agent-studio/index.html`: salinan Agent Studio (https://claude.ai/artifact/KaAo8haEaqFCnNngfYV4WR), dashboard pusat. Video Agent ikut pipeline: Kumpul footage → Transkrip & pecah → Render & gaya → Semak → Final di D: → Posted. Data video dalam db `projects` (medan series, review, source, finalDir, length). Kemas kini status reel dengan ArtifactData, bukan republish. Butang "Hantar ke Claude" dalam drawer video/tugas hantar arahan sebagai komen artifact (capability `comments`) ke sesi Claude yang memantau artifact tu: dalam chat baru, mula pantau Agent Studio dengan ArtifactComments supaya arahan sampai, dan balas dalam thread komen tu. Dropdown folder footage dibaca dari `settings/main.folders`: bila dia kata ada folder baru, jalankan `tools/agent-studio/scan_footage.py D:/` (PYTHONIOENCODING=utf-8) dan update `folders` + `foldersAt`. Lepas render reel: buat salinan preview 540p bawah 8 MB (9 Dis, jimat storan asset 1 GB: `ffmpeg -i in.mp4 -vf scale=540:-2 -c:v libx264 -preset veryfast -crf 30 -maxrate 1M -bufsize 2M -c:a aac -b:a 64k -movflags +faststart out.mp4`; naikkan crf kalau masih lebih 8 MB), buang preview reel yang dah posted bila storan sempit, muat naik ke asset store studio (Artifact asset:true) dan tulis url ke `projects/<id>.preview`. Workflow post: Lulus (dia tekan) → "Jana 3 caption" (Claude tulis medan `captions` [A hook, B pendek, C cerita] dan `capPick` null, JANGAN tulis `caption`; dia pilih satu dan ia masuk ke `caption`) → pilih akaun Zernio (`settings/main.zernio`) → "Post guna Zernio": guna `projects/<id>.mediaUrl` kalau ada, kalau tak upload fail final penuh via presigned URL (lihat "Simpan video": fail final mesti dah wujud sejak lulus), SAHKAN dengan dia (akaun, caption, masa) sebelum posts_create, kemudian set stage `posted` + `posts`. Akaun Zernio 1 yang bersambung ialah IG + TikTok @therollersmy (dulu @firaworldwide / @firaindicator): jangan post vlog peribadi ke situ tanpa dia sahkan. Kalau ubah dashboard, terbitkan ke url sama dan salin balik ke sini. Halaman `#audio` ("Pustaka Audio", 7 Dis): lagu untuk reel dalam db `audio/<id>` (title, artist, url, duration, localFile); fail asal `.m4a` di `D:\CLAUDE\kerja\_audio\`. Asset store tak terima audio (.m4a/.mp3) atau MP4 tanpa video, jadi audio dibalut dalam MP4 dengan video hitam 64x64 1 fps sebelum `upload_asset` (salin ke scratchpad dulu: D: tak boleh dilampir terus). Borang "Tambah audio" hantar komen `[Agent Studio · Pustaka Audio · Tambah]`: buat terus dalam sesi pemantau.

## Peraturan komen dan kad

- **Resit hantaran (11 Dis).** Setiap komen dari Agent Studio ada baris `Ref: inbox/<id>`. SEBAIK terima komen, sebelum buat kerja: ArtifactData / `db_write` merge `inbox/<id>` = `{status: "diterima", receivedAt: <ms>}` (dia nampak "Claude dah terima ✓" dalam kad bawah kanan + ikon ✈ bar atas). Bila mula kerja panjang: `status: "jalan"`. Bila habis: `status: "siap"` (atau `"gagal"`) + `note` satu ayat ringkas dan `doneAt`. Kalau kerja dihantar ke chat baru, tulis `siap` + note "Chat baru dibuka: <tajuk>". Status "dihantar" lebih 3 minit dipapar sebagai "Belum diterima".

- **Satu video baru = satu chat baru.** Bila komen `[Agent Studio · Video Agent · …]` untuk kad video baru (atau brief video baru) sampai ke sesi yang memantau Agent Studio, JANGAN buat kerja video dalam sesi tu. Panggil `start_session` (initiation "user_asked", tajuk `Video: <tajuk kad>`) dengan prompt penuh: isi komen (brief, folder footage, gaya, format), id kad `projects/<id>`, url Agent Studio, dan arahan untuk ikut CLAUDE.md, kemas kini kad dengan ArtifactData (preview, stage, caption) dan balas sebarang soalan dalam chat baru tu. Kemudian balas dalam thread komen: "Chat baru dibuka: Video: <tajuk>. Tekan kad dalam app Claude desktop (buka di PC supaya D: boleh dibaca)." dan resolve thread. Komen Jadual Post (`[Agent Studio · Jadual Post · …]`) dan tugas kecil lain dibuat terus dalam sesi pemantau.

- **Satu reel = satu kad.** Bila satu projek dipecah jadi beberapa reel, buat kad Agent Studio berasingan untuk setiap reel (`projects/<id>-rNN`, medan `parent`, `reel`, `file`, `preview`, `caption` sendiri, stage `semak`), supaya setiap reel boleh dilulus dan dipost guna Zernio sendiri. Kad induk jadi arkib. (4 Dis 2026, Berekeh.)

- **Footage di D: perlukan sesi local.** Sesi awan (claude.ai/code, container Linux) tak boleh baca D:. Kalau brief perlukan fail di D: dan sesi ni sesi awan, JANGAN mula kerja video di awan: buat kad projek/nota dengan ArtifactData kalau perlu, kemudian terus cadangkan tugas local (spawn_task, prompt penuh berdiri sendiri: brief, folder, id kad, branch) dan minta dia mulakan di PC. Supaya video baru dari "Hantar ke Claude" terus jalan di PC, sesi yang memantau Agent Studio patut dibuka local dalam app desktop di folder VIDEOEDITOR.

## Warna (25 Dis 2026)

Kad video ada medan `warna` (dan `warnaRef`); arahan bawa satu baris "Warna: ...". Guna skill `color-grade`. Kad reel (`parent` + `susun`) tiada pilihan ni: warnanya ditukar dalam editor Susun Klip.

| Baris Warna | Buat |
|---|---|
| auto | Reel lain dalam siri sama dah lulus: ikut warna dia. Kalau tak: hiking / alam `forest`, orang bercakap `clean`, lain-lain `natural`. Tulis nama look sebenar, bukan "auto", dan sebut pada dia. |
| look <nama> | Guna look tu (termasuk yang disimpan dalam `skills/color-grade/looks/`). |
| tiru reference <link> | `grade.py learn` ikut SKILL.md, hantar gambar banding, tunggu dia OK, baru render. |
| kekalkan warna asal | Jangan grade. Susun Klip: `grade: "none"`. |

Cara pasang, supaya **tak kena grade dua kali**:

- **Editor Susun Klip** (`edit: 1`): tulis nama look dalam `timelines/<key>.grade` (cth. `forest`, `forest@0.6`). `render_edit.py` betulkan setiap klip dan pasang look sendiri. Jangan grade footage dulu.
- **Skill lain** (poster-frame, New Era, omgadrian, beat-montage, cinematic-quote, CapCut): `grade.py run <klip> --shots --look <nama> --keep-name --out <kerja>/graded`, guna folder `graded` sebagai footage, dan matikan grade skill tu (`"grade": "none"` kalau ada). Teks dan subtitle dipasang lepas grade.
- Projek lama kekal dengan warna dia (`default` / `cinematic` / `none`) kecuali dia minta tukar.

Look baru dari `learn` yang dia dah lulus: commit `looks/<nama>.json`, kemudian tulis supaya ia muncul dalam dua-dua senarai: Agent Studio `settings/main.looks` (tambah `{id: "<nama>", name: "<tajuk>"}`, kekalkan yang sedia ada) dan Susun Klip `looks/<nama>` = `{title: "<tajuk>"}`.

## Script Agent: pilihan skill (30 Dis 2026)

Borang tugas script ada medan `skills` (senarai id skill, boleh lebih dari satu): `viral-content`, `content-jadyn`, `growth-hooks`, `growth-video`, `first-million`. Bila arahan kata "skill yang aku pilih", load yang tu sahaja, gabung jadi satu script. Kosong = `viral-content` macam biasa. `social-video-scripts` (forex / Amway) dan `humanizer` sentiasa jalan. Tambah skill script baru: satu baris dalam `SCRIPT_SKILLS` (`tools/agent-studio/index.html`), kemudian terbitkan semula.
