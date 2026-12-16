# Corak dari galeri (kajian 16 Dis 2026)

Dikaji secara visual: 36 hero di supahero.io (dari ~600), navbar.gallery (desktop, full screen, mobile), kage.design (format analisis design), originkit.dev (92 seksyen), scrolltide.co (template percuma), motionsites.ai. Nama dalam kurungan = site sebenar yang boleh dibuka di `https://supahero.io/hero/<nama>` untuk rujukan visual.

**Peraturan rujukan:** ambil struktur, skala, ritma dan rasa. Jangan salin copy, logo, warna jenama atau gambar site orang.

## 1. Lima hukum hero yang berulang

1. **Satu objek wira.** Hampir setiap hero yang bagus ada SATU benda besar yang hanya brand tu ada: produk 3D bercahaya (resend: kiub kaca; raycast: jalur merah 3D), foto cut-out orang (lando-norris), screenshot produk sebenar penuh lebar (linear, attio), objek produk (kettmeir: botol wain dalam arca; royal-beverage: air dipercik). Hero teks sahaja jarang, dan bila ada, tipografinya sendiri jadi objek (rejouice: wordmark selebar skrin).
2. **Skala ekstrem, bukan sederhana.** Dua kem sahaja: (a) headline gergasi condensed huruf besar memenuhi lebar (wise, charles-leclerc, red-antler, sling-money, payy), atau (b) headline sederhana 40-56px dengan objek/produk yang besar (linear, attio, superpower). Elak tengah-tengah: headline 64px + gambar 40% = rupa template.
3. **Lapisan teks dan objek.** Objek diletak DI DEPAN headline sehingga menutup sebahagian huruf (royal-beverage, red-antler, motionsites "Nectar"), atau objek menggantikan huruf (originkit Hero 51: dua bola mata ganti "oo"). Ini teknik paling cepat untuk rasa "studio". Sama keluarga dengan gaya "word behind head" dalam skill caption repo ni.
4. **Satu warna latar penuh yang berani**, bukan putih/kelabu: hijau hutan (ramp), limau asid (payy), biru elektrik (the-flow-party), magenta (digital-design-days-x), oren tomato (originkit CTA 04), sage (more-nutrition). Satu warna, rata, sampai tepi skrin.
5. **Nav kecil dan senyap.** Dalam semua hero terbaik, nav ialah baris nipis 12-14px; hero yang bercakap.

## 2. Resipi hero (pilih satu, tulis dalam Picks)

| Kod | Resipi | Contoh | Sesuai |
|---|---|---|---|
| H1 Produk-dulu | Headline sederhana tengah/kiri, screenshot produk sebenar penuh lebar di bawah (kadang condong perspektif), baris logo | linear, attio, zed | SaaS, app, dashboard |
| H2 Objek bercahaya | Latar hitam, satu objek 3D/kaca bercahaya di kanan atau tengah, headline kiri pendek | resend, raycast, metalab | AI, tech, produk premium |
| H3 Poster gergasi | Headline condensed huruf besar memenuhi lebar, objek/foto bertindih | wise, red-antler, royal-beverage, payy | brand berani, F&B, fintech pengguna |
| H4 Foto penuh + tajuk | Foto/video full-bleed digelapkan, tajuk condensed putih tengah | charles-leclerc, did-global-cinema, scrolltide Glacier | event, sukan, filem, launch |
| H5 Potret cut-out | Orang dipotong dari latar, besar di tengah, aksen satu warna neon | lando-norris, tbh | personal brand, atlet, coach |
| H6 Editorial serif | Kertas krim, serif besar (kadang italic sebahagian ayat), still-life produk | kettmeir, casa-lunara, jackandjill (kage) | mewah, wain, fesyen, HR premium |
| H7 Wordmark gergasi | Nama brand selebar skrin, kandungan kecil di bawah | rejouice, more-nutrition | studio, agensi, brand produk |
| H8 Orbit produk | Headline kecil tengah, kad/produk terapung mengelilingi | superpower, shapefest | marketplace, katalog |

