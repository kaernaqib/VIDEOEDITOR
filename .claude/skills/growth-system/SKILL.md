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

**Niche dan bisnes berasingan (v3, 24 Dis).** Niche = data yang distudy. Bisnes = siapa yang guna content. Mana-mana niche boleh dibaca untuk mana-mana bisnes, jadi jangan tulis nama, suara, CTA atau peraturan satu brand dalam `n/*` atau dalam kod halaman.

| Dokumen db | Isi | Ditulis oleh |
|---|---|---|
| `n/<slug>` | `name` (nama niche, bukan brand), `market`, `platform`, `count`, `updated`, `rel` (regex kata kunci untuk penapis "Relevan sahaja") | Claude |
| `n/<slug>/p/feed`, `v0..vN` | semua video (420 satu dokumen) + info thumbnail | `studio.py` |
| `n/<slug>/p/tx`, `an`, `hk`, `chan`, `disc` | transkrip, breakdown, library hook, statistik channel, calon channel | `studio.py` |
| `n/<slug>/p/hooks` | `power_text`, `power_lose`, `spoken_frames` | growth-hooks |
| `biz/<id>` | `name`, `own` (handle), `brand`, `avatar`, `lane`, `style`, `examples`, `cta`, `rules`, `disclaimer`, `together`, `speakers` [{id, name, how, facts}] | dia (borang dalam tab Niche & bisnes) + Claude |
| `st/<bizId>/p/profile` | {avatar, statement} | growth-interviewer |
| `st/<bizId>/p/pos`, `bull` | positioning; `rings`, `buckets`, `batch1` | growth-positioning, growth-bullseye |
| `st/<bizId>/p/videos` | `items` [{day, bucket, who, title, hook, doc, status}] | growth-video |
| `st/<bizId>/p/coach` | `finding`, `sentence`, `types` [{t, n, med}], `more`, `less` | growth-coach |
| `c/<bizId>`, `hk/<bizId>` | video yang dia Ambil {v<videoId>: true}; bingkai hook yang dia Suka {"<slug>:S1": true} | halaman |
| `cta/<bizId>` | `l`: maksimum 8 CTA yang dia tulis sendiri. Item kalendar, `sv/` dan `mem` boleh ada `ad` {g tujuan, o tawaran, l low/mid/high} dan `cta` |
| `cal/<bizId>` (kalendar pertama) + `cal/<bizId>/k/<id>` (kalendar seterusnya) | satu bisnes banyak kalendar: `name`, `formats` [{name, how, why, from}], `items` [{d, f, ref, topic, hook, text, goal, script, done}], `refs` (salinan video contoh), `doc` (link Google Doc), `len`, `spk`, `niche`, `at` | halaman |
| `sv/<id>`, `co/<id>` | simpanan (script ikut `biz`; video dan hook dikongsi) dan koleksi | halaman |
| `bd/<bizId>__<videoId>`, `rp/<bizId>__<handle>` | breakdown dan audit yang dijana dalam studio | halaman |
| `q/main`, `long/<id>` | giliran permintaan (`pantau @x (niche <slug>)`, `breakdown <url>`, `transkrip <url>`), arahan panjang | halaman |
| `inbox/<id>` | resit hantaran: tulis "diterima", "jalan", "siap" + note | halaman + Claude |

**Komen "Buat hook + script ikut video ni: <link>"** (video yang belum ada dalam studio; yang dah ada, halaman buat sendiri dalam tab Script): tulis resit, tarik satu video (TikTok `postURLs`, IG `directUrls`; `--max-usd 0.5`, kos sebenar bawah $0.01) + transkrip, ambil mekanisme sahaja (bukan ayat), tulis 5 hook + script penuh ikut `biz/<id>`, simpan ke `sv/<id>` {biz, kind:"script", title, text, col:"", at}, kemudian `siap`.
**Komen "Tambah niche baru: X"**: tulis resit, bagi anggaran kos Apify dan tunggu dia setuju, buat `growth/<slug>/watchlist.json` (guna hashtag dan carian niche tu, medan `own` kosong), tarik, `normalize`, `score`, analisis 40-60 teratas, `studio.py growth/<slug> --lang <kod>`, tulis `n/<slug>` + `p/*`, terbitkan `covers-<slug>.jpg`. Platform boleh lebih dari satu (TikTok, Instagram Reels, Facebook Reels, YouTube Shorts); "Channel setiap platform" ialah bilangan untuk setiap satu, jadi bagi anggaran kos ikut platform. `normalize` satu platform sekali dengan `--append` ke `videos.jsonl` yang sama; nama akaun yang sama di dua platform jadi `nama (IG)` / `nama (YT)` / `nama (FB)`, tulis nama tu juga dalam `watchlist.json`. Platform selain TikTok: baris feed bawa medan `u` (link penuh). Niche produk / brand (skincare, supplement): guna `score --keep-promo`, sebab brand tanda hampir semua video sebagai promosi (`isAd`); yang ditaja (`isSponsored`) tetap dibuang. Jangan analisis ikut outlier semata-mata: tapis topik niche dulu, creator selalu naik dengan video travel / cerita keluarga.
**Komen "Buat strategi untuk bisnes X"**: baca `biz/<id>`, `c/<id>`, `hk/<id>`, jalankan langkah positioning dan bullseye atas niche yang disebut, tulis ke `st/<bizId>/p/*`.

**Kemas kini data studio (v2, 24 Dis):** `python scripts/studio.py growth/<slug> --covers raw/tiktok-covers.json` buat semua fail feed. Thumbnail perlu link gambar yang segar: jalankan `apify clockworks/tiktok-scraper` dengan `postURLs` (200 video lebih kurang $0.60) dahulu, kemudian terbitkan `covers-<slug>.jpg` di sebelah `index.html`.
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

## Tab Ads (Meta Ad Library)

1. Bagi anggaran kos, kemudian `growth.py apify apify/facebook-ads-scraper adsN.json -o raw/ads-<nama>N.json` (~USD 0.004 satu ads; tapis `start_date[max]` supaya dapat yang dah lama jalan). Kata kunci umum bagi banyak ads tak berkaitan: guna beberapa kata kunci BM.
2. `scripts/ads.py pick growth/<slug> --rel ... --drop ...`, terus `media` (link luput), `tx` (faster-whisper, percuma), tulis `data/ads_an.json` ({id: {hook_spoken, hook_type, topic, angle, structure, notes, claim}}; hook dibersihkan ikut maksud, `claim` = ayat yang tak patut ditiru), `build`.
3. `db_write_files` ke `n/<slug>/p/ads` + `publish_files` `ads-<slug>.jpg`.

Lama jalan cuma petanda, bukan bukti untung. Amway: ads untuk rujukan organik sahaja.
