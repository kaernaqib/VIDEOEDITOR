# Gaya poster-frame

Diluluskan 19 Nov 2026 pada reel 01 projek 1228. Sejak 30 Dis 2026 ini gaya untuk vlog dan klip podcast; default reel orang bercakap ialah `highlight-pause` (brand V5). Spesifikasi:

- Kanvas 9:16 (1080x1920). Ikut "gradient frame": poster di atas (0 hingga ~610, pudar ke hitam antara y 300 hingga 470), video landskap dikecilkan ke jalur ~4:3 di tengah (y 608 hingga 1414), dan bahagian bawah hitam.
- **Poster:** SATU poster umum untuk semua klip dalam siri, gaya thumbnail YouTube: kolaj 2-3 gambar dia sendiri di tempat cantik, warna terang, tajuk kuning bergradien dengan outline hitam (cth. "DAY 1 DI MELBOURNE"). Poster tak perlu berkait dengan isi klip. Muka mesti berada di atas headline. Buat dengan `make_poster.py`.
- **Headline hook:** 2 baris Impact huruf besar, satu baris ungu `#CA00FF` dan satu putih, di y ~375 dan ~482.
- **Tiada capsule/pill** di bawah headline.
- **Subtitle:** di bawah video (y ~1466), 1-3 perkataan, Segoe UI Bold, putih dengan satu perkataan ungu `#A773F8` dan glow ungu. JANGAN guna gaya putih bertukar kuning (karaoke); dah dicuba dan ditolak.
- **SFX / bunyi meme** di bahagian kelakar atau penting, 3-5 bunyi satu klip, volume rendah. Pustaka ada dalam `D:\CLAUDE\kerja\_sfx\library.json`.
