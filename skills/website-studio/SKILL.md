---
name: website-studio
description: Bina website / landing page yang padu dan nampak international (taraf Linear, Stripe, Raycast, studio Awwwards) untuk apa-apa bisnes atau personal brand - brief ringkas, copywriting landing page penuh untuk diluluskan, pilih arah gaya (3 cadangan), hero dulu untuk semakan, kemudian halaman penuh dengan typography kemas, palet token OKLCH, motion yang berdisiplin dan copy tanpa "AI slop", sampai butang CTA disambung (WhatsApp, Telegram, borang, checkout) dan diuji. Guna galeri rujukan (supahero, navbar.gallery, refero, kage, scrolltide, motionsites, originkit, 21st.dev, aimotions) untuk corak, fon open-source (usemodify, Google Fonts) dan skill luar (21st-ui, hallmark, astryx, hairline) bila sesuai. Output satu fail HTML (Artifact untuk semakan) atau projek Next.js/Vite. Guna bila dia kata "website", "landing page", "copywriting landing page", "buat web", "hero section", "/website-studio", "redesign website", "web nampak international", "audit website ni".
---

# Website Studio

Tujuan: website yang orang luar negara tengok dan rasa "ni brand serius". Bukan template AI generik.

## Pilih mod dulu (jimat token)
| Mod | Bila | Kos | Alat |
|---|---|---|---|
| **Ringan** (default) | Sampel, hero, landing ringkas, idea cepat, dia belum lulus arah gaya | ~1 fail HTML, 1-2 semakan | `craft.md` + `anti-slop.md` + sloplint + detector unslop |
| **Penuh** | Dia dah lulus hero/arah gaya dan nak halaman siap untuk live | Kit Taste, gate, semakan 4 lebar | `taste-lite.md` (BUKAN rujukan Taste 120 KB) |

Jangan terus ke mod Penuh. Hero mod Ringan dulu; mod Penuh hanya selepas dia OK.

**Bajet token (wajib):**
- Baca hanya fail yang langkah tu perlukan (jadual di bawah). Jangan buka rujukan Taste asal kecuali satu langkah gagal dan sebab tak jelas.
- Satu screenshot setiap lebar setiap pusingan, skala 0.5. Jangan ambil berulang tanpa ubah apa-apa.
- Semakan penuh (consistency 4 lebar) SEKALI di hujung, baiki semua dalam satu pusingan, semak sekali lagi. Maksimum 2 pusingan; baki dilaporkan, bukan dikejar.
- Rancang ketinggian seksyen untuk 1440, 768 dan 390 SEBELUM tulis kod (`taste-lite.md`), supaya tak jadi "pukul mol".

## Fail (baca ikut keperluan)
| Fail | Bila |
|---|---|
| `references/craft.md` | Setiap kali: typography, warna, ruang, komponen |
| `references/anti-slop.md` | Sebelum serah: larangan + skor /24 |
| `references/copy-cta.md` | Langkah 2 (copy) dan 7 (sambung + uji CTA) |
| `references/directions.md` | Langkah 4: 8 arah gaya |
| `references/patterns.md` | Langkah 4-5: resipi hero H1-H8, navbar, seksyen |
| `references/taste-lite.md` | Mod Penuh sahaja |
| `references/sections.md`, `fonts.md`, `text-effects.md`, `motion.md` | Hanya bila bahagian tu dibina |
| `references/sources.md` | Bila perlu rujukan visual atau skill luar |
| `templates/starter.html` | Titik mula mod Ringan |

## Aliran kerja
Empat peranan ikut urutan: **penulis** (1-2) → **pereka** (3-5) → **animator** (6) → **penyemak** (7-8).
Dia luluskan dua kali sebelum halaman penuh: **copy** (langkah 2), kemudian **hero** (langkah 5).

### 1. Brief + bahan (SATU mesej)
Tanya sekali: untuk siapa, satu tindakan utama, bahasa, rujukan yang dia suka, dan **bahan sebenar: logo, foto produk/orang/tempat, screenshot app, testimoni sebenar, harga**, dan **butang CTA pergi ke mana** (WhatsApp, Telegram, borang, checkout). Benda yang tiada: jangan reka (angka, testimoni, logo klien, rating).

