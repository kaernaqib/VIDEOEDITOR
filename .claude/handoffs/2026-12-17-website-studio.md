# Handoff 17 Dis 2026: skill website-studio

Sesi 16–17 Dis bina dan optimumkan skill website. Nota ni ganti ingatan sesi tu.

## Skill sekarang (`skills/website-studio`, salinan di `~/.claude/skills/website-studio`)
- `SKILL.md` (5.9 KB): dua mod.
  - **Ringan** (default): sampel, hero, landing cepat. Satu fail HTML; rujukan craft + anti-slop; semak dengan sloplint (Hallmark) + detector unslop-anything.
  - **Penuh**: hanya selepas dia lulus hero. Ikut `references/taste-lite.md` (3.8 KB, ringkasan Taste), bukan 120 KB rujukan Taste asal.
- Bajet token: baca fail yang langkah perlukan sahaja; rancang ketinggian seksyen 1440/768/390 sebelum kod; satu screenshot setiap lebar (scale 0.5); semakan penuh semua lebar sekali di hujung, maks 2 pusingan, baki FAIL dilaporkan.
- Gambar dulu sebelum kod (urutan): foto / screenshot sebenar dia → UI app dalam HTML hidup (kit Taste) → imej dijana (Higgsfield) → `photos.mjs search` (Wikimedia). Tiada satu pun: BERHENTI dan tanya.
- Skor /24 (`references/anti-slop.md`, 6 paksi), minimum 18, sebelum serah.
- Page BM: id seksyen BI (`pricing`, `faq`) supaya checker kenal; waiver tetap untuk checker BI (lihat `taste-lite.md`).
- Artifact: terbit fail yang dipakai sahaja, bukan seluruh kit 37 MB. Uji local dengan `python -m http.server` di 127.0.0.1 (pane browser tak boleh `file://` + tiada rangkaian).

## Skill luar yang dipasang (`~/.claude/skills/`)
- Hallmark: `node ~/.claude/skills/hallmark/scripts/sloplint.mjs <fail>`
- unslop-anything (MIT, 7187fca): `node ~/.claude/skills/unslop-anything/scripts/detect.js <folder>`. Arahan `hook` dia TAK dijalankan.
- design-taste-frontend / Taste (MIT, 952435f): ada Stop hook `gate.mjs` bila build terbuka (`.taste-skill/build.json`). Perlu Node 22+ (v26 ada) dan Chrome.
- Kage MCP disambung (`~/.claude.json`, `https://kage.design/mcp`).
- Senarai kit lain (11 skill + arahan pasang): `references/sources.md`, "Kit tiga peranan". Pasang hanya bila dia setuju.

## Pengajaran (dia tolak)
- Flexa 3D (v3, kad profil IG/TikTok dilukis canvas): "TAK CANTIK LANGSUNG". Punca: UI/avatar dilukis kod, tiada gambar sebenar. Lihat memory `website-real-imagery`.
- Build Taste penuh terus tanpa lulus hero = berjam-jam pukul mol layout. Sebab tu mod Ringan default.

## Flexa (DIHENTIKAN, jangan sambung tanpa dia minta)
- `flexa-landing/` untracked, JANGAN commit ("Biar dulu"). Versi: `v1.html` asal, `index.html` v2 poster pink, `hero-3d.html` + `v3.html` 3D, `taste/` build Taste (GATE OPEN 1, pembetulan phone/tablet separuh jalan).
- Artifact (owner-only): v2 https://claude.ai/artifact/72ZKHCwaLw7afyP6grrnm6, 3D https://claude.ai/artifact/36mBDnHUjciG5652Xk4ZYH, Taste https://claude.ai/artifact/2eq29JQeMHdf1rFmyYFxE6. Folio (3D kedai buku) https://claude.ai/artifact/P57kE3z7AKFjy8YdPb84ho, fail `D:\CLAUDE\kerja\web\folio\`.

## Kerja tertunggak
- Aliran baru (Ringan/Penuh) belum diuji pada projek baru. Ujian cadangan: satu hero mod Ringan untuk bisnes sebenar dengan gambar dia sendiri.
- Commit `81d23f8` (optimum skill) belum di-push masa nota ni ditulis.
