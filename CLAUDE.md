# VIDEOEDITOR: nota untuk Claude

Baca fail ni dulu setiap kali chat baru dibuka. Ia ganti "ingatan" chat lama, supaya tak perlu sambung chat yang dah sejuk dan reread ratusan ribu token.

## Projek ni apa

Claude skills untuk edit video pendek (Reels / TikTok / Shorts), bahasa Melayu.

- `skills/reel-editor`: edit Reel 9:16 terus dalam projek CapCut (talking-head, vlog, faceless; style pack; format education, do & don't, before/after, story). Bergantung pada `capcut-talking-head-edit`.
- `skills/capcut-talking-head-edit`: tulis fail timeline CapCut terus, tambah motion graphics.
- `skills/voiceover-glass-reel`: voiceover jadi reel dokumentari 16:9 dalam After Effects.
- `skills/caption`: caption "word behind head" (perkataan besar di belakang kepala via cut-out rembg, caption kecil ikut masa whisper) + cara bina gaya caption sendiri. Skrip `scripts/word_behind_head.py` (transcribe / render / --still).
- `skills/video-effect`: 51 video effect yang ikut muka (orbit, spotlight, glass-widgets, locked-on, reject-stamp, ...), Python + ffmpeg + MediaPipe. Dari github.com/Vibha-Ramprakash/claude-video-effects, disesuaikan untuk Windows. Venv dalam folder skill (`.venv/Scripts/python.exe`).
- `skills/video-review`: semak video macam Frame.io. Video diterbitkan sebagai Artifact dengan komen ikut saat (db `comments`); Claude baca komen, edit, terbitkan v2 di link sama. Skrip `scripts/build_review.py`.
- `skills/brand-style`: papan semakan gaya (Artifact) dengan kad animasi 9:16 + SFX; dia pilih Simpan/Mungkin/Buang + nota (db `reviews/rN`), Claude buat pusingan seterusnya dan kunci gaya dalam `brand/<brand>/STYLE.md` + `style.json`. Skrip `scripts/build_board.py`.
- `skills/cinematic-text`: gaya teks omgadrian (diluluskan 23 Nov): perkataan kabur→tajam satu-satu ikut sebutan, Playfair Italic kecil + Anton kuning besar, kotak kuning tersapu, tajuk belakang kepala, subtitle EB Garamond, whip blur. Skrip `scripts/cinematic_text.py plan.json` (venv video-effect). Fon dalam `D:\CLAUDE\kerja\_fonts\`.
- `skills/motion-broll-reel`: gaya "New Era" (5 reel rujukan `D:\NEW ERA 28HB\`, 23 Nov): caption 2 tingkat (baris kecil + kata kunci kuning dalam kotak / hijau limau), icon 3D pop-up dekat kepala, cincin muka, B-roll motion graphics ikut skrip (title, pills, chart, checklist, timeline, network, hero), tema gold / red. Skrip `scripts/motion_reel.py plan.json` (venv video-effect), draf dari transkrip `scripts/suggest.py`. Icon dalam `D:\CLAUDE\kerja\_icons\fluent3d\`.
- `skills/beat-montage`: montaj vlog 9:16 ikut beat 120 BPM (lulus 23 Nov pada reel 1 Berekeh): shot 0.5-1 s, zoom/punch/flash, teks minimum, beat bebas hak cipta dari `beat.py`. Untuk vlog tanpa orang bercakap. `auto_montage.py` buat plan dari kolam klip, `montage.py` render. Projek Berekeh: `D:\CLAUDE\kerja\berekeh\` (exclude klip #80 #46 #48 #84: orang yang dia minta buang).
- `skills/cinematic-quote` (dulu trail-reel; nama dari dia 4 Dis): reel hiking gaya "hiking aesthetic" b-roll (5 reel rujukan @hikingaesthetics, 4 Dis, salinan `D:\CLAUDE\kerja\_ref\hiking\`): shot pemandangan stabil 7-15 s, quote inspiring Playfair Display (mod `quote` = perenggan rata kiri + satu frasa italic; mod `phrases` = frasa kecil bertukar di tengah), grade bermood (cinematic / moody / overcast / golden, langit digelapkan + glow + vignette), lagu dijana kod ikut rujukan (piano lo-fi A major 86 BPM / rain / emotive), -14 LUFS. Skrip `scripts/cinematic_quote.py plan.json` (Python sistem), `sheet` / `steady` untuk pilih shot tak goyang. Sampel Berekeh: `D:\CLAUDE\kerja\berekeh\trail\q01.mp4`, `p01.mp4` (menunggu semakan).
- `tools/agent-studio/index.html`: salinan Agent Studio (https://claude.ai/artifact/KaAo8haEaqFCnNngfYV4WR), dashboard pusat. Video Agent ikut pipeline: Kumpul footage → Transkrip & pecah → Render & gaya → Semak → Final di D: → Posted. Data video dalam db `projects` (medan series, review, source, finalDir, length). Kemas kini status reel dengan ArtifactData, bukan republish. Butang "Hantar ke Claude" dalam drawer video/tugas hantar arahan sebagai komen artifact (capability `comments`) ke sesi Claude yang memantau artifact tu: dalam chat baru, mula pantau Agent Studio dengan ArtifactComments supaya arahan sampai, dan balas dalam thread komen tu. Dropdown folder footage dibaca dari `settings/main.folders`: bila dia kata ada folder baru, jalankan `tools/agent-studio/scan_footage.py D:/` (PYTHONIOENCODING=utf-8) dan update `folders` + `foldersAt`. Lepas render reel: buat salinan 720p bawah 20 MB, muat naik ke asset store studio (Artifact asset:true) dan tulis url ke `projects/<id>.preview`. Workflow post: Lulus (dia tekan) → "Jana 3 caption" (Claude tulis medan `captions` [A hook, B pendek, C cerita] dan `capPick` null, JANGAN tulis `caption`; dia pilih satu dan ia masuk ke `caption`) → pilih akaun Zernio (`settings/main.zernio`) → "Post guna Zernio": upload fail final penuh via presigned URL, SAHKAN dengan dia (akaun, caption, masa) sebelum posts_create, kemudian set stage `posted` + `posts`. Akaun Zernio yang bersambung ialah IG @firaworldwide dan TikTok @firaindicator: jangan post vlog peribadi ke situ tanpa dia sahkan. Kalau ubah dashboard, terbitkan ke url sama dan salin balik ke sini. Halaman `#audio` ("Pustaka Audio", 7 Dis): lagu untuk reel dalam db `audio/<id>` (title, artist, url, duration, localFile); fail asal `.m4a` di `D:\CLAUDE\kerja\_audio\`. Asset store tak terima audio (.m4a/.mp3) atau MP4 tanpa video, jadi audio dibalut dalam MP4 dengan video hitam 64x64 1 fps sebelum `upload_asset` (salin ke scratchpad dulu: D: tak boleh dilampir terus). Borang "Tambah audio" hantar komen `[Agent Studio · Pustaka Audio · Tambah]`: buat terus dalam sesi pemantau.
- `skills/autopost-zernio`: jadual / post video yang DAH SIAP (link Google Drive) ke TikTok @firaindicator + IG @firaworldwide guna Zernio. Claude tengok video (contact sheet), tulis 3 caption (A hook, B pendek, C cerita), dia pilih, Claude `posts_create_post` dengan `scheduled_for` + `Asia/Kuala_Lumpur`. FB dapat melalui kongsi automatik IG (Zernio percuma had 2 akaun). Dia guna lebih dari satu akaun Zernio dan tukar connector: semak `accounts_list` dulu dan padankan dengan db `settings/main.zernioWorkspaces` (Zernio 1 melalui connector = IG @firaworldwide + TikTok @firaindicator; Zernio 2 melalui API key di zernio.com = IG @kaernaqib + TikTok @ceocarbo; Zernio 3 melalui API key di api.zernio.com = Threads @kaernaqib + TikTok @realtalk.official1); jangan guna ID tetap. State dalam db Agent Studio koleksi `autopost`; halaman `#jadual` ("Jadual Post") dalam Agent Studio hantar permintaan sebagai komen bermula `[Agent Studio · Jadual Post · ...]` (jana caption, jadualkan, batal, import folder Drive atau PC, jadual pukal dengan mod "Aku pilih caption" atau "Terus jadual", semak status). Butang "Jadualkan guna Zernio" dalam halaman tu dikira pengesahan dia. 7 video NEW ERA 28HB dah dijadualkan (23-27 Nov), dokumen `autopost/newera-1..7`.
- `skills/clipper-agent`: agent clipper untuk kempen ClippersFarm (macam OpusClip). Brief kempen + video sumber (YouTube / Google Drive / fail PC) → transkrip whisper → calon momen (skor heuristik) → Claude pilih ikut rubrik virality 0-100 dan tulis `clips.json` (hook title, keywords, cuts, caption post) → render 9:16 (jump cut senyap, reframe ikut muka: track / screencam / split2 / fit, caption animasi pop/box/bold/clean, transition zoom punch-in pada setiap jump cut, progress bar, -14 LUFS; `"style": "utama"` pakai gaya brand Utama: hook bertindan kuning, kata kunci pop + SFX dijana, kilat hitam putih, punch-in 1.25x, modul `scripts/stylefx.py`) → `check` ikut syarat brief. Satu skrip `scripts/clipper.py` (ingest, transcribe, candidates, render, check). Kerja di `D:\CLAUDE\kerja\clippersfarm\<kempen>\`, siap di `D:\Video\clippersfarm\<kempen>\`. YouTube disekat dalam sesi cloud (bot check): jalankan ingest di PC, atau `--cookies-from-browser chrome`. Mod cloud (dari phone): `scripts/cloud_setup.sh` pasang venv, sumber dari link Drive, salinan kecil (`small`, ≤ 7.2 MB, had connector Drive) ke folder Drive "claude" `1Lj6kvDWFWtitCSpyGzCvMjwJzSWMPZ54` (milik Gmail kedua, dikongsi; subfolder ikut kempen), fail penuh terus ke Zernio masa post. Galeri semakan **Clipper Studio** https://claude.ai/artifact/215hip51JguhQDjj6mesrE (salinan `tools/clipper-studio/index.html`, db `clips`): kad 9:16 dengan skor virality, butang Lulus & jadualkan / Minta edit / Tolak hantar komen `[Clipper Studio · …]` ke sesi yang memantau. Butang "+ Kempen baru" (brief, link video, bilangan klip, panjang, gaya caption) simpan `campaigns/<slug>` dan hantar `[Clipper Studio · Kempen baru · …]`: sesi pemantau buka chat baru `Clip: <nama kempen>` (macam peraturan satu video = satu chat), bukan buat sendiri.
- `tools/susun-klip/index.html`: salinan Susun Klip (https://claude.ai/artifact/U4ZW7AYfZRFRzamG6KkYKN). Dia pilih, susun dan trim footage + pilih gaya; **Claude buat semua edit** guna skill gaya (jangan tambah track teks/effect manual, dah ditolak). Projek ikut link `#<key>`; db `library/<key>` (footage, atau `{alias}` untuk kongsi kolam footage) dan `timelines/<key>` (items, style, opts, note, status edit/betulkan/lulus, draft, feedback). Agent Studio: medan projek `srcType` (d/g/url), `srcUrl`, `susun` (key) dan `susunStatus`; butang "Sediakan footage untuk Susun Klip" hantar arahan ke Claude. Folder Google Drive: `scan_footage.py G:/` → `settings/main.foldersG` (output cp1252, decode). Link YouTube: video dia sendiri sahaja, sahkan nama + saiz sebelum muat turun (yt-dlp ada dalam PATH). Lepas draf/final siap, kemas kini kad projek Agent Studio juga (stage, preview).
- `tools/weby-reel`: pipeline render ffmpeg + libass (`render.py`, `transcribe.py`, contoh job JSON).
- `tools/remotion-reel`: pipeline Remotion (React) untuk motion graphics. Komposisi `PosterReel` (layout poster-frame, props: poster, video, videoStartSec, durationSec, headline, captions). Media letak dalam `public/` (tak masuk git). Render: `npx remotion render src/index.ts PosterReel out/x.mp4 --props=job.json`. Studio: `npm run studio`.

## Script video (Script Agent)

Dipindah dari repo `kaernaqib/Script-video` pada 2 Dis 2026, supaya chat baru dari Agent Studio (Script Agent atau Video Agent) terus jumpa skill script tanpa sambung repo lain. Repo ni kini sumber utama; `Script-video` jadi arkib.

- `.claude/agents/social-script-writer.md`: agent penulis script (hook, visual, VO, teks skrin, CTA, semakan compliance).
- `.claude/skills/social-video-scripts/`: house style forex, character (`fira.md`, `abang-g.md`, `arif.md`), kempen (`new-era-launch.md`), niche (forex-trading, forex-academy, amway/), `compliance.md`, `formats.md`, template output.
- `.claude/skills/viral-content/`: skill umum semua niche: 40 archetype hook, struktur badan, resipi editing, `creator-vision.md`, `story-selling.md` (3P, CTA kata kunci, launch 4 fasa).
- Forex & Amway guna **kedua-dua skill**; `social-video-scripts` (house style, character, kempen, compliance) menang bila bercanggah.
- Peraturan niche: **Forex trading & academy:** ads + organic, ads = 3 level agresif (LOW / MODERATE / HIGH, tag "Risiko Meta"). **Amway:** organic & viral sahaja, **tiada ads**.
- Tiada angka, testimoni atau cerita rekaan: guna `[ISI SEBENAR]`. Tiada janji profit / win rate / pendapatan.
- `scripts/<niche>/<tarikh>-<tajuk>.md`: script sebenar yang dah diluluskan sahaja (untuk elak ulang hook / sudut), simpan hanya bila dia approve. Jangan simpan script ujian. Baca folder ni hanya bila perlu semak ulangan.
- Status terakhir script: `.claude/handoffs/2026-12-01-script.md`. 2 Dis 2026: Fira Worldwide jadi **The Rollers** (Townhall 1 Dis). 10 script ads showcase Abang G & Sir Arif diluluskan (`scripts/forex/2026-12-02-the-rollers-10-ads-abang-g-sir-arif.md`, CTA Bootcamp High Rollers 2.0, 19–20 Dis). Cerita trainer menunggu jawapan doc "Soalan untuk Abang G & Sir Arif". Detail Fira (FIRA ONE, Creator Vision) belum masuk repo atas permintaan dia.

Skill editing yang dipakai sebenarnya disalin ke `~/.claude/skills/`. Kalau ubah skill dalam repo ni, salin semula ke situ (atau sebaliknya) supaya dua-dua sama.

## Peraturan

- **Satu video baru = satu chat baru.** Bila komen `[Agent Studio · Video Agent · …]` untuk kad video baru (atau brief video baru) sampai ke sesi yang memantau Agent Studio, JANGAN buat kerja video dalam sesi tu. Panggil `start_session` (initiation "user_asked", tajuk `Video: <tajuk kad>`) dengan prompt penuh: isi komen (brief, folder footage, gaya, format), id kad `projects/<id>`, url Agent Studio, dan arahan untuk ikut CLAUDE.md, kemas kini kad dengan ArtifactData (preview, stage, caption) dan balas sebarang soalan dalam chat baru tu. Kemudian balas dalam thread komen: "Chat baru dibuka: Video: <tajuk>. Tekan kad dalam app Claude desktop (buka di PC supaya D: boleh dibaca)." dan resolve thread. Komen Jadual Post (`[Agent Studio · Jadual Post · …]`) dan tugas kecil lain dibuat terus dalam sesi pemantau.

- **Satu reel = satu kad.** Bila satu projek dipecah jadi beberapa reel, buat kad Agent Studio berasingan untuk setiap reel (`projects/<id>-rNN`, medan `parent`, `reel`, `file`, `preview`, `caption` sendiri, stage `semak`), supaya setiap reel boleh dilulus dan dipost guna Zernio sendiri. Kad induk jadi arkib. (4 Dis 2026, Berekeh.)

- **Footage di D: perlukan sesi local.** Sesi awan (claude.ai/code, container Linux) tak boleh baca D:. Kalau brief perlukan fail di D: dan sesi ni sesi awan, JANGAN mula kerja video di awan: buat kad projek/nota dengan ArtifactData kalau perlu, kemudian terus cadangkan tugas local (spawn_task, prompt penuh berdiri sendiri: brief, folder, id kad, branch) dan minta dia mulakan di PC. Supaya video baru dari "Hantar ke Claude" terus jalan di PC, sesi yang memantau Agent Studio patut dibuka local dalam app desktop di folder VIDEOEDITOR.

- Jangan simpan API key dalam repo. Guna env var `PIXABAY_API_KEY`, `PEXELS_API_KEY`.
- Output render (`renders/`, `*.mp4`, `*.mov`) tak masuk git.
- Projek CapCut sendiri ada dalam folder CapCut kat PC, bukan dalam repo ni.

## Pilihan orang tu (wajib ikut)

- **Satu sampel dulu.** Lepas apa-apa perubahan gaya (framing, subtitle, B-roll, grade, susunan), render dan hantar SATU reel dulu (biasanya reel 01) untuk dia semak. Jangan render semua atau pasang ke CapCut sebelum dia kata OK. Sebab: jimat kredit.
- **Subtitle di bawah muka.** Letak subtitle di paras dada, kira-kira 76% ketinggian skrin (CapCut caption y = -0.52). Jangan letak di tengah sebab muka jadi tertutup.
- **Muka jangan besar sangat.** Untuk footage 16:9, jangan crop penuh ke 9:16. Guna bingkai yang lebih kecil (lebar ~2.0x kanvas) dengan canvas blur di atas dan bawah.
- **Tiada B-roll stok untuk vlog peribadi.** Guna footage dia sendiri sahaja.
- **Klip ada konteks penuh.** Bila potong vlog jadi reel, setiap reel 60 hingga 120 saat (boleh lebih) dan mesti ceritakan satu situasi dari awal sampai habis, supaya penonton faham apa yang berlaku. Jangan potong 20 hingga 40 saat sahaja.

## Gaya edit pilihan: poster-frame (skill `skills/poster-frame-reel`)

Diluluskan 19 Nov 2026 pada reel 01 projek 1228. Ini gaya default untuk klip pendek dia:

- Kanvas 9:16 (1080x1920). Ikut "gradient frame": poster di atas (0 hingga ~610, pudar ke hitam antara y 300 hingga 470), video landskap dikecilkan ke jalur ~4:3 di tengah (y 608 hingga 1414), dan bahagian bawah hitam.
- **Poster:** SATU poster umum untuk semua klip dalam siri, gaya thumbnail YouTube: kolaj 2-3 gambar dia sendiri di tempat cantik, warna terang, tajuk kuning bergradien dengan outline hitam (cth. "DAY 1 DI MELBOURNE"). Poster tak perlu berkait dengan isi klip. Muka mesti berada di atas headline. Buat dengan `make_poster.py`.
- **Headline hook:** 2 baris Impact huruf besar, satu baris ungu `#CA00FF` dan satu putih, di y ~375 dan ~482.
- **Tiada capsule/pill** di bawah headline.
- **Subtitle:** di bawah video (y ~1466), 1-3 perkataan, Segoe UI Bold, putih dengan satu perkataan ungu `#A773F8` dan glow ungu. JANGAN guna gaya putih bertukar kuning (karaoke); dah dicuba dan ditolak.
- **SFX / bunyi meme** di bahagian kelakar atau penting, 3-5 bunyi satu klip, volume rendah. Pustaka ada dalam `D:\CLAUDE\kerja\_sfx\library.json`.

## Simpan video

- **Footage dari link Google Drive → video siap pun disimpan dalam Google Drive** (22 Dis 2026, dia minta). Cipta subfolder `FINAL · <nama siri>` dalam folder Drive sumber. Simpan versi penuh sahaja; fail kerja tetap tak masuk Drive. Connector Drive cuma boleh upload ≤ 7 MB, jadi fail penuh masuk melalui salah satu jalan ni:
  - sesi di PC: salin ke folder tu melalui Google Drive desktop (`G:\`);
  - kalau video dah diupload ke Zernio, letak link `media.zernio.com/media/...` dalam fail `LINK FAIL PENUH` dalam folder FINAL, dan minta sesi PC muat turun ke `G:\`.

  Contoh: Gunung Baling Pulai, folder `FINAL · 2 Gunung 2 Hari (siri doku)`.
- **Footage dari D: → `D:\Video\<nama projek>\` untuk video siap SAHAJA** (versi penuh, tiada `_phone`, tiada folder kerja). Orang tu tak nak nampak fail kerja dalam folder Video. Guna copy, bukan move, dan semak saiz fail sama selepas copy.
- **Fail kerja** (venv, model AI, mask, klip potongan, preview, versi lama, SFX) dalam `D:\CLAUDE\kerja\<nama projek>\`. Pustaka SFX: `D:\CLAUDE\kerja\_sfx\`. Fail besar ni tak masuk GitHub (had 100 MB satu fail); yang masuk GitHub cuma skrip, skill dan config.
- Jangan simpan video dalam repo. Dalam Google Drive, simpan video siap sahaja (storan terhad): untuk projek yang footage-nya dari Drive (atas), dan klip ClippersFarm dari sesi cloud dalam folder Drive "claude" (3 Dis 2026, lihat `skills/clipper-agent`).
- Kalau drive D: tak ada, berhenti dan beritahu orang tu. Jangan simpan di tempat lain tanpa tanya.

## Cara sambung kerja (jimat token)

1. Chat baru: buka dalam folder repo ni. Claude baca `CLAUDE.md`, kemudian nota terbaru dalam `.claude/handoffs/`.
2. Sebelum berhenti kerja (masa chat masih warm, dalam masa ~1 jam dari balasan terakhir): taip `/handoff`. Nota disimpan dalam `.claude/handoffs/` dan chat baru dibuka dari nota tu.
3. Kemas kini bahagian **Status semasa** di bawah kalau ada perubahan besar, kemudian commit dan push:
   `git add -A && git commit -m "Update status" && git push`
4. Kalau card "went cold" keluar, tekan **Start fresh**, jangan **Send anyway**.

## Status semasa

<!-- Kemas kini bahagian ni hujung setiap sesi kerja. Ringkas: apa siap, apa seterusnya. -->

- Projek CapCut aktif: **1228** (vlog Melbourne 29 minit) dipecah jadi 15 reel. Subtitle dan hook dah dibetulkan. v2 (16 Nov): framing muka dikecilkan (latar blur) dan B-roll dibuang; preview v2 dalam `reels_v2/`. Dah dipasang ke CapCut sebagai "1228 Reel 01 - ..." hingga "1228 Reel 15 - ...". Poin 1 permintaan orang tu masih belum diketahui.
- 19 Nov: gaya poster-frame diluluskan. Poster umum: `D:\CLAUDE\kerja\1228\work\poster_melbourne.jpg` (config `data/poster_melbourne.json`).
- 20 Nov (v4): 15 reel pendek dianggap kurang konteks. Vlog dipecah semula jadi **10 reel panjang (70 hingga 140 saat)**, setiap satu satu situasi penuh, dipotong terus dari timeline 1228. Pelan dalam `projects/1228/scripts/data/long_plan.json` (julat masa timeline + headline), SFX ikut frasa (`"at"`) dalam `poster_hooks.json` di bawah kunci `L01`..`L10`. Render: `long_reels.py D:/CLAUDE/kerja/1228/work D:/CLAUDE/kerja/1228/preview/reels_long 01 ...`. Output: `D:\CLAUDE\kerja\1228\preview\reels_long\long_NN.mp4` (penuh) dan `long_NN_phone.mp4` (720p untuk telefon). **Pilihan dia: reel ambil konteks penuh, 60 hingga 120 saat, boleh lebih kalau perlu.** Reel poster-frame lama (`reels_poster/`) dan 15 projek CapCut lama dah tak dipakai.
- Skrip 1228 dalam `projects/1228/scripts/`. Folder kerja penuh dan preview dalam `D:\CLAUDE\kerja\1228\` (dipindah 20 Nov). 10 reel panjang (versi penuh) disalin ke `D:\Video\1228\long_NN.mp4`.
- Butiran penuh dan lokasi fail: `.claude/handoffs/2026-11-16-capcut-1228.md`.
- Nota handoff terkini: lihat fail paling baru dalam `.claude/handoffs/`.
