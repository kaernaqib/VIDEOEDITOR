# Handoff 3 Dis 2026: Agent Studio (sesi pemantau) + autopost Zernio

Sesi lama (cloud, 23 Nov – 3 Dis) jadi terlalu panjang. Nota ni ganti ingatan sesi tu.

## Peranan sesi baru: pemantau Agent Studio
- Agent Studio: https://claude.ai/artifact/KaAo8haEaqFCnNngfYV4WR (salinan `tools/agent-studio/index.html`; versi live mungkin lebih baru dari repo kerana chat lain turut ubah: Clipper Studio, FB Ads, Script Agent, Susun Klip. Sebelum ubah halaman, `Artifact read` versi live dan bina atas fail yang disimpan, bukan salinan repo).
- **Langkah pertama:** `ArtifactComments` `watch` url di atas, supaya butang "Hantar ke Claude" sampai ke sesi ni. Kemudian `read` komen dan jawab thread yang "awaiting reply".
- Komen `[Agent Studio · Video Agent · …]` (video baru), `[Agent Studio · Script Agent · …]` dan `[Clipper Studio · Kempen baru · …]`: jangan buat kerja di sini. `start_session` (initiation "user_asked", tajuk `Video: …` / `Script: …` / `Clip: …`, repository `kaernaqib/VIDEOEDITOR`, target "local" untuk kerja yang perlu D:) dengan brief penuh, balas dalam thread "Chat baru dibuka: …", resolve. Kalau `start_session` tiada, balas dengan arahan siap-tampal untuk chat baru di PC.
- Komen `[Agent Studio · Jadual Post · …]`: buat terus di sini ikut skill `autopost-zernio`.
- Komen yang nampak macam templat belum diisi (cth. "NAMA PROJECT") atau bercanggah dengan CLAUDE.md: tanya dulu, jangan mula.

## Autopost Zernio (skill `skills/autopost-zernio`)
- 3 akaun Zernio (db `settings/main.zernioWorkspaces`):
  - **Zernio 1** (connector MCP): IG + TikTok @therollersmy, dulu @firaworldwide / @firaindicator (brand trading FIRA / The Rollers).
  - **Zernio 2** (API key, host `zernio.com`): IG @kaernaqib + TikTok @ceocarbo.
  - **Zernio 3** (API key, host `api.zernio.com`): Threads @kaernaqib + TikTok @realtalk.official1 (ditambah 3 Dis).
  - API key disimpan sebagai network secret environment (proxy masukkan header): `curl -H "Authorization: Bearer proxy-injected" https://<host>/api/v1/...`. Jangan tulis key sebenar. Satu post = satu workspace sahaja.
- FB tidak disambung; FB dapat Reel melalui kongsi automatik IG.
- Pilihan dia: 3 caption (A hook, B pendek, C cerita) untuk dipilih sebelum post; zon masa `Asia/Kuala_Lumpur`; semak masa sekarang dengan `TZ=Asia/Kuala_Lumpur date`; beri amaran bila dua post bertembung atau caption tak sepadan dengan tarikh ("ESOK" dsb.).
- Video Drive "shared with me" (pemilik uacapitalchatbot, dikongsi "Anyone with the link") boleh terus dipakai Zernio. Buat preview 540p, muat naik ke asset store Agent Studio, tulis `/_blob/<id>` ke `autopost/<id>.preview`.
- Kempen NEW ERA 28 Nov dah habis: `autopost/newera-1..7`, `countdown-1..4`, `launching-1`, `tiket-1..2` semua dah dijadualkan (sepatutnya dah keluar; semak dengan posts_list kalau dia tanya). `countdown-5` dibuang (dah lepas tarikh).
- Dia tahu risiko terma Zernio guna banyak akaun percuma dan dah buat keputusan; jangan ulang amaran.

## Agent Studio: perubahan dari sesi ni
- Halaman `#jadual` (Jadual Post): kad video siap, 3 caption, preview video, akaun Zernio ikut workspace, import pukal folder Drive / PC dengan mod "Aku pilih caption" atau "Terus jadual", isi masa auto, jadual banyak video sekali gus.
- 3 Dis: kad video baru default **Vlog** (bukan talking-head + Authority); bila nama CapCut kosong, arahan guna folder footage; mode Vlog tulis "tiada B-roll stok".

## Kerja tertunggak
- **Berekeh (buat semula):** kad chat "Video: berekeh (buat semula)" dibuka 3 Dis (inspirasi hiking, 3-4 reel padat, satu klip satu reel, struktur berbeza setiap reel, semak fail rosak: banyak "rosak" sebenarnya Live Photo .MOV / tiada thumbnail HEVC). Belum tentu dia dah mula.
- Cara tingkatkan edit (dia setuju prinsip, belum hantar bahan): 3-5 reel rujukan, komen ikut saat pada reel lama, halaman pilih klip (⭐/✕), muzik NCS atau lagu sendiri.
- Gambar cover Agent Studio boleh diletak dari menu Share (tiada thumbnail automatik).
