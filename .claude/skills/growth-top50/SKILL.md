---
name: growth-top50
description: Langkah 5 Growth System (Kallaway "topic scanner" + "format finder"). Tapis video pesaing ikut outlier score dan relevan kepada avatar / bucket, deep analyze dengan transkrip (topik, angle, hook, struktur, visual, piramid, gelang), dan hasilkan dokumen Top 50 untuk dia tanda Ambil / Langkau, laporan bucket / hook / format, dan matriks format dengan ruang kosong. Guna bila dia kata "top 50", "topic scanner", "outlier", "topik apa nak buat", "format finder", "format apa jalan", atau langkah 5 growth-system.
---

# Growth Top 50 (langkah 5)

Input: `profile.md`, `bullseye.json`, `positioning.json`, `data/scored.jsonl`.
Output: `data/analysis.jsonl`, `top50.md`, `report.md`, `formats.md`.

Data paling bernilai = **topik yang dah menang untuk orang lain dalam niche**, kemudian diremix dengan angle / isi sendiri. Sebab: setiap niche ada bucket topik yang sentiasa menang (psikologi penonton purata sama), dan ada yang sentiasa kalah walau dibuat dengan baik.

## A. Tapis (murah dulu, mahal kemudian)

```
S=.claude/skills/growth-system/scripts/growth.py
python $S shortlist growth/<slug>/data/scored.jsonl -n 130
python $S stub growth/<slug>/data/scored.jsonl -o growth/<slug>/data/analysis.jsonl -n 130
```

Untuk 130 teratas, isi dulu **hanya** `relevant`, `exclude_reason`, `bucket` (dari caption + hook). Buang:
- lifestyle / vlog peribadi (kereta, cuti, keluarga) yang tak bawa ke tawaran;
- topik di luar tawaran (prosedur / produk yang kita tak buat);
- gelang 5;
- brand deal / iklan.

Tujuan: jangan bazir kos transkrip pada video yang tak relevan. Laporkan: "130 disaring, X layak, Y dibuang (sebab)".

## B. Transkrip untuk 50 teratas yang layak

Ikut urutan outlier. Sumber (`growth-system/references/data-sources.md`):
- YouTube: `ytpuller_get_transcript`.
- IG: `growth.py apify apify/instagram-reel-scraper` pada URL tu (`directUrls`, semak nama medan dengan `fetch-actor-details`) dengan `includeTranscript: true`.
- TikTok: subtitle dari scraper.
- Fallback: WhisperAI `transcribe_url`.

Beritahu kos dulu (≈ $0.05 seminit setiap video).

## C. Deep analyze setiap video (50)

Isi semua medan dalam `analysis.jsonl` ikut `growth-system/references/taxonomy.md`: topic, angle, hook_spoken (verbatim), hook_text, hook_type, structure, visual, pyramid, ring, proof, cta, power_phrases. Kerja dalam kelompok 10, tulis terus ke fail (jangan tampal 50 transkrip dalam chat).

Kalau sesi ada sub-agent dan dia setuju, bahagi 50 video kepada 5 agent (10 setiap satu) dengan taksonomi yang sama.

## D. Kira

```
python $S report growth/<slug>/data/analysis.jsonl -o growth/<slug>/report.md
python $S matrix growth/<slug>/data/analysis.jsonl --add-visual "<visual kelebihan dia, cth. lukis atas carta>"
```

## E. Output

### `top50.md`: dokumen utama

Pengenalan: julat tarikh, bilangan akaun, video disaring / layak / dianalisis.

| # | ★ | akaun | outlier | views | bucket | topik | angle | hook | format | piramid | link | Ambil? |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

- ★ = bucket yang dipilih dalam `bullseye.json` (`chosen: true`).
- Susun ikut outlier. Video yang dibuang disenaraikan di bawah (ringkas, dengan sebab) supaya dia boleh bantah.
- Kolum "Ambil?" kosong: dia isi `ya` / `langkau`.

### `report.md` (dari skrip) + 5 insight non-obvious

Tambah di hujung: 5 pemerhatian yang tak jelas, setiap satu dengan video spesifik sebagai bukti (cth. "hook nombor transformasi menang 3x berbanding nombor kredensial: #4, #9, #17"). Tanda hipotesis bila n kecil.

### `formats.md`: format finder

1. Matriks struktur × visual (dari `matrix`): di mana outlier tinggal, mana sesak, mana `· kosong`.
2. **Ruang kosong yang padan kelebihan dia** (dari `positioning.md` / `profile.md`): cth. "lukis atas carta: tiada siapa buat, dan dia memang mengajar dengan carta."
3. Cadang **2-3 format** untuk batch ni: 1-2 yang terbukti menang dalam niche + 1 ruang kosong yang dia ada kelebihan. Fasa awal boleh eksperimen lebih; lama-lama dia akan selesa dengan 1-2 format.
4. Untuk setiap format: 1-2 video contoh dari Top 50 untuk ditiru cara rakam (angle kamera, jarak, posisi teks skrin, rentak).

## F. Cara dia guna (terangkan bila serah)

Pergi satu-satu dari atas. Untuk setiap video tanya: **"Video ni relevan untuk avatar aku, dan aku ada benda berbeza / lebih baik / lebih padat nak cakap?"** Ya → Ambil. Tidak → langkau. Tak perlu ambil yang teratas; cukup **7 seminggu** ikut 3-2-1. Minggu depan, imbas semula dengan data baru.

Bila dia tanda Ambil: tulis `plan-<tarikh>.md` (7 slot ikut 3-2-1: hari, bucket, video rujukan, angle dia, format), dan untuk setiap satu cadang buat kad Agent Studio (stage awal) supaya masuk pipeline.

Seterusnya: `growth-hooks`.
