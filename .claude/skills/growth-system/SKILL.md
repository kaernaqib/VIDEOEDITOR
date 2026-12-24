---
name: growth-system
description: Sistem strategi content gaya Kallaway ("content growth system") yang ganti Sandcastles dengan alat sendiri (Apify, YTPuller, Zernio, WhisperAI). Skill induk yang jalankan 6 langkah berturut untuk satu niche: temuduga niche → watch list pesaing → positioning 7 atribut → bullseye + 3-2-1 → Top 50 outlier + format finder → bank hook. Guna bila dia kata "growth system", "content growth system", "macam Sandcastles", "kallaway workflow", "jalankan strategi content untuk <niche>", "/growth-system", atau nak mula strategi content dari kosong untuk mana-mana brand / niche.
---

# Growth System (orkestrator)

Asas Kallaway: **Claude + data social media**. Tanpa data video sendiri dan pesaing, Claude meneka dan hasilnya slop. Jadi setiap langkah di bawah bergantung pada data yang ditarik dan dikira dalam kod (`scripts/growth.py`), bukan pada ingatan Claude.

## Langkah (jalankan ikut urutan, satu langkah satu giliran semak)

| # | Skill | Input | Output dalam `growth/<slug>/` | Gate (dia sahkan dulu) |
|---|---|---|---|---|
| 1 | `growth-interviewer` | jawapan dia | `profile.md` | profil + avatar betul |
| 2 | `growth-watchlist` | profile | `watchlist.json`, `data/videos.jsonl`, `data/scored.jsonl` | senarai akaun + kos scrape |
| 3 | `growth-positioning` | watchlist + data | `positioning.md`, `positioning.json` | lorong yang dipilih |
| 4 | `growth-bullseye` | profile + positioning | `bullseye.md`, `bullseye.json` | 5 gelang + 3 bucket + chaos |
| 5 | `growth-top50` | bucket + data | `data/analysis.jsonl`, `top50.md`, `formats.md`, `report.md` | dia tanda Ambil / Langkau |
| 6 | `growth-hooks` | analysis (+ channel sendiri) | `hooks.md`, `hooks.json` | frasa / bingkai yang dia suka |

Kalau dia minta satu langkah sahaja, semak fail input langkah tu wujud; kalau tiada, jalankan langkah sebelumnya dulu (atau tanya input minimum).

Setiap langkah: baca `references/taxonomy.md` untuk label yang sama (bucket, jenis hook, struktur, visual, piramid, gelang). Label mesti konsisten merentas langkah supaya skrip boleh kira.

## Folder kerja

```
growth/<slug>/                 # slug = brand-niche, cth. therollers-forex
  profile.md                   # langkah 1
  watchlist.json               # langkah 2
  positioning.md / .json       # langkah 3
  bullseye.md / .json          # langkah 4
  top50.md, formats.md, report.md   # langkah 5
  hooks.md / .json             # langkah 6
  plan-<tarikh>.md             # pelan 7 video satu batch
  data/                        # TAK masuk git (.gitignore): raw/*.json, videos.jsonl, scored.jsonl, analysis.jsonl
```

Fail strategi (md / json kecil) masuk git supaya chat baru boleh sambung. Data mentah pesaing kekal dalam `data/`.

## Growth Studio (dashboard)

Artifact https://claude.ai/artifact/99KJySKXFbEv8F8G2GXbN7 (slug `41f257e2-cc81-4bee-8fd2-8f9386efd510`, salinan `tools/growth-studio/index.html`). Halaman baca dari db; Claude tulis, halaman cuma tulis pilihan dia.

| Dokumen db | Isi | Ditulis oleh |
|---|---|---|
| `n/<slug>` | `name`, `finding` (tajuk satu ayat), `figs` [{v,l}], `profile` {avatar, statement, platform, perWeek}, `next` | Claude, lepas setiap langkah |
| `n/<slug>/p/watch` | `meta`, `accounts` [{handle, tier, followers, why}] | growth-watchlist |
| `n/<slug>/p/pos` | `summary` {atribut: {sesak, kosong}}, `lanes`, `chosen` | growth-positioning |
| `n/<slug>/p/bull` | `rings`, `buckets` [{name, kind, ring, chosen, evidence}], `batch1` [{day, bucket, idea, speaker}] | growth-bullseye |
| `n/<slug>/p/top` | `rows` [{rank, handle, outlier, views, bucket, hook, angle, format, url}] | growth-top50 |
| `n/<slug>/p/fmt` | output `growth.py matrix --json` | growth-top50 |
| `n/<slug>/p/hooks` | `power_text`, `power_lose`, `spoken_frames`, `approved` | growth-hooks |
| `n/<slug>/p/videos` | `items` [{day, bucket, who, title, hook, doc, status}] | growth-video |
| `n/<slug>/p/coach` | `date`, `sentence`, `types` [{t, n, med}], `more`, `less` | growth-coach |
| `n/<slug>/p/feed`, `v0..vN` | semua video (420 satu dokumen) + info thumbnail | `studio.py` |
| `n/<slug>/p/tx`, `an`, `hk`, `chan`, `disc` | transkrip, breakdown, library hook, statistik channel, calon channel | `studio.py` |
| `n/<slug>/p/voice` | `brand`, `avatar`, `lane`, `style`, `examples`, `rules`, `speakers` [{id, name, how, facts}], `disclaimer`: bahan prompt untuk hook / script / audit dalam studio | Claude, dari profile + fail character |
| `c/<slug>` | video yang dia Ambil: {v<videoId>: true} | halaman |
| `sv/<id>`, `co/<id>` | simpanan dia (video, hook, script) dan koleksi | halaman |
| `bd/<videoId>`, `rp/<slug>__<handle>` | breakdown dan audit yang dijana dalam studio | halaman |
| `q/<slug>`, `long/<id>` | giliran permintaan (`pantau @x`, `breakdown <url>`, `transkrip <url>`), arahan panjang | halaman |
| `hk/<slug>` | bingkai hook yang dia "Suka": {S1: true} | halaman |
| `inbox/<id>` | resit hantaran (sama macam Agent Studio: tulis "diterima", "jalan", "siap" + note) | halaman + Claude |

