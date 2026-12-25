# Simpan video: butiran penuh

- **`D:\Video\<nama projek>\` untuk video siap SAHAJA** (versi penuh, tiada `_phone`, tiada folder kerja). Orang tu tak nak nampak fail kerja dalam folder Video. Guna copy, bukan move, dan semak saiz fail sama selepas copy.
- **Fail kerja** (venv, model AI, mask, klip potongan, preview, versi lama, SFX) dalam `D:\CLAUDE\kerja\<nama projek>\`. Pustaka SFX: `D:\CLAUDE\kerja\_sfx\`. Fail besar ni tak masuk GitHub (had 100 MB satu fail); yang masuk GitHub cuma skrip, skill dan config.
- Jangan simpan video dalam Google Drive (storan terhad) atau dalam repo. Pengecualian (3 Dis 2026, dia minta): klip ClippersFarm dari sesi cloud disimpan dalam folder Drive "claude" (lihat `skills/clipper-agent`).
- Kalau drive D: tak ada, berhenti dan beritahu orang tu. Jangan simpan di tempat lain tanpa tanya.
- **Video lulus mesti ada fail final penuh yang boleh dipost terus (15 Dis 2026, dia minta).** Bila reel dilulus, render terus versi penuh 1080p dalam sesi yang sama (cloud pun boleh: muat turun footage dari Drive, jalankan skrip render). Jangan tangguh "render di PC nanti". Simpan di tempat yang butang "Post guna Zernio" boleh capai, dan tulis ke kad:
  - Di PC: `D:\Video\<projek>\`, `projects/<id>.finalFile` = path fail.
  - Di cloud: muat naik fail penuh ke storan Zernio (`media_get_media_presigned_url` + PUT) dan tulis `publicUrl` ke `projects/<id>.mediaUrl`. Kalau ada folder Drive final untuk projek tu, letak juga salinan di situ (connector Drive had ~7 MB satu fail; lebih besar, cukup `mediaUrl`).
  - `finalDir` mesti tunjuk ke tempat fail final sebenar, BUKAN folder footage mentah. Preview 540p/720p dalam studio bukan fail final.
