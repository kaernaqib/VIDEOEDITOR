# Craft: peraturan asas

Sebab website nampak "international": sistem yang konsisten, bukan hiasan. Semua nilai datang dari token dalam `:root`. Tiada warna atau fon literal di luar blok token.

## Typography
- Maksimum 2 keluarga fon (display + teks). Fon ketiga hanya untuk satu peranan kecil (mono untuk angka/kod).
- Maksimum 3 berat setiap halaman.
- Body 16-18px, line-height 1.5-1.65, lebar baris 45-75 aksara (`max-width: 65ch`).
- Display: line-height 1.0-1.1, letter-spacing -0.02 hingga -0.04em. Saiz guna `clamp()`, contoh `clamp(2.75rem, 1.6rem + 5vw, 6.5rem)`.
- Headline: 3-8 perkataan. Panjang = kecilkan saiz, jangan pecah 4 baris.
- `text-wrap: balance` untuk heading, `text-wrap: pretty` untuk perenggan.
- Angka dalam jadual/harga: `font-variant-numeric: tabular-nums`.
- Skala jenis (nisbah ~1.25): 13 / 15 / 17 / 21 / 26 / 33 / 42 / 56 / 72 / 96.

## Warna
- Tulis dalam OKLCH: `--paper`, `--ink`, `--muted`, `--rule`, `--surface`, `--accent`, `--accent-ink`.
- Jangan `#000` atau `#fff` tulen. Gelap: L 0.13-0.18 dengan sedikit chroma. Terang: L 0.96-0.985.
- Satu accent sahaja, chroma 0.12-0.22, guna sebagai isyarat (CTA, satu perkataan, garis aktif), bawah ~5% skrin.
- Kontras body minimum 4.5:1 (sasaran 7:1). Teks muted pun mesti lulus 4.5:1.
- Gradient: maksimum 3 stop, warna berjiran (bukan ungu-biru, bukan ungu-pink).

## Ruang dan grid
- Skala ruang: 4 · 8 · 12 · 16 · 24 · 32 · 48 · 64 · 96 · 128 · 160 px sebagai token `--s-1`..`--s-11`.
- Container: `min(1320px, 100% - 2*gutter)`, gutter `clamp(20px, 4vw, 48px)`.
- Jarak antara seksyen 96-160px di desktop, 64-96px di telefon.
- Grid 12 kolum di desktop. Pecahkan simetri: 7/5, 8/4, offset 1 kolum. Tiga tile sama lebar dengan icon = rupa template.
- Tangga permukaan (pilih yang paling ringan dulu): ruang kosong → garis hairline 1px `--rule` → latar ditint → kad. Tiada kad dalam kad. Satu gaya bayang sahaja.
- Radius konsisten: pilih satu (0, 6, 12, atau 20) + pill untuk butang kalau arah gaya perlukan.

## Komponen
- Satu gaya butang utama setiap halaman. Butang kedua = teks bergaris atau outline.
- Saiz sentuh 44-52px. Semua state: hover, focus-visible (outline 2px offset 2px), active, disabled.
- Navbar satu baris, 56-80px, sticky dengan latar blur hanya selepas scroll. Telefon: menu skrin penuh, bukan dropdown kecil.
- Borang: label di atas input, border tetap, focus guna outline. Mesej ralat sebenar.
- Ikon: satu set (Lucide / Phosphor) satu ketebalan. Bukan emoji.

## Imej
- Bahan sebenar dulu: gambar orang/produk/tempat dia, screenshot produk sebenar.
- Screenshot: bingkai hairline atau tiada bingkai. Jangan lukis chrome browser palsu.
- Gambar orang: grade seragam (satu LUT/penapis CSS sama untuk semua).
- Tiada gambar stok generik "orang senyum depan laptop".
- `width`/`height` atau `aspect-ratio` pada semua imej (elak layout lompat). WebP/AVIF, `loading="lazy"` bawah fold.

## Motion
- Animasikan `transform` dan `opacity` sahaja (filter blur boleh untuk teks pendek).
- Easing token: `--ease-out: cubic-bezier(.16,1,.3,1)`, `--ease-in-out: cubic-bezier(.65,0,.35,1)`. Bukan `ease` atau `linear` untuk UI.
- Tempoh: 150ms (hover), 250ms (state), 500-800ms (reveal).
- Satu jenis reveal sahaja satu halaman, stagger 40-80ms.
- Kandungan mesti nampak tanpa JS (`.js .reveal` baru disorok).
- `@media (prefers-reduced-motion: reduce)` matikan semua gerak.
- Tiada `transition: all`. Tiada karusel auto tanpa butang pause.

## Responsif
- Reka desktop 1440 dan telefon 375 serentak. Hero telefon: headline muat 3-4 baris, CTA nampak tanpa scroll.
- Hero tinggi ikut kandungan + padding, bukan `100vh` (rosak di telefon). Kalau perlu penuh skrin, `min-height: 100svh`.

## Copy
- Ayat pendek, kata kerja aktif, spesifik. Satu idea satu ayat.
- Headline = hasil atau situasi pembaca, bukan nama syarikat.
- CTA = tindakan sebenar ("Tempah tempat", "WhatsApp kami"), bukan "Ketahui lebih lanjut".
- BM: santai-profesional, elak terjemahan kaku. Istilah Inggeris yang biasa dipakai pasaran (trading, live, setup) boleh kekal.
