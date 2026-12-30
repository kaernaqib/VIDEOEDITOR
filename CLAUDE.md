# VIDEOEDITOR: nota untuk Claude

Claude skills untuk edit video pendek (Reels / TikTok / Shorts), bahasa Melayu. Fail ni dimuat dalam setiap chat, jadi ia ringkas: peraturan di sini, butiran dalam `docs/claude/`.

## Baca dulu bila perlu

**Sebelum mula kerja dalam baris bawah, WAJIB baca fail butirannya.** Jangan baca yang tak berkaitan.

| Kerja | Baca |
|---|---|
| Komen `[Agent Studio · …]`, kad `projects/<id>`, preview, post, Pustaka Audio, ubah dashboard | `docs/claude/agent-studio.md` |
| Jadual / post ke TikTok, IG, Threads; komen `Jadual Post` | `docs/claude/zernio.md` + skill `autopost-zernio` |
| ClippersFarm, komen `[Clipper Studio · …]` | `docs/claude/clipper.md` + skill `clipper-agent` |
| Susun Klip, pecah footage jadi reel, render dari editor | `docs/claude/susun-klip.md` (tunjuk ke `tools/susun-klip/EDITOR.md`, `PECAH.md`, `FORMAT.md`, `CLOUD.md`) |
| Script, hook, ads, caption forex / Amway / The Rollers, first-million | `docs/claude/script-video.md` |
| Growth Studio, komen `[Growth Studio]`, pantau channel, outlier, skill `growth-*` | `docs/claude/growth.md` |
| Render final, simpan atau serah video siap | `docs/claude/simpan-video.md` |
| Reel gaya poster-frame | `docs/claude/poster-frame.md` + skill `poster-frame-reel` |
| Pilih skill gaya, cari skrip, fon, icon atau lokasi projek (Berekeh, website) | `docs/claude/skills.md` |
| Projek 1228 (Melbourne) | `docs/claude/projek-1228.md` |

## Skill ikut keperluan (`skills/`)

- Orang bercakap: **`highlight-pause` = gaya brand dia (V5), default**; `poster-frame-reel` (vlog / klip podcast), `motion-broll-reel` (New Era), `cinematic-text` (omgadrian), `caption` (word behind head), `video-effect` (51 effect).
- Vlog + suara AI: `documentary-reel` (siri doku, peta 3D; brand `dokumentari`).
- Tanpa cakap: `flash-cut-reel` (tajuk belakang objek, menyala ikut beat; brand `flash-cut`), `beat-montage` (laju ikut beat), `cinematic-quote` (hiking tenang + quote).
- Tanpa muka, tanpa footage: `video-animasi` (lukisan pen + foto produk + suara AI; dalam `.claude/skills/`).
- CapCut: `reel-editor`, `capcut-talking-head-edit`. After Effects 16:9: `voiceover-glass-reel`.
- Warna: `color-grade` (colour grading, samakan kamera, LUT). Semak / gaya: `video-review`, `brand-style` (brand terkunci dalam `skills/brand-style/brand/`: **`v5`** (default orang bercakap), `utama`, `dokumentari`, `flash-cut`). Website: `website-studio`. Kempen: `clipper-agent`. Post: `autopost-zernio`.
- Pipeline dalam `tools/`: `weby-reel` (ffmpeg), `remotion-reel` (React), `susun-klip`, `agent-studio`, `clipper-studio`, `growth-studio`.
- Skill script dalam `.claude/skills/`: `social-video-scripts`, `viral-content`, `first-million`, `humanizer` (jalankan untuk SETIAP script, hook dan caption). `content-jadyn` (repo sendiri) = **isi content** sahaja: idea, format, hook, script, shot list. Jangan guna rupa / subtitle Jadyn untuk edit; edit guna `highlight-pause`. Data dan strategi: `growth-system` + langkah `growth-*`.
- Skill yang dipakai sebenarnya disalin ke `~/.claude/skills/`. Kalau ubah skill dalam repo, salin ke situ juga (dan sebaliknya).

## Pilihan orang tu (wajib ikut)

