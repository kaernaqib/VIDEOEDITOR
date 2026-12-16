# Teks hero beranimasi (aimotions.art)

aimotions ada 195 gaya animasi teks dalam 12 kategori (Reactive, Ink & Hand-drawn, Paper & Craft, Retro Computing, Analog Video & Glitch, Print & Design Movements, Kinetic Typography, Materials & 3D, Generative & Math, Light & Shaders, Film Titles, Sci-fi UI & Modern Web).

**Lesen (dari llms.txt mereka):** prompt bebas disalin, diubah dan diguna untuk projek peribadi dan komersial, tanpa kredit. TAPI menerbit semula koleksi atau sebahagian besarnya perlu kebenaran bertulis. Jadi: JANGAN simpan prompt dalam repo ni. Ambil satu prompt bila perlu.

## Cara guna
1. Pilih slug dari jadual bawah (atau cari di https://aimotions.art).
2. Baca prompt: `https://aimotions.art/styles/<slug>.md` (web-fetch atau browser pane). Indeks penuh: `https://aimotions.art/prompts.json`.
3. Ganti `[TEXT]` dengan perkataan headline, ganti warna/fon dengan token brand.
4. Tambah brief tajuk website (ringkasan dari llms.txt mereka): perkataan sebenar kekal sebagai `<h1>` (boleh dipilih, dibaca pembaca skrin dan enjin carian), saiz cair dari 360px hingga desktop tanpa anjakan layout, ringan, ada fallback statik dan `prefers-reduced-motion`.
5. SATU tajuk sahaja satu halaman. Selebihnya halaman tenang.

## Pilihan ikut arah gaya (directions.md)

| Arah | Slug | Tech | Rasa |
|---|---|---|---|
| Editorial Mewah | `scramble-decode` | CSS | huruf berpusing melalui pelbagai fon lalu kunci jadi serif elegan |
| | `copperplate-calligraphy` | canvas | pen celup menulis skrip copperplate |
| | `letterpress-wood-type` | canvas | huruf kayu ditekan dalam kertas kapas tebal |
| Gelap Teknikal | `keynote-reveal` | CSS | kabur ke tajam atas pentas hitam, isi gradient, satu jalur cahaya |
| | `terminal-cli` | CSS | sesi terminal menaip lalu keluarkan banner blok |
| | `variable-weight-proximity` | CSS | huruf membengkak dari halus ke tebal ikut kursor |
| | `split-flap-board` | CSS | papan berlepas mekanikal berhenti satu-satu pada perkataan |
| Sinematik | `epic-trailer-title` | WebGL | huruf keluli dari awan ribut, push-in perlahan |
| | `volumetric-god-rays` | WebGL | matahari di belakang dinding batu, cahaya tembus huruf |
| | `film-noir-blinds` | WebGL | bayang bidai tingkap atas perkataan, asap |
| | `spotlight-reveal` | WebGL | lampu suluh ikut kursor atas kertas hitam timbul emas |
| Swiss Minimal | `swiss-grid` | CSS | modul merah hitam putih masuk grid 6 kolum |
| | `slice-and-split` | CSS | perkataan dipotong jalur, lompat dan bercantum ikut beat |
| Bento Produk | `bento-grid-reveal` | CSS | kad bento melompat masuk, tiga membawa perkataan |
| | `gradient-mesh` | WebGL | jaring warna lembut mengalir di belakang headline |
| | `refractive-glass` | WebGL | huruf kaca tebal membengkokkan latar berjalur |
| Playful Pastel | `kawaii-pastel` | CSS | huruf pastel bermuka comel pop macam jeli |
| | `inflated-balloon-type` | WebGL | huruf foil mengembang jadi belon berkilat |
| | `squash-and-stretch` | CSS | huruf jatuh, penyek, melantun |
| Brutalist Moden | `marquee-poster-rows` | CSS | baris condensed gergasi bergerak arah berselang |
| | `stomp-cuts` | CSS | potongan ikut beat, layout baru setiap ketukan |
| | `ransom-note-collage` | CSS | huruf potongan majalah, zine punk |
| | `halftone-pop-comic` | canvas | panel komik, titik halftone |
| Mewah Gelap Emas | `gold-foil-emboss` | WebGL | foil emas ditekan panas atas kertas gelap, kilauan perlahan |
| | `art-deco-sunburst` | WebGL | sinaran emas art deco atas hitam |
| | `premiere-searchlights` | WebGL | lampu sorot premier di belakang langit kota |
| | `carved-marble` | WebGL | perkataan dipahat dalam marmar putih |

Utamakan CSS / SVG (ringan, jalan di telefon). WebGL hanya untuk satu hero dan mesti ada fallback gambar statik.
