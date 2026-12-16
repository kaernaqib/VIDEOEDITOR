---
name: website-studio
description: Bina website / landing page yang padu dan nampak international (taraf Linear, Stripe, Raycast, studio Awwwards) untuk apa-apa bisnes atau personal brand - brief ringkas, pilih arah gaya (3 cadangan), hero dulu untuk semakan, kemudian halaman penuh dengan typography kemas, palet token OKLCH, motion yang berdisiplin dan copy tanpa "AI slop". Guna galeri rujukan (supahero, navbar.gallery, refero, kage, scrolltide, motionsites, originkit, 21st.dev, aimotions) untuk corak, fon open-source (usemodify, Google Fonts) dan skill luar (21st-ui, hallmark, astryx, hairline) bila sesuai. Output satu fail HTML (Artifact untuk semakan) atau projek Next.js/Vite. Guna bila dia kata "website", "landing page", "buat web", "hero section", "/website-studio", "redesign website", "web nampak international", "audit website ni".
---

# Website Studio

Tujuan: website yang orang luar negara tengok dan rasa "ni brand serius". Bukan template AI generik.

Baca dulu ikut keperluan (jangan muat semua):

| Fail | Bila |
|---|---|
| `references/craft.md` | SETIAP kali: peraturan typography, warna, ruang, komponen, motion |
| `references/anti-slop.md` | SETIAP kali sebelum serah: senarai larangan + semakan copy |
| `references/directions.md` | Langkah 3: 8 arah gaya + pasangan fon |
| `references/patterns.md` | Langkah 2-4: 5 hukum hero, resipi H1-H8 dengan site rujukan sebenar, navbar, seksyen, format analisis design |
| `references/sections.md` | Langkah 4: susunan seksyen ikut jenis halaman |
| `references/fonts.md` | Langkah 3: fon display unik (usemodify + Google Fonts) |
| `references/text-effects.md` | Bila hero perlukan tajuk beranimasi (aimotions, 195 gaya) |
| `references/motion.md` | Bila ada animasi: scroll, text reveal, shader, gaya teks aimotions |
| `references/sources.md` | Bila perlu rujukan visual, komponen siap, atau skill luar |
| `templates/starter.html` | Titik mula fail tunggal (token, reset, nav, hero, reveal) |

## Aliran kerja
Tiga peranan, ikut urutan: **pereka** (langkah 1-4: fon, warna, layout, gambar) → **animator** (langkah 5: gerak) → **penyemak** (langkah 6: skor dan baiki). Kit skill luar untuk setiap peranan: `sources.md` § "Kit tiga peranan".

**Peraturan gambar (16 Dis, landing Flexa 3D ditolak "tak cantik langsung").** Setiap halaman perlukan visual SEBENAR yang mengisi 35-55% skrin pertama dan muncul lagi di seksyen bawah. Urutan sumber: (1) foto / screenshot sebenar dia, (2) imej dijana khas dengan Higgsfield atau penjana imej lain ikut arah gaya (macam cover buku Folio), (3) foto stok berkredit yang padan. JANGAN ganti gambar dengan UI, avatar atau mockup yang dilukis dengan kod (canvas/SVG): nampak murah. Kalau tiada gambar dan tak boleh jana, tanya dia dulu sebelum bina.

### 0. Imbas
Ada projek sedia ada? Cari `design.md` / `STYLE.md` / `brand/<brand>/style.json`, fon, warna, framework. Ikut brand yang dah ada. Brand dalam repo ni: `brand/`, character dan kempen dalam `.claude/skills/social-video-scripts/`.

### 1. Brief (tanya SEKALI, satu mesej)
- Untuk siapa dan apa satu tindakan utama (daftar, WhatsApp, beli, book call)?
- Bahan sebenar: logo, gambar produk/orang, screenshot, testimoni SEBENAR, harga, tarikh.
- Bahasa (BM, English, dua-dua) dan pasaran.
- Rujukan yang dia suka (link dari `sources.md` atau mana-mana site).
Kalau dia dah bagi semua, terus jalan. Benda yang tiada: tulis `[ISI SEBENAR: ...]` dalam copy, jangan reka angka, logo klien atau testimoni.

Forex: ikut `compliance.md` skill social-video-scripts (tiada janji profit / win rate, ada amaran risiko). Amway: tiada claim pendapatan.

### 2. Bentuk halaman
Tentukan kerja halaman dalam satu ayat, kemudian susun 5-8 seksyen (lihat `sections.md`, "Susunan ikut jenis"). Setiap seksyen ada satu tugas. Buang seksyen yang tak ada bahan sebenar.