- **Satu sampel dulu.** Lepas apa-apa perubahan gaya, render dan hantar SATU reel (biasanya 01). Jangan render semua atau pasang ke CapCut sebelum dia kata OK.
- **Subtitle di bawah muka**, paras dada, ~76% ketinggian skrin (CapCut caption y = -0.52). Jangan di tengah.
- **Muka jangan besar sangat.** Footage 16:9: jangan crop penuh ke 9:16; guna bingkai ~2.0x lebar kanvas dengan canvas blur atas dan bawah.
- **Tiada B-roll stok untuk vlog peribadi.** Guna footage dia sendiri sahaja.
- **Klip ada konteks penuh.** Reel dari vlog 60 hingga 120 saat (boleh lebih), satu situasi dari awal sampai habis. Bukan 20 hingga 40 saat.
- **Berekeh:** jangan guna klip #80 #46 #48 #84 (orang yang dia minta buang).

## Peraturan kerja

- **Resit hantaran.** Komen Agent Studio ada `Ref: inbox/<id>`. SEBAIK terima, sebelum buat kerja: merge `inbox/<id>` = `{status: "diterima", receivedAt: <ms>}`. Kemudian `jalan`, dan bila habis `siap` / `gagal` + `note` satu ayat + `doneAt`.
- **Satu video baru = satu chat baru.** Sesi yang memantau Agent Studio / Clipper Studio JANGAN buat kerja video sendiri: buka dengan `start_session` ("user_asked", tajuk `Video: <tajuk kad>` atau `Clip: <kempen>`, prompt penuh), balas dalam thread, resolve. Jadual Post, Pustaka Audio dan tugas kecil dibuat terus dalam sesi pemantau.
- **Satu reel = satu kad** Agent Studio (`projects/<id>-rNN`).
- **Post / jadual ke media sosial:** sahkan akaun, caption dan masa dengan dia dulu (butang "Jadualkan guna Zernio" dikira pengesahan). Semak `accounts_list`, jangan guna ID tetap. Jangan post vlog peribadi ke @therollersmy tanpa dia sahkan.
- **Footage di D: perlukan sesi local.** Sesi cloud tak boleh baca D:. Jangan mula kerja tu di cloud; cadangkan tugas local dengan prompt penuh. Pengecualian: sumber dari link Drive (Susun Klip, Clipper).
- **Script:** tiada angka, testimoni, kesan produk atau pengalaman jurucakap yang direka (guna `[ISI SEBENAR]`); situasi harian dengan watak contoh boleh, tiada janji profit / win rate / pendapatan. Amway: organic sahaja, tiada ads. Brand forex sekarang **The Rollers**; `references/brands/the-rollers.md` menang atas fail Fira lama.
- Angka bisnes dalaman dan API key tak masuk repo. Key guna env var (`PIXABAY_API_KEY`, `PEXELS_API_KEY`).
- Output render (`renders/`, `*.mp4`, `*.mov`) tak masuk git. Projek CapCut ada dalam folder CapCut di PC, bukan dalam repo.

## Simpan video

- `D:\Video\<projek>\`: video siap versi penuh SAHAJA. Copy (bukan move) dan semak saiz sama.
- `D:\CLAUDE\kerja\<projek>\`: semua fail kerja. SFX: `D:\CLAUDE\kerja\_sfx\`. Website: `D:\CLAUDE\kerja\web\<projek>\`.
- Jangan simpan video dalam repo atau Google Drive (kecuali klip ClippersFarm dari cloud). Kalau D: tiada, berhenti dan beritahu dia.
- Bila reel dilulus, render terus final penuh 1080p dalam sesi sama dan tulis `finalFile` (PC) atau `mediaUrl` (cloud) ke kad.

## Cara sambung kerja (jimat token)

1. Chat baru dibuka dalam folder repo ni. Kalau sambung kerja lama, baca nota berkaitan yang terbaru dalam `.claude/handoffs/`.
2. Sebelum berhenti (masa chat masih warm, ~1 jam dari balasan terakhir): `/handoff`.
3. Perubahan besar: kemas kini **Status semasa**, kemudian `git add` fail berkaitan, commit dan push.
4. Kalau card "went cold" keluar, tekan **Start fresh**, jangan **Send anyway**.
5. **Kekalkan fail ni bawah 8 KB.** Butiran baru (lokasi, id, sejarah, cara guna) masuk `docs/claude/` atau `SKILL.md`; di sini cuma peraturan yang kena pada setiap chat.

## Status semasa

- 24 Dis 2026: aliran video baru = cadang video → dia tanda → satu sampel → dia pinda dalam editor Susun Klip → Claude render semula. Lata Perangin reel 01-04 (`lata-perangin-r01..r04`) dah dalam editor.
- Status script: `docs/claude/script-video.md`. Projek 1228: `docs/claude/projek-1228.md`.