Tulis dengan `db_write_files` dari fail dalam `growth/<slug>/data/gs/` (dalam working dir, bukan /tmp). Sebelum tulis langkah seterusnya, baca `c/<slug>` dan `hk/<slug>`: tu pilihan dia.
Butang dalam halaman hantar komen `[Growth Studio · <jenis> · <slug>]` dengan `Ref: inbox/<id>`: tulis status "diterima" dulu, buat kerja, balas dalam thread komen, kemudian "siap".

**Kemas kini data studio (v2, 24 Dis):** `python scripts/studio.py growth/<slug> --covers raw/tiktok-covers.json` buat semua fail feed. Thumbnail perlu link gambar yang segar: jalankan `apify clockworks/tiktok-scraper` dengan `postURLs` (200 video lebih kurang $0.60) dahulu, kemudian terbitkan `covers-<slug>.jpg` di sebelah `index.html`. `p/watch` dan `p/top` tak lagi dibaca halaman.
Permintaan `pantau`: tambah ke `watchlist.json`, tarik data, `score`, `studio.py`, tulis db. Beritahu kos sebelum tarik kalau besar.
Hook, script, breakdown, audit dan Tanya jalan terus dalam halaman (capability `sample`, guna akaun Claude dia).

## Skrip

```
S=.claude/skills/growth-system/scripts/growth.py
python $S normalize --platform ig|tiktok|yt|zernio -o data/videos.jsonl data/raw/*.json [--append]
python $S score data/videos.jsonl -o data/scored.jsonl          # outlier, tapis pinned / paid / engagement < 2% / > 180 hari
python $S shortlist data/scored.jsonl -n 130                    # jadual untuk Claude tapis relevan
python $S stub data/scored.jsonl -o data/analysis.jsonl -n 130  # rekod kosong untuk analisis
python $S report data/analysis.jsonl -o report.md               # bucket / hook / struktur / visual / piramid / gelang
python $S matrix data/analysis.jsonl [--add-visual "..."]       # format finder + ruang kosong
python $S powerwords data/analysis.jsonl --json hooks_pw.json   # frasa hook menang (lift)
python $S coach data/own_analysis.jsonl --last 7                # channel sendiri: terkini vs sebelum
```

Outlier = views ÷ purata views channel tu dalam 90 hari **sebelum** video (perlu ≥ 3 video sebelumnya; kalau tak cukup, purata channel). Ini bandingan epal-dengan-epal antara akaun kecil dan besar. `hit_rate` = bahagian video ≥ 2x.

## Sumber data

`references/data-sources.md`: actor Apify (IG, TikTok), YTPuller, Zernio, transkrip, anggaran kos dan apa yang perlu diaktifkan.

## Ritma (ikut Kallaway)

- **Strategi (langkah 1-6): sebulan sekali.** Langkah 1 cuma kemas kini kalau tawaran / avatar berubah.
- **Workflow topik: setiap video.** Pilih satu dari Top 50 → brain dump → hook / script (`viral-content`, forex / Amway: `social-video-scripts` menang) → edit (skill edit dalam repo).
- **Coach: setiap 7 hari.** Data post sendiri dari Zernio → `growth.py coach` → buat lebih / kurang batch seterusnya.

## Peraturan

- **Bahasa manusia, bukan bahasa AI.** Nama bucket, idea video dan hook ditulis dalam suara character brand tu (forex: `social-video-scripts/references/characters/` + `style/forex-house-style.md`: "abang kakak", "korang", kena SL, MC, floating, sauk, entry rasa-rasa). Laporan kepada dia pun BM santai macam bercakap: ayat pendek, kurang jadual dan istilah formal.
- **Hook kena bunyi macam orang bercakap, bukan script.** Guna "kitorang", "takde", "bukak", "gatal tangan", "relax je", soalan jawab sendiri ("Sebab apa? Sebab takde confirmation."). Jangan ayat skema macam "Kami tak sentuh langsung". Contoh yang dia tulis sendiri (18 Dis):
  - "Setup ni cantik gila. Tapi kitorang tak entry! Sebab apa? Sebab takde confirmation."
  - "SL nak kena cium, terus gatal tangan nak ubah SL. Tarik jauh sikit. Abang kakak sebenarnya takut apa?"
  - "Malam CPI semua orang FOMO nak entry. Kitorang relax je, bagi setup jalan dulu."


- Data awam sahaja. Jangan scrape akaun peribadi orang biasa.
- **Beritahu anggaran kos sebelum scrape.** Lebih USD 5: tanya dulu.
- Setiap laporan nyatakan julat tarikh dan bilangan video. Corak = hipotesis dari set data tu, bukan hukum. n < 3 = jangan buat kesimpulan.
- Jangan salin script pesaing. Topik terbukti + angle, isi dan suara sendiri.
- Tiada angka / testimoni / cerita rekaan: `[ISI SEBENAR]`. Forex: tiada janji profit / win rate (`social-video-scripts/references/compliance.md`); Amway: organic sahaja.
- Satu sampel dulu: tunjuk hasil setiap langkah dan tunggu dia sahkan sebelum langkah seterusnya.