### 3. Arah gaya
Kalau ada site rujukan (dari dia atau `patterns.md`), tulis analisis ikut format kage (`patterns.md` § 5) dulu. Kalau MCP Kage disambung, panggil `design_brief` dengan permintaan dia untuk dapat rujukan terdekat. Cadangkan 3 arah dari `directions.md` yang padan dengan brand, setiap satu: nama, fon, palet (3 swatch), satu ayat rasa, satu site rujukan. Dia pilih (atau Claude pilih kalau dia kata "kau pilih"). Tulis blok **Picks** ringkas dalam fail kerja: arah, resipi hero (H1-H8), fon, token warna, susunan seksyen, satu "signature move" (satu benda yang orang ingat: contoh teks besar ikut scroll, shader latar, grid hairline).

### 4. Hero dulu (satu sampel)
Tunjuk pelan (blok Picks + gambar yang akan dipakai) sebelum tulis kod. Bina hero + navbar sahaja dulu, mula dari `templates/starter.html`. Terbitkan sebagai Artifact (tool `claude-artifacts`, baca `guide` topik pages + design sebelum publish pertama sesi) dan hantar link. Tunggu dia OK. Ini peraturan "satu sampel dulu" repo ni.

### 5. Halaman penuh
Satu momen bergerak setiap halaman (yang orang ingat); selebihnya tenang. Sebelum tulis kod gerak, terangkan apa yang bergerak dan kenapa. Lepas hero lulus, bina seksyen lain. Pakai komponen siap bila padan (skill `21st:21st-ui` untuk React/Tailwind; fail tunggal: tulis sendiri ikut `craft.md`). Gambar: ikut "Peraturan gambar" di atas; seksyen bawah juga perlukan visual, bukan kotak bergaris dan teks sahaja.

### 6. Semak sebelum serah
0. Skor /24 ikut `anti-slop.md` § "Skor /24" SEBELUM baiki, kemudian SELEPAS. Tulis "sebelum → selepas" dalam mesej serah. Jangan serah di bawah 18. Penilai kedua (dipasang 16 Dis): `node ~/.claude/skills/unslop-anything/scripts/detect.js <folder>` (tanpa internet), atau `/unslop-anything review` untuk diagnosis penuh. Untuk gambar berlesen bila dia tiada foto, skill `design-taste-frontend` (Taste) ada `scripts/photos.mjs`.
1. Lalu `anti-slop.md` satu-satu (copy dan visual). Kemudian jalankan linter Hallmark (dipasang 16 Dis): `node ~/.claude/skills/hallmark/scripts/sloplint.mjs <fail.html>`. Betulkan semua `FAIL`, betulkan atau tulis sebab untuk `REFLEX`. Tambah `--render` hanya kalau puppeteer-core dipasang.
2. Buka dalam browser pane: 8 lebar, 320, 375, 414, 768, 1024, 1280, 1440, 1920. Ambil screenshot, semak hero muat 1280x800, teks tak pecah, kontras.
3. Semak `prefers-reduced-motion` dan halaman masih boleh dibaca tanpa JS.
4. Lighthouse kasar: imej `loading="lazy"` bawah fold, fon `display=swap`, tiada lib berat tak perlu.

### 7. Serah
- Semakan: Artifact peribadi (kemas kini link sama untuk v2, v3).
- Projek sebenar: folder `D:\CLAUDE\kerja\web\<projek>\` (fail kerja) atau repo dia sendiri. Jangan simpan dalam folder `D:\Video\`.
- Deploy (Vercel / Netlify / domain) hanya bila dia minta, dan sahkan dulu.

## Mod lain
- **audit `<url atau path>`**: skor /24 ikut `anti-slop.md` + `craft.md`, senarai masalah ikut keutamaan, jangan ubah apa-apa.
- **redesign `<url atau path>`**: kekalkan copy, struktur maklumat dan brand; bina semula visual. Baca site lama dengan browser pane dulu.
- **seksyen sahaja**: "buat pricing / navbar / hero" terus ke langkah 4 untuk seksyen tu.
- **arahan satu perkataan** (gaya Impeccable): "lebih berani", "lebih tenang", "lebih mewah", "lebih mesra", "kurang serabut". Ubah token dan skala sahaja (saiz tajuk, kontras, ruang, bilangan elemen), jangan ubah struktur. Tunjuk skor /24 selepas.

## Skill luar (pilihan, pasang hanya bila dia setuju)
Lihat `sources.md` bahagian "Skill & MCP". Ringkasnya: `21st-ui` dah ada; Hallmark (MIT) untuk lint anti-slop automatik; Astryx (design system Meta) untuk app/dashboard; Hairline untuk ilustrasi garis isometrik interaktif; kit tiga peranan (frontend-design, Taste, genjutsu, GSAP, unslop-anything, Impeccable dan lain-lain) dengan arahan pasang. Pemasangan = muat turun kod luar, jadi minta izin dulu.
