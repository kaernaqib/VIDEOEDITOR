---
name: first-million
description: Framework "juta pertama dalam 12 bulan" guna content, berasaskan ilmu Kallaway (podcast Open Residency, Okt 2026). Tak terikat pada mana-mana bisnes - Claude temuduga dia (skill, tawaran, pelanggan ideal, bukti), kira matematik juta terbalik (berapa klien, consult, leads, emel, views), cari lorong positioning, bina strategi content 3-2-1 + audience bullseye, tangga kepercayaan, enjin lead magnet ke emel, dan rutin audit data. Guna bila dia kata "first million", "juta pertama", "RM1 juta", "framework kallaway", "/first-million", "macam mana nak buat duit dengan content", "content untuk bisnes", "positioning", "lead magnet", "high ticket", atau nak pelan monetize content untuk apa-apa bisnes / personal brand.
---

# First Million (ilmu Kallaway)

Content bukan bisnes. Content ialah pembesar suara untuk **skill pakar** yang dijual melalui **tawaran high-ticket, margin tinggi**, kepada **audiens sempit yang bernilai**, yang dipindah dari platform sewa ke **senarai emel milik sendiri**.

Tesis utama (Kallaway): "You don't need more than 25,000 views a video" untuk bina bisnes tujuh angka. Yang perlu: skill sebenar, tawaran yang sejajar, dan content yang menapis pembeli, bukan mengumpul penonton.

## Fail rujukan

| Fail | Bila baca |
|---|---|
| `references/kallaway-framework.md` | **Setiap kali.** Semua framework Kallaway dengan penerangan: 5 permainan content, piramid format + garis merah, 4 cara menonjol, DCT, topic TAM × shock, audience bullseye, 3-2-1, tangga kepercayaan, bukti 1-of-1, sewa vs milik, lead magnet sejajar, metrik, polish. Dengan masa dalam video. |
| `references/interview.md` | Fasa 1. Soalan temuduga (niche interviewer + inventori bukti + semakan skill). |
| `references/data-workflow.md` | Fasa 5 dan 7. Cara kumpul data niche (outlier score, watch list, deep analyze) guna alat yang ada dalam repo ni (Apify / `content-outlier-analyzer`, YTPuller, Zernio analytics). |
| `templates/pelan.md` | Format output pelan penuh. |
| `scripts/million_math.py` | Fasa 2. Kalkulator matematik juta terbalik. |

## Aliran kerja (7 fasa)

Ikut urutan. Setiap fasa hasilkan satu bahagian dalam pelan (`templates/pelan.md`). Kalau dia cuma nak satu bahagian (cth. "buat lead magnet"), terus ke fasa tu tapi tanya input minimum yang fasa tu perlukan.

### Fasa 0. Pilih permainan
Tanya matlamat akhir dan kerja ke belakang. Lima permainan content (lihat rujukan): kemasyhuran arus perdana, fandom kategori (brand deal), jual produk komoditi, jual produk yang perlu diterangkan, kumpul autoriti (servis / coaching / B2B). Skill ni dibina untuk **permainan autoriti + produk** (lead gen ke high-ticket). Kalau dia pilih "view maxing / brand deal" dalam kategori sesak, beritahu terus terang: Kallaway kata itu permainan yang kalah untuk bermula sekarang, kecuali kategori masih kosong (cth. robotik).

### Fasa 1. Temuduga + semakan skill
Guna `references/interview.md`. Enam soalan teras + inventori bukti. Kemudian **gut check skill**: adakah dia top 10% (ideal top 1%) dalam satu skill? Kalau tidak, pelan bermula dengan fasa "bina skill" (Kallaway: 18 bulan, satu video sehari, 8 jam satu video) dan content jadi dokumentari pembelajaran tu, bukan kepakaran palsu. Sebab: tanpa skill sebenar, tiada pandangan non-obvious, jadi tiada kepercayaan.

### Fasa 2. Matematik juta (terbalik)
Juta = bilangan klien × harga × margin. Contoh Kallaway: pakar bedah plastik, facelift ~$100k, margin 50% → 20 klien tambahan setahun = $1M bersih. Jalankan:

```
python .claude/skills/first-million/scripts/million_math.py --target 1000000 --price 15000 --margin 0.6 --close 0.25 --show 0.7 --book 0.08 --optin 0.01
```

Semua kadar ialah **andaian** yang dia isi atau sahkan. Jangan reka angka sebagai fakta. Output: klien / bulan, consult, leads emel, views sebulan, dan views satu video (pada N video seminggu). Kalau views satu video yang diperlukan jauh atas 25k, masalahnya biasanya **tawaran** (harga terlalu rendah / margin nipis), bukan content: cadangkan naikkan tiket atau tambah tangga low-ticket → high-ticket dulu sebelum tambah video.

