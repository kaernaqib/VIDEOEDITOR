---
name: first-million
description: Framework "juta pertama dalam 12 bulan" untuk apa-apa bisnes, gabungan ilmu Kallaway (content, positioning, distribusi ke emel) dan Alex Hormozi (kenderaan bisnes, unit ekonomi LTGP:CAC, Grand Slam Offer, model duit, Core Four leads, lead magnet, jualan 3A / CLOSER). Claude temuduga dia, pilih kenderaan, kira matematik juta terbalik, reka tawaran, cari lorong positioning, bina strategi content 3-2-1 + audience bullseye, enjin leads dan emel, skrip jualan, dan rutin audit data. Guna bila dia kata "first million", "juta pertama", "RM1 juta", "framework kallaway", "hormozi", "/first-million", "macam mana nak buat duit dengan content", "content untuk bisnes", "positioning", "offer", "tawaran", "lead magnet", "high ticket", "closing", atau nak pelan monetize untuk apa-apa bisnes / personal brand.
---

# First Million (Kallaway + Hormozi)

Juta pertama = **kenderaan yang betul** × **tawaran yang orang rasa bodoh tolak** × **unit ekonomi sihat** × **leads yang cukup** × **jualan yang menutup**. Content ialah enjin leads paling murah untuk bisnes berasaskan kepakaran, tapi bukan satu-satunya.

- **Kallaway** (distribusi): skill pakar → content sempit dan advanced → emel. "You don't need more than 25,000 views a video."
- **Hormozi** (ekonomi + tawaran + jualan): pilih kenderaan, LTGP:CAC ≥ 3:1, Grand Slam Offer, Core Four, 1-1-1 (satu produk, satu avatar, satu saluran sampai $1 juta).

## Fail rujukan

| Fail | Bila baca |
|---|---|
| `references/kallaway-framework.md` | **Setiap kali.** 5 permainan, piramid format + garis merah, 4 cara menonjol, DCT, bullseye, 3-2-1, tangga kepercayaan, sewa vs milik, lead magnet sejajar, metrik. |
| `references/hormozi-framework.md` | **Setiap kali.** Idiot index (5 kenderaan), unit ekonomi, value equation + Grand Slam Offer, model duit, Core Four + affiliate, lead magnet (3 jenis, 4 cara hantar, nama), jualan (BANT, 3A, CLOSER), proof > promise, 70-20-10, $100K pertama. |
| `references/interview.md` | Fasa 1. |
| `references/data-workflow.md` | Fasa 6 dan 9. Data niche dengan Apify / `content-outlier-analyzer`, YTPuller, Zernio. |
| `templates/pelan.md` | Format output. |
| `scripts/million_math.py` | Fasa 3. Matematik juta terbalik + LTGP:CAC + payback + had hipotetikal. |

## Aliran kerja (9 fasa)

Ikut urutan. Kalau dia cuma nak satu bahagian (cth. "reka offer", "buat lead magnet"), terus ke fasa tu, tanya input minimum fasa tu.

### Fasa 0. Matlamat + permainan
Matlamat akhir (pendapatan, aliran tunai, nilai syarikat?) dan kerja ke belakang. Lima permainan content (Kallaway). Skill ni untuk **autoriti / produk yang perlu diterangkan**. View maxing dalam kategori sesak = permainan kalah. Kalau duit peribadi masih sempit, mula dengan asas $100K pertama Hormozi (potong kos, 4-4-4).

### Fasa 1. Temuduga + semakan skill
`references/interview.md`. Skill top 10% (ideal 1%)? Kalau belum: pelan bermula dengan bina skill (Kallaway 18 bulan; Hormozi: 10,000 iterasi, analisis top 10%, upah mentor 1-1), content jadi dokumentari.

### Fasa 2. Kenderaan (idiot index)
Petakan setiap calon bisnes pada 5 kategori Hormozi. Elak komoditi berat buruh. Bisnes pakar (kategori 3) sesuai dengan content tapi susah dijual; nyatakan. Cari sudut kategori 5 (arbitraj permintaan: pelanggan berusia, regulasi baru, bisnes "tak glamor"). Kalau dia ada beberapa idea, beri skor dan cadang satu.

### Fasa 3. Unit ekonomi + matematik juta
Kira LTGP (bukan revenue), CAC penuh (iklan + gaji + software), LTGP:CAC (≥ 3:1), payback, had hipotetikal. Kemudian ke belakang: klien → consult → emel → views.

```
python .claude/skills/first-million/scripts/million_math.py --price 8500 --margin 0.6 --recurring 2000 --rec-margin 0.7 --churn 0.03 --cac 1500
python .claude/skills/first-million/scripts/million_math.py --price 3000 15000 50000 --margin 0.6
```