## 3. Navbar (navbar.gallery, 532 navbar)
- **Desktop SaaS:** mega menu dengan kad pratonton bergambar + ayat ringkas setiap item (grok, plastic, oncourse). Hanya bila ada >6 halaman.
- **Full screen (106 contoh):** (a) panel sisi meluncur dengan link serif besar di atas foto (tengile-malamala); (b) link condensed gergasi memenuhi skrin atas warna neon (tux); (c) split: imej kiri, link kanan + maklumat hubungan (clonix); (d) kad menu terapung bersudut bulat di tengah halaman (plasma).
- **Mobile:** panel terapung dengan margin 12-16px dari tepi (bukan full-bleed), sudut bulat, butang tutup jelas, CTA dipin di atas (oncourse, baukit); senarai akordion tinggi penuh (rox); kad bergambar kecil setiap link (traced).
- Peraturan Hallmark: nav default (logo kiri, link tengah, butang kanan, garis bawah) = REFLEX. Pilih bentuk dan namakan: buang garis, kurangkan link, atau guna pil terapung.

## 4. Seksyen (originkit 92 seksyen, kage 3,500 komponen)
- **Stats:** angka gergasi dalam petak bertekstur (batu, kertas, logam) dengan label kecil (originkit Stats 01). Angka sebenar sahaja.
- **CTA:** latar warna penuh + objek fizikal (surat khabar, tiket, produk) separuh keluar dari bawah (originkit CTA 04).
- **Lampu sorot:** satu pancaran cahaya menegak di atas hitam, headline kuning di bawahnya (originkit Hero 48). Sesuai pengumuman/event.
- **Testimoni:** karusel video pendek + nama sebenar (jackandjill).
- **Stat berbaris:** baris dipisah garis hairline, angka serif gergasi (jackandjill).
- **Latar WebGL:** originkit ada 873 komponen termasuk latar beranimasi (Glimmer Vale, Globe, Wire Terrain, Cloud Sky) dengan prop warna/kelajuan. Guna satu sahaja, di hero.

## 5. Format analisis design (cara kage.design)
Sebelum bina, tulis analisis rujukan dalam format ini (juga untuk audit):
1. **Satu perenggan rasa:** fon display vs teks, ritma seksyen (lapang / padat), warna, satu butiran kecil yang bagi watak.
2. **Tag:** jenis halaman, gaya (minimal, editorial, dark, bento, brutalist, playful), industri, 3 warna, ciri (#serif-display #pill-ctas #big-stat-numerals ...).
3. **Pecahan komponen:** senarai seksyen ikut turutan, setiap satu nama fungsi (Nav minimal, Hero marketplace tengah, Split dua audiens, Jalur logo, Perjalanan bertab, Karusel kisah, Metrik impak, CTA misi editorial, Footer).
Kemudian reka yang ASLI ikut struktur dan ritma tu, bukan jenama dan copy dia.

## 6. Prinsip halaman event / launch (scrolltide "Glacier")
Halaman satu pengumuman = poster dengan satu tugas. Semuanya tengah, satu kenyataan memenuhi viewport, gerak perlahan. Buang features grid, testimoni dan nav panjang; mesej kedua letak di halaman seterusnya. Terpakai terus untuk landing bootcamp / launch / event.

## 7. Gambar untuk hero (motionsites, scrolltide)
Galeri premium hampir semuanya guna **gambar sinematik janaan AI** sebagai objek hero: bangunan dalam pembinaan waktu senja (Construction Firm), tanglung bercahaya atas hitam (Lantern Glow), kapal layar malam (Yacht Charter), ilustrasi ukiran dakwat (Abyssal Ink). Untuk brand tanpa foto sendiri: jana SATU imej hero dengan Higgsfield / model imej (arah cahaya, palet ikut token), bukan stok. Untuk brand peribadi / vlog: guna foto dia sendiri (peraturan repo).
