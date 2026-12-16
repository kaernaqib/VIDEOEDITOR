# Taste ringkas (ganti bacaan 120 KB)

Ringkasan skill `design-taste-frontend` (Taste 2.5) yang cukup untuk mod Penuh. Buka fail rujukan Taste yang asal HANYA bila satu langkah gagal dan sebabnya tak jelas.

## Jenis bisnes menentukan segalanya
| Bisnes | data-type / site-kind | Gambar utama |
|---|---|---|
| App, SaaS, panel web, fintech | software / software | UI produk sebagai HTML hidup (app-frame) |
| Produk fizikal | product / other | Foto produk besar, 2+ foto satu skrin |
| Servis (klinik, agensi, coach) | service / other | Foto kerja, pasukan, bilik |
| Tempat (kafe, kedai, gym) | place / other | 12-20 foto, hero foto penuh |
Kesan (shader, gelap, loop) untuk tech sahaja. Lain: foto, tipografi, warna rata.

## Rangka susun atur (yang paling banyak gagal)
- Satu seksyen = tepat 1 atau 2 skrin (`--h:1|2`), hero sahaja di skrin pertama.
- **Rancang ketinggian untuk 3 lebar dari awal**, bukan selepas checker: 1440x900 (kandungan ≤ 708px/skrin), 768x1024 (≤ 832), 390x844 (≤ 700). Kandungan antara 1 dan 2 skrin = potong atau pecah, jangan tunggu FAIL.
- Tablet: seksyen 2-skrin di desktop selalunya jadi 1 skrin di tablet (`--h:1` dalam media 640-1023); panel `--p-h: calc(50svh - 300px)` ikut tinggi skrin.
- Phone: `--hm:2` bila tersusun lebih 1 skrin; FAQ dan footer biasanya perlu ini.
- Dua seksyen tanpa gambar tak boleh bersebelahan (harga, FAQ, ayat besar). Id seksyen harga = `pricing`, FAQ = `faq` (checker kenal nama BI sahaja).
- Checker kira kotak TEKS sebagai kandungan: diagram tanpa label di phone dikira kosong; tambah senarai teks dalam seksyen tu.

## Copy
- H1 = kategori + pembeli/tempat, ≤ 40 aksara, ≤ 3 baris. Satu fakta keras di skrin pertama (harga, nombor, tempat).
- Setiap heading ada kata nama; butang = kata kerja + objek; satu tindakan utama sama ayat di nav, hero, penutup.
- TIADA testimoni, rating, nama pelanggan atau angka rekaan. Tiada label "contoh" pada page. Data dalam mock UI dibenarkan.
- Bajet: tech 60-80 perkataan satu skrin.

## Deal (jangan pilih ikut rasa)
```
node <taste>/assets/layout/deal.mjs --type <type> --has <ui,photo> --history .taste-skill/layout-history.json
node <taste>/scripts/start.mjs deal --page <kind> --trade <saas|cafe|...> --history .taste-skill/history.json
node <taste>/scripts/start.mjs brand --page <kind> --bg .. --ink .. --accent .. --type <id> --radius soft   # warna brand klien
node <taste>/scripts/moments.mjs pick --page <kind> --count 1 --fits section,statement --history .taste-skill/history.json
```
nav-cards / close-photo perlukan foto: tiada foto, deal semula ke nav-centre / close-word.

## Bina dan semak (ikut urutan, jangan ulang semakan penuh setiap baiki)
1. Salin kit `assets` (37 MB) ke folder kerja, mula dari `assets/starter.html`, hero dari `assets/layout/hero-<id>.html`.
2. `icons.mjs scan index.html --out assets/icons --colour` (ikon platform sebenar).
3. `copy-lint.mjs index.html --kind <kind>` (bawah 1 saat).
4. `gate.mjs --start` di awal, `gate.mjs index.html` selepas bina: maksimum 3 round.
5. SEKALI di hujung: `consistency.mjs --widths 1440,820,768,390 --rhythm-widths 1440,820,768,390 --json`, baiki semua dalam satu pusingan, semak sekali lagi.
6. Terbit Artifact: fail yang digunakan sahaja (log pelayan tempatan, biasanya ~45 fail, < 1 MB), bukan seluruh kit.

## Waiver tetap untuk page BM (`.taste-skill/waivers.json`)
```json
[{"check":"copy-headings","target":"<h2 pertama yang dilapor>","reason":"Page dalam BM; checker baca kata nama BI. Heading menamakan bahagian produk dalam BM."},
 {"check":"hero-lines","target":"section.hero h1","reason":"H1 sebenar <N> aksara muat <=3 baris; checker pad ke maxChars hero."}]
```
FAIL kit yang boleh dilaporkan tanpa baiki: `contrast` dalam baris `window` di bawah fade, `scroll-reveal` diagram, `hover-move` kad harga featured.
