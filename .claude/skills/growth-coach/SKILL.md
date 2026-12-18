---
name: growth-coach
description: Fasa 3 Growth System (Kallaway "content coach"): audit channel sendiri setiap 7 hari. Tarik post terkini (Apify profil TikTok + Zernio analytics untuk tempoh tonton / completion / follow), label setiap post ikut bucket / jenis hook / format batch semasa, bandingkan 7 terkini dengan sebelumnya, dan keluarkan laporan coach: apa naik, apa jatuh, buat lebih / kurang, imbang semula 3-2-1 untuk batch seterusnya, kemas kini outlier hook dalam hooks.json. Guna bila dia kata "coach", "audit channel", "minggu ni macam mana", "video mana menang", "batch seterusnya", atau bila tugas berjadual mingguan jalan.
---

# Growth Coach (fasa 3: setiap 7 hari)

Input: `growth/<slug>/` (profile, bullseye.json, plan-*.md, videos/, hooks.json, watchlist.json → `own.handle`).
Output: `growth/<slug>/coach-<tarikh>.md` + kemas kini `hooks.json.approved[].outlier`.

## 1. Tarik data channel sendiri

**Views (utama, boleh dijadualkan):** scrape profil TikTok sendiri, 60 post terakhir.
```
S=.claude/skills/growth-system/scripts/growth.py
echo '{"profiles":["<handle>"],"profileScrapeSections":["videos"],"profileSorting":"latest","resultsPerPage":60,"excludePinnedPosts":true,"proxyCountryCode":"MY"}' > growth/<slug>/data/own_input.json
python $S apify clockworks/tiktok-scraper growth/<slug>/data/own_input.json -o growth/<slug>/data/raw/own-<tarikh>.json --max-usd 0.5
python $S normalize --platform tiktok -o growth/<slug>/data/own_videos.jsonl growth/<slug>/data/raw/own-<tarikh>.json
python $S score growth/<slug>/data/own_videos.jsonl -o growth/<slug>/data/own_scored.jsonl --min-eng 0 --days 365
```
**Kualiti tonton (tambahan, kalau connector Zernio ada):** `accounts_list` (padan workspace ikut CLAUDE.md), kemudian `analytics_get_analytics` untuk akaun TikTok (dan IG), `from_date` = 14 hari lepas, `limit` 20. Ambil `views`, `igReelsAvgWatchTime` (ms), `completionRate`, `follows`, `shares`, `saves` setiap post. Padankan dengan post Apify ikut `platformPostId` = id video TikTok.

## 2. Label setiap post

Tulis `growth/<slug>/data/own_analysis.jsonl`: medan sama macam `analysis.jsonl` (`taxonomy.md`). Untuk post batch semasa, padankan caption / hook dengan `videos/*.md` dan `plan-*.md`: ambil bucket, jenis hook dan format dari situ. Post lain: label ikut jenis content (cth. promo event, testimoni, pengumuman brand, soalan relatable, lifestyle, live trade). Tanda `batch` (cth. `batch1-hari3`) untuk post dari pelan.

## 3. Kira

```
python $S coach growth/<slug>/data/own_analysis.jsonl --last 7
```
Tambah sendiri (dalam kod, bukan teka): median **views** ikut jenis / bucket (untuk channel yang tengah jatuh, outlier ikut purata 90 hari boleh mengelirukan, jadi tunjuk dua-dua), dan untuk post batch: completion rate, purata tempoh tonton ÷ panjang video, follow, share.

## 4. Laporan `coach-<tarikh>.md` (BM santai, pendek)

1. **Satu ayat minggu ni.** Naik ke turun, berbanding apa.
2. **Video terbaik dan terlemah** minggu ni: hook, bucket, views, completion. Kenapa (hipotesis).
3. **Ikut bucket 3-2-1:** jadual ringkas bucket → median views / outlier minggu ni vs sebelumnya.
4. **Buat lebih / buat kurang:** 2-3 benda setiap satu, dengan bukti.
5. **Imbang semula** ikut `bullseye.md` bahagian 5 (bucket terendah dua batch berturut → ganti; bucket menang → ambil slot chaos; chaos ≥ 2x → jadi bucket). Cakap terus apa batch seterusnya patut ubah.
6. **Hook:** tambah outlier sebenar ke `hooks.json.approved` untuk hook yang dah naik. Hook sendiri ≥ 2x jadi bingkai keutamaan dalam `hooks.md`.
7. **Soalan untuk dia** (kalau ada): cth. "Video Hari 3 tak naik: betul ke dah post ikut jadual?"

Sampel kecil: n < 3 setiap bucket = hipotesis, cakap terang-terang. Satu minggu bukan trend; keputusan buang bucket tunggu 2 batch.

## 5. Ritma

- Coach: setiap 7 hari (tugas berjadual; prompt dalam bahagian bawah).
- Imbas niche (watchlist + top50 + hooks): sebulan sekali, bukan setiap minggu.
- Lepas coach, kalau dia setuju: jalankan `growth-video` untuk batch seterusnya.

## Prompt tugas berjadual (rujukan)

> Jalankan skill growth-coach untuk growth/therollers-forex (repo kaernaqib/videoeditor). Tarik 60 post TikTok @therollersmy guna growth.py apify (token Apify disuntik oleh environment), label, kira, tulis coach-<tarikh>.md dalam BM santai, commit dan push ke branch kerja. Jangan post apa-apa ke social media. Ringkaskan 5 baris untuk dia di hujung.