Semua kadar = **andaian**; tandakan dan cadang ujian 30 hari. Sasarkan gross profit 30 hari pertama ≥ 2 × CAC (pelanggan bayar untuk cari pelanggan seterusnya). Views satu video yang diperlukan jauh atas 25k → masalah **tawaran**, bukan content.

### Fasa 4. Tawaran + model duit
1. Pasaran lapar: sakit, kuasa beli, mudah disasar, berkembang.
2. Grand Slam Offer: senarai semua masalah → penyelesaian → cara hantar → potong / susun → penguat (scarcity, urgency, bonus, **jaminan**, nama MAGIC). Naikkan value equation dengan kurangkan masa dan usaha.
3. Model duit: attraction (lead magnet / percubaan) → teras → upsell / downsell → **continuity**. Harga: naik sampai orang mula tolak.
4. Hasil: satu ayat tawaran + tangga harga + jaminan.

### Fasa 5. Positioning
Bandingkan bukti pesaing; kalahkan atau pindah sub-lorong. Roda positioning 7 hiris (adaptasi). **"Tunjuk apa hanya kau boleh tunjuk, kata apa hanya kau boleh kata"**: cari benda 1-of-1, walau dalam lopak kecil. Kedalaman level 4-6/10 untuk pembeli kaya.

### Fasa 6. Strategi content (enjin perhatian)
Piramid format + garis merah (mula di **aplikasi** untuk niche sesak), audience bullseye 5 gelang, **3-2-1** (7 video seminggu), DCT, topic TAM × shock, 2 momen mentol satu video. Hook: tulis dari kepala → semak data → tweak; formula Hormozi proof-promise-plan; potong saat lewah di depan. Bahasa darjah 3-5. 70-20-10: salin yang menang. Script → skill `viral-content` (forex / Amway: `social-video-scripts` menang).

### Fasa 7. Leads + emel (Core Four)
1. Pilih **satu** saluran utama (1-1-1), 4 jam pertama setiap hari. Content biasanya utama; tambah **warm outreach** untuk 90 hari pertama (paling laju untuk klien pertama) dan **affiliate** (bisnes yang dah ada pelanggan kau: emel manual 20 sehari).
2. Lead magnet setiap video: jenis (dedah masalah / percubaan / satu langkah), cara hantar, **nama diuji** (poll audiens), sejajar dengan sakit dalam video, jangan selesaikan masalah teras. Komen kata kunci → emel.
3. Tapis dengan soalan BANT; tak layak → versi automatik.
4. Nurture emel: give : ask ≈ 3.5 : 1. Funnel satu masalah: video → LM → low-ticket → high-ticket.

### Fasa 8. Jualan
Video pra-jual sebelum call; borang BANT; skrip call ikut CLOSER; senarai bantahan biasa + reframe 3A dan straw man setiap satu. Hanya jual pada yang layak. Jejak: tempah → hadir → tutup.

### Fasa 9. Bukti, ukur, skala
- Bukti dulu: kerja percuma / beta untuk testimoni kalau tiada bukti. Proof > promise.
- Metrik Kallaway (views, followers, conversions) + leading indicator Hormozi untuk setiap langkah funnel; attribution tracking.
- Audit channel 2 minggu sekali, niche sebulan sekali. Skala ikut **lebih > lebih baik > baru**; fikir dalam gandaan 3x.

## Peraturan

- **Tak perlu bisnes spesifik untuk mula.** Belum pilih: jalankan Fasa 0-4 dengan 2-3 senario tawaran, bandingkan dalam satu jadual (kenderaan, LTGP:CAC, views/video perlu, kesesuaian skill), cadang satu.
- Jangan reka angka, testimoni atau bukti. `[ISI SEBENAR]` / `[ANDAIAN: ...]`. Nyatakan fakta, beritahu kebenaran.
- Kadar conversion = andaian sampai diuji.
- Pelan strategi, bukan nasihat kewangan / pelaburan. Jangan janji pendapatan. Forex: tiada janji profit / win rate (`social-video-scripts/compliance.md`).
- Rujukan Hormozi bertanda [B] dari buku, bukan transkrip: jangan petik sebagai kata-kata tepat.
- Output dalam format `templates/pelan.md`. Simpan dalam `plans/first-million/<slug>/<tarikh>-pelan.md` hanya bila dia lulus.
- Satu sampel dulu: kalendar minggu 1 (7 video + 7 lead magnet) dan skrip jualan pertama, tunggu semakan sebelum bulan penuh.
