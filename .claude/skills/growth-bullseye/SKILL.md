---
name: growth-bullseye
description: Langkah 4 Growth System (Kallaway "bullseye builder"). Bina 5 gelang luas topik untuk avatar (gelang 1 ICP tepat hingga gelang 5 terlalu luas), cadang bucket topik sempit / luas / chaos, pilih campuran 3-2-1 (7 video seminggu), dan pelan batch 1 + cara imbang semula. Hasil bullseye.md + bullseye.json. Guna bila dia kata "bullseye", "content mix", "3-2-1", "berapa luas / sempit content aku", "bucket topik", "pelan 7 video", atau langkah 4 growth-system.
---

# Growth Bullseye (langkah 4)

Input: `profile.md`, `positioning.md` (lorong dipilih), `data/scored.jsonl` (untuk bukti bucket).
Output: `bullseye.md`, `bullseye.json`.

Masalah yang diselesaikan: terlalu luas = viral tapi salah orang, tiada jualan, algoritma keliru. Terlalu sempit = setiap video beberapa ribu views, tak cukup kredibiliti dan leads. Bullseye tentukan **altitud topik** yang betul.

## A. 5 gelang (tulis untuk avatar ni, spesifik)

| Gelang | Warna | Siapa | Guna |
|---|---|---|---|
| 1 | merah | ICP tepat (avatar bernama dalam profil) | terlalu sempit kalau semua video di sini; chaos sahaja |
| 2 | oren | sedar masalah, satu langkah dari tawaran | **bucket sempit** |
| 3 | kuning | pertimbang kategori tawaran | **bucket sempit** |
| 4 | biru muda | berminat dengan topik luas yang berkait | **bucket luas** |
| 5 | biru gelap | semua orang dalam kategori besar | **jangan sekali-kali** |

Contoh ilustrasi (The Rollers, forex; bukan data sebenar, sahkan dengan dia):
1. Lelaki 28-40, gaji tetap, dah buka akaun broker dan rugi 2-3 kali, cari mentor yang telus.
2. Orang yang dah cuba trading / signal group dan kecewa.
3. Orang yang pertimbang belajar trading.
4. Orang yang nak pendapatan kedua / literasi kewangan.
5. Semua content "duit / kaya / motivasi" → jangan.

Tulis gelang untuk niche dia, kemudian **gut check** dengan dia: gelang 1 betul? Gelang 5 memang terlalu luas?

## B. Cadang bucket topik

Bucket = tema berulang yang boleh hasilkan banyak video (cth. "filler reckoning", "kenapa setup kau gagal"). Sumber:
- Titik sakit verbatim dalam profil.
- Topik outlier pesaing tier A dalam `scored.jsonl` (lihat caption 30-50 teratas; kumpul jadi tema).
- Ruang kosong dari `positioning.md`.

Cadang:
- **5-6 bucket sempit** (gelang 2-3), setiap satu: nama pendek yang menarik, satu ayat apa, 3 contoh video, gelang, bukti dari data (akaun / outlier mana yang sokong, atau "ruang kosong").
- **3-4 bucket luas** (gelang 4): luas cukup untuk ratusan ribu views tapi masih bina kepercayaan ke arah tawaran.
- **3-5 idea chaos** (gelang 1-4, bukan bucket, sekali jalan): idea pelik / format eksperimen (cth. "muka $200,000": kos 15 tahun injectable item demi item; "kuliah cermin": lukis atas muka tanpa potong).

## C. Pilih 3-2-1

- 3 bucket: **2 sempit + 1 luas**. Seminggu 7 video = 2 + 2 (sempit) + 2 (luas) + 1 chaos.
- Cadang pilihan, tapi dia yang putuskan. Dia boleh minta "bagi lagi" atau brainstorm.
- Kalau dia tak mampu 7 seminggu: kekalkan nisbah (cth. 4 seminggu = 1 + 1 sempit + 1 luas + 1 chaos, atau buang chaos).

## D. Pelan batch 1 + imbang semula

- Jadual 7 hari: hari, bucket, gelang, idea video satu ayat (topik + angle). Topik sebenar akan diganti dengan Top 50 di langkah 5.
- Peraturan imbang semula selepas 2-3 batch (data coach): bucket dengan median outlier terendah dua batch berturut → ganti dengan bucket simpanan; bucket yang menang → tambah satu slot dari chaos. Chaos yang menang ≥ 2x → jadikan bucket.

## E. Output

`bullseye.md`: gelang, semua bucket calon (dengan bukti), 3-2-1 dipilih, pelan batch 1, peraturan imbang semula.

`bullseye.json` (dashboard + label untuk `analysis.jsonl`):
```json
{"updated": "YYYY-MM-DD",
 "rings": [{"n": 1, "who": "..."}, {"n": 2, "who": "..."}, {"n": 3, "who": "..."}, {"n": 4, "who": "..."}, {"n": 5, "who": "..."}],
 "buckets": [{"name": "...", "kind": "sempit|luas", "ring": 2, "what": "...", "examples": ["..."], "evidence": "...", "chosen": true}],
 "chaos": [{"idea": "...", "ring": 1}],
 "batch1": [{"day": 1, "bucket": "...", "idea": "..."}]}
```

Nama bucket dalam fail ni = label `bucket` dalam `analysis.jsonl` (langkah 5). Bucket yang tak dipilih tetap disimpan dengan `chosen: false` (simpanan).

Seterusnya: `growth-top50`.
