# VIDEOEDITOR

Claude skills untuk edit video (Reels / TikTok / Shorts).

| Skill | Guna untuk |
|---|---|
| `skills/reel-editor` | Edit Reel 9:16 dalam projek CapCut sendiri (format education, vlog, do & don't, before/after). Bergantung pada `capcut-talking-head-edit`. |
| `skills/capcut-talking-head-edit` | Edit video talking-head dalam CapCut dengan tulis fail timeline terus, tambah motion graphics. |
| `skills/voiceover-glass-reel` | Tukar voiceover jadi reel dokumentari 16:9 dalam After Effects. |
| `skills/documentary-reel` | Siri reel dokumentari 9:16 dari footage sendiri: suara AI, peta 3D, kad info, warna natural. |
| `skills/flash-cut-reel` | Vlog 14 / 30 saat tanpa suara: tajuk belakang objek, objek menyala ikut beat, potongan laju. |
| `skills/autopost-zernio` | Jadual / post video siap dari Google Drive ke TikTok & Instagram guna Zernio: 3 pilihan caption, pilih, jadual. Halaman "Jadual Post" dalam Agent Studio. |

## Pasang

Salin folder skill yang kau nak ke `~/.claude/skills/` (atau `.claude/skills/` dalam projek), contohnya:

```bash
cp -r skills/reel-editor skills/capcut-talking-head-edit ~/.claude/skills/
```

API key (Pixabay, Pexels) jangan simpan dalam repo ni. Set sebagai environment variable (`PIXABAY_API_KEY`, `PEXELS_API_KEY`).

## Nota

`talking-head-reels` dibuang sebab bertindih dengan `reel-editor` (yang edit terus dalam CapCut). Kalau perlu balik, ia masih ada dalam sejarah git.