### 2. Copy penuh, sebelum design
Ikut `copy-cta.md` A-C: tulis copy semua seksyen dalam chat (3 pilihan headline, teks butang, `[ISI SEBENAR]` untuk yang tiada), tunggu OK. Tawaran kabur: kemaskan dulu dengan skill `first-million`. Dia dah bagi copy siap, atau minta sampel hero sahaja: cukup copy hero, terus ke langkah 3.

### 3. Gambar dulu, sebelum kod (16 Dis, Flexa ditolak "tak cantik langsung")
Setiap halaman perlukan visual SEBENAR 35-55% skrin pertama dan di seksyen bawah. Urutan sumber:
1. Foto / screenshot sebenar dia (minta dalam langkah 1).
2. Software/app tanpa screenshot: UI produk sebagai HTML hidup (kit UI Taste: window, stat, search, chat), bukan mockup dilukis canvas.
3. Imej dijana khas ikut arah gaya (Higgsfield atau penjana lain) kalau alat ada dalam sesi.
4. Foto berlesen: `node ~/.claude/skills/design-taste-frontend/scripts/photos.mjs search "<subjek>"` (Wikimedia; subjek moden macam creator/live jualan jarang ada).
Tiada satu pun yang sesuai: BERHENTI dan tanya dia, jangan bina dengan kotak kosong atau avatar lukisan.

### 4. Arah gaya
Analisis rujukan (format kage, `patterns.md` § 5; MCP Kage `design_brief` kalau ada). Cadang 3 arah dari `directions.md` (nama, fon, 3 swatch, satu ayat, satu site). Dia pilih. Tulis blok **Picks**: arah, resipi hero, fon, token, susunan seksyen, satu signature move.

### 5. Hero dulu (mod Ringan)
Hero + navbar sahaja dari `templates/starter.html`, terbit Artifact, tunggu OK ("satu sampel dulu").

### 6. Halaman penuh
Guna copy yang dah lulus, tanpa ubah ayat senyap-senyap.
Satu momen bergerak setiap halaman, terangkan apa bergerak sebelum kod. Mod Penuh: ikut `taste-lite.md`.

### 7. Sambung dan uji CTA
Ikut `copy-cta.md` D-E: link sebenar + `data-cta`, kemudian `node <folder skill>/scripts/check_cta.mjs <fail>` tanpa FAIL, dan buka setiap destinasi di browser. Jangan hantar mesej, borang atau bayaran sebenar.

### 8. Semak sebelum serah
1. Skor /24 (`anti-slop.md`) sebelum dan selepas; jangan serah bawah 18.
2. Ringan: `node ~/.claude/skills/hallmark/scripts/sloplint.mjs <fail>` + `node ~/.claude/skills/unslop-anything/scripts/detect.js <folder>`. Penuh: gate Taste (`taste-lite.md`).
3. Browser: 1440, 768, 390 (Ringan); tambah 820 dan 1024 (Penuh). Browser pane tiada internet untuk `file://`: serve dengan `python -m http.server` dan simpan fon/three.js setempat untuk ujian.
4. `prefers-reduced-motion`, boleh dibaca tanpa JS.

### 9. Serah
Artifact peribadi (kemas kini link sama). Multi-fail: terbit fail yang digunakan sahaja. Laporan: skor, FAIL yang tinggal, waiver, bahan yang dia perlu bekalkan, status ujian CTA. Fail kerja di `D:\CLAUDE\kerja\web\<projek>\`. Deploy hanya bila diminta (`copy-cta.md` F).

## Mod lain
- **copy sahaja**: langkah 1-2, tiada HTML.
- **audit `<url|path>`**: skor /24 + senarai masalah ikut keutamaan, tiada ubahan.
- **redesign `<url|path>`**: kekal copy, struktur, brand; bina semula visual.
- **seksyen sahaja**: terus ke langkah 5 untuk seksyen tu.
- **arahan satu perkataan**: "lebih berani", "lebih tenang", "lebih mewah", "kurang serabut": ubah token dan skala sahaja, tunjuk skor /24.

## Page BM
Checker Taste dan copy-lint baca BI: guna waiver tetap dalam `taste-lite.md` (heading, hero-lines). Id seksyen dalam BI (`pricing`, `faq`) supaya checker kenal; teks kekal BM.

## Skill luar
`sources.md` § "Kit tiga peranan". Dipasang: Hallmark, Taste (`design-taste-frontend`), unslop-anything, 21st-ui. Pasang lain hanya bila dia setuju.