### Fasa 3. Positioning (lorong sendiri)
1. Senaraikan pesaing yang melayan pelanggan sama dan **bukti** mereka. Boleh kalahkan bukti mereka? Kalau tak boleh, cari sub-lorong di mana tiada sesiapa ada bukti lebih tinggi dari dia.
2. Roda positioning 7 hiris (diadaptasi): topik, angle / take, kedalaman (level 1-10), cerita sendiri, bukti, format visual, persona / delivery. Untuk setiap hiris: apa pesaing buat, di mana ruang kosong, cadangan untuk dia.
3. Tetapkan **level kedalaman**: pembeli kaya = level 4-6 / 10. Langkau content beginner dengan sengaja (views turun, nilai ICP naik).

### Fasa 4. Strategi content
1. **Piramid format**: fakta → penerangan → aplikasi → cerita. Tentukan di mana "garis merah" niche dia (sesak = fakta & penerangan dah mati). Default untuk niche sesak: mula di **aplikasi** (kes, senario "kalau aku kena bawa X dari kosong...") + penerangan level tinggi.
2. **Audience bullseye** 5 gelang (merah = ICP tepat → biru gelap = terlalu luas). Tulis setiap gelang untuk bisnes dia. Jangan sekali-kali buat content gelang biru gelap.
3. **Strategi 3-2-1** (7 video seminggu): 1 bucket luas (gelang 4) × 2 video, 2 bucket sempit (gelang 2-3) × 2 video, 1 "chaos agent" (apa-apa gelang 1-4, taruhan kreatif). Cadang 4-5 bucket sempit, 3-4 luas, 3 chaos; dia pilih; susun kalendar 7 hari.
4. **DCT**: topik dari **D**ata (bucket yang terbukti menang), angle dari **C**reativity (take non-obvious dia), format dari **T**ransposition (ambil format dari niche lain bila format niche sendiri tepu).
5. Setiap idea diuji: topic TAM besar? shock score take tinggi? ada 2 "momen mentol" (light bulb)?

Bila nak tulis script, serahkan ke skill `viral-content` (dan `social-video-scripts` untuk forex / Amway, peraturan niche menang).

### Fasa 5. Kepercayaan + bukti
- Tangga kepercayaan: endorsement hangat > bukti hasil (orang macam penonton) > demonstrasi keupayaan melalui insight non-obvious.
- Inventori bukti: apa yang 1-of-1 (nombor satu dalam apa-apa kategori, walau sempit)? Rancang "momen bukti" untuk dikumpul dalam 90 hari kalau tiada.
- "Infinity Stones": kumpul bukti merentas model bisnes yang pelanggan dia jalankan.
- Peraturan: tunjuk nombor dan hasil (jangan sorok), tapi **jangan reka**. Untuk forex: tiada janji profit / win rate (lihat `social-video-scripts/compliance.md`).

### Fasa 6. Distribusi milik sendiri (enjin emel)
- Tukar penonton dari platform sewa (IG, TikTok, YT) ke emel / komuniti secepat mungkin.
- **Satu video = satu lead magnet sejajar**: video tekan satu titik sakit → lead magnet ialah "plaster" untuk sakit yang sama (PDF pendek, checklist, Claude skill, video). Komen kata kunci (ManyChat) → emel → hantar.
- Lead magnet pendek, deskriptif, power words. "Satu butang, terus jawapan", bukan "PDF 40 muka".
- Funnel sejajar satu masalah: video → lead magnet → emel nurture → low-ticket → high-ticket, semuanya tentang masalah yang sama.
- Stack moden: short-form + long-form + emel; kedua-dua format masuk emel secara berasingan.

### Fasa 7. Ukur + audit
- Tiga metrik sahaja: views (kalau main trafik), followers bertambah, conversions (komen / emel / consult). Abaikan hook rate, skip rate dan lain-lain ("icing, not cake").
- Diagnosis video flop ikut urutan: topik tervalidasi? angle non-obvious? hook? (baru edit / delivery).
- Audit channel sendiri setiap 2 minggu; imbas niche sebulan sekali (`references/data-workflow.md`). Boleh jadikan tugas berjadual.

## Peraturan

- **Tak perlu bisnes spesifik untuk mula.** Kalau dia belum pilih bisnes, jalankan Fasa 0-2 dengan 2-3 senario tawaran (cth. servis done-for-you, coaching, produk digital) dan bandingkan matematik juta setiap satu.
- Jangan reka angka, testimoni atau bukti. Guna `[ISI SEBENAR]` / `[ANDAIAN: ...]`.
- Kadar conversion dalam matematik juta ialah andaian; tandakan sebagai andaian dan cadang cara mengesahkan (ujian 30 hari).
- Ini pelan strategi, bukan nasihat kewangan atau pelaburan. Jangan janji pendapatan.
- Hasil ialah **pelan** dalam format `templates/pelan.md`. Simpan dalam `plans/first-million/<slug>/<tarikh>-pelan.md` hanya bila dia lulus.
- Satu sampel dulu: bila buat kalendar, siapkan minggu 1 (7 video + 7 lead magnet) dan tunggu semakan sebelum jana bulan penuh.
