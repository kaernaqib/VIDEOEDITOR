# Format @hiking_aesthetics (30 reel, 28 Dis 2026)

Sumber: 30 reel yang dipulangkan Apify, tarikh 17 Jul 2025 hingga 17 Dis 2026 (campuran, bukan semestinya 30 terbaru). Nombor di bawah ikut urutan fail.
Video, contact sheet dan data: `D:\CLAUDE\kerja\_ref\hiking_aesthetics\` (`video/`, `sheets/s1-s5.jpg`, `reels.json`, `analisis.json`).
Ukuran dalam piksel untuk kanvas 1080x1920.

## Formula

**1 shot + 1 quote statik + 1 lagu tenang + caption panjang = reel 7 saat.**

| Perkara | Apa yang dia buat | Bilangan |
|---|---|---|
| Panjang | median 7.0 s, julat 4.8-12.0 s | 30 |
| Shot | satu shot sahaja, tiada potongan, tiada transisi | 30/30 |
| Teks | satu quote, tiada animasi, kekal sampai habis | 30/30 |
| Panjang quote | median 18 perkataan, julat 9-42 | 30 |
| Orang | ada pendaki dalam 16, hampir semua dari belakang; 14 pemandangan sahaja | 30 |
| Handle bawah quote | 12 ada, 18 tiada | 30 |
| Bercakap / voiceover | tiada (satu reel ada lirik samar) | 27 yang ada audio |
| Kuat bunyi | -14 LUFS | 27/27 |

Reel 11, 13, 26 dimuat turun tanpa audio. Lagu 13 dan 26 ditanda "unavailable" oleh IG.

## Tiga susun atur teks

| | A. Kiri tebal | B. Tengah tebal | C. Kecil nipis |
|---|---|---|---|
| Reel | 1 3 5 6 7 9 10 13 14 16 17 18 19 25 26 29 (16) | 8 15 21 22 24 27 30 (7) | 2 4 11 12 20 23 28 (7) |
| Fon | Playfair Display Bold | Playfair Display Bold (30: sans tebal) | serif nipis gaya Cormorant / Playfair Regular (20: sans nipis) |
| Saiz | ~44 px biasa; kecil 30 px, besar 60+ px | 32 px (2 baris) atau ~45 px (6-7 baris) | ~32 px |
| Jarak baris | ~1.15x | ~1.1x | ~1.1x |
| Letak x | mula 0.14-0.29 lebar | tengah | tengah (2 11 23 28) atau kiri |
| Jarak huruf | biasa (17: renggang) | renggang sedikit untuk 8 15 22 | biasa |
| Views median | 23.1k | 32.6k | 24.1k |
| Like / views median | 4.4% | 4.7% | 5.5% |

- Baris pertama biasanya pada y 0.20-0.43 (median ~0.34): di langit, kabus atau lereng gelap, bukan atas orang. Luar biasa: 3 dan 20 (~0.6).
- Warna putih, tiada kotak atau outline. Terbaca sebab latar digelapkan.
- Italic jarang: cuma 15 dan 19, pada satu kata kunci.
- Kebanyakan reel Jul-Okt 2026 dalam sampel guna C; Nov-Dis 2026 kembali ke tebal dengan huruf renggang (8 15 17 22).

## Shot

- Pegun / tripod: air, awan atau orang bergerak sedikit (2 11 12 14 19 25 30).
- Berjalan ke depan: jambatan, jalan, laluan (3 9 10 24).
- Orang berjalan menjauhi kamera atau masuk ke pemandangan (1 5 6 7 18 23 26 29).
- Pan / dron perlahan (4 8 15 22 28).
- Orang kecil dalam alam besar; ruang kosong di atas untuk teks.

## Warna

- Gelap: kecerahan purata median ~82/255. Putih dipotong (persentil 98 biasanya 140-180), jadi langit tak pernah putih menyala.
- Langit teal atau krim / kelabu, hijau jadi olive, daun oren dan perang dikekalkan.
- Reel dengan langit teal kuat: 1 6 7 9 21 24 26 29. Paling dekat dalam skill: grade `cinematic`; untuk mendung `moody`.

## Struktur quote

| Struktur | Reel | Contoh asal kita |
|---|---|---|
| Bukan X, tapi Y | 6 10 13 23 26 28 | "Yang penat cuma kaki. Yang pulih tu kepala." |
| Alam ajar kau | 1 3 14 25 27 | "Biar denai ajar kau, lambat pun tetap sampai." |
| Mungkin inilah... | 2 4 23 28 | "Mungkin sebab tu kita bangun pukul 3 pagi untuk tengok kabus." |
| Beban jadi ringan | 1 16 | "Beg makin berat, tapi kepala makin ringan." |
| Kau rindu tempat ni | 8 15 22 | "Badan kau dah balik kerja. Hati kau masih tertinggal kat puncak." |
| Bandar lawan alam | 11 12 21 24 | "Lampu isyarat suruh kau berhenti. Bukit ajar kau bila nak berhenti." |
| Pendek, gambar yang jawab | 20 30 | "Pejabat aku, setiap hari Ahad." |

Tulis quote sendiri. Jangan salin atau terjemah terus quote dia.

## Caption

Median 85 perkataan dan 8 hashtag. Susunan biasa: ulang idea quote, 2-4 ayat refleksi, kemudian tag. Hanya 10 daripada 30 ajak follow / join.
Hashtag paling kerap: #hiking #hikingquotes #hiker #hikinglife #nature #hike #naturequotes.

## Apa yang paling laju

Median 24.1k views. Tertinggi: #26 (404k), #16 (95k), #6 (64k), #9 (59k), #28 (49k), #30 (46k), #8 (43k), #13 (41k).

- Quote panjang (27+ perkataan): median 42k, 6 reel. Quote 15-21 perkataan: 22k, 15 reel. Quote 9-14: 28k, 9 reel. Mungkin sebab orang perlu tonton semula untuk habis baca; ini tekaan.
- Dia ulang quote yang sama dengan klip lain: 26 (404k) → 13 (41k), dan 28 (49k) → 23 (21k). Ulangan tak capai tahap asal, tapi 13 masih atas median.
- Sampel kecil, views terkumpul ikut umur post dan #26 jauh dari yang lain. Anggap sebagai benda untuk diuji.

## Resipi

1. Satu shot stabil 7-8 s (10-12 s kalau quote panjang), orang dari belakang atau pemandangan, ada ruang gelap di atas.
2. Grade `cinematic` atau `moody`.
3. Quote 12-20 perkataan, atau uji 30-40 perkataan yang tak sempat dibaca sekali tonton.
4. Teks dari frame pertama, tiada fade. Mula y ~0.34.
5. Lagu tenang tanpa vokal, -14 LUFS.
6. Caption: quote dihuraikan dalam 2-4 ayat + 5-8 hashtag.

Plan untuk susun atur A (dalam `cinematic_quote.py`):

```json
{"mode": "quote", "grade": "cinematic", "music": "piano",
 "shots": [{"file": "KLIP.MOV", "s": 0, "d": 7.5, "move": "none"}],
 "quote": {"text": "Kabus tak pernah tergesa nak hilang. Kau pun tak perlu tergesa nak sampai.",
           "x": 0.155, "y": 0.34, "width": 0.50, "size": 44, "leading": 1.16, "handle": "@akaun"}}
```

Skrip belum ada teks rata tengah, jarak huruf atau fon nipis, jadi susun atur B dan C belum boleh dirender.
