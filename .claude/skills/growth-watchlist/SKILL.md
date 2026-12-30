---
name: growth-watchlist
description: Langkah 2 Growth System. Kenal pasti pesaing (watch list tier A / B) untuk satu niche ikut profile.md, sahkan dengan dia, kemudian tarik video 180 hari terakhir (Apify IG / TikTok, YTPuller) dan kira outlier score. Guna bila dia kata "cari pesaing", "watch list", "competitor list", "siapa pesaing aku", "tambah akaun pesaing", atau langkah 2 growth-system.
---

# Growth Watchlist (langkah 2)

Input: `growth/<slug>/profile.md` (kalau tiada, jalankan `growth-interviewer` dulu).
Output: `watchlist.json`, `data/raw/*.json`, `data/videos.jsonl`, `data/scored.jsonl`.

## A. Cari calon (sasar 20-30 calon, pilih 8-15)

Guna semua sumber ni, gabung, buang ulangan:

1. **Akaun yang dia dah tahu.** Tanya dulu: "Ada akaun yang kau rasa pesaing / kau ikut / kau cemburu?"
2. **Kata kunci** dari profil:
   - Google: `apify--rag-web-browser` dengan `site:instagram.com <kata kunci>` dan `site:tiktok.com/@ <kata kunci>` (BM dan English).
   - TikTok search (`clockworks/tiktok-scraper`, kalau aktif).
   - YouTube: carian channel ikut kata kunci, kemudian `ytpuller_get_channel`.
3. **Graf "following"** (trik Kallaway): siapa yang pesaing tepat follow. Rakan seniche biasanya ada di situ.
   - TikTok, automatik: `clockworks/tiktok-scraper` dengan `{"profiles":["<satu akaun>"],"resultsPerPage":1,"maxFollowingPerProfile":100}`. **Satu profil satu run** (dengan banyak profil, actor cuma tarik following akaun pertama). Senarai ada dalam dataset `authorMeta.followDatasetUrl`, bukan dataset utama: ambil dengan `growth.apify_req("GET", "/datasets/<id>/items?clean=true&offset=..&limit=100")`. Kos ~$0.40 / 100 akaun.
   - Pilih akaun yang follow sedikit orang (< 400): senarai mereka lebih padat dengan rakan seniche. Akaun yang follow ribuan orang (cth. `danial.fx` 1,451) kebanyakannya rawak. Ujian 17 Dis: 100 following `danial.fx` = 4 akaun trading, tiada BM.
   - IG: minta dia buka profil, salin 5-10 handle yang relevan.
4. **Transposisi** (DCT): 2-3 akaun luar pasaran (cth. English / global) yang buat format menarik untuk avatar serupa. Masuk **tier B**, untuk idea format dan hook, bukan untuk topik tempatan.

## B. Tapis dan tier

Untuk setiap calon, catat: handle, platform, follower, kekerapan post, bahasa, siapa avatar dia, tawaran dia.

| Tier | Syarat |
|---|---|
| **A** | Bercakap kepada avatar yang sama (gelang 1-3) dengan topik berkait tawaran kita. 10k-1M follower. Post dalam 30 hari terakhir. |
| **B** | Bersebelahan: avatar sama tapi tawaran lain, atau topik sama tapi avatar lebih luas, atau akaun transposisi. |
| Buang | Selebriti / akaun gergasi (bukan epal-dengan-epal), akaun mati (> 60 hari tak post), akaun gelang 5, akaun yang hidup dari iklan berbayar. |

Sasaran: **8-12 tier A + 3-5 tier B**. Kurang dari 6 tier A: niche terlalu sempit atau kata kunci salah; tanya dia.

## C. Gate 1: sahkan senarai

Tunjuk jadual (handle, platform, follower, tier, kenapa, link). Tanya: tambah / buang siapa? Simpan `watchlist.json`:

```json
{"slug": "...", "updated": "YYYY-MM-DD", "accounts": [
  {"handle": "...", "platform": "ig", "url": "...", "followers": 52000, "tier": "A",
   "why": "avatar sama: trader baru 25-35, jual kelas", "lang": "ms", "status": "aktif"}
]}
```

## D. Gate 2: kos, kemudian tarik data

Dalam arahan bawah, `S=.claude/skills/growth-system/scripts/growth.py`.

1. Kira anggaran: bilangan akaun × ~35 video × harga actor (`growth-system/references/data-sources.md`). Beritahu dia. Lebih USD 5: tunggu "OK".
2. Jalankan scraper melalui `growth.py apify` (REST, token dah disimpan; input standard dalam `data-sources.md`), 180 hari terakhir, tanpa transkrip, dengan `--max-usd`:
   ```
   python $S apify apify/instagram-reel-scraper growth/<slug>/data/ig_input.json -o growth/<slug>/data/raw/ig-<tarikh>.json --max-usd 3
   ```
   YouTube: YTPuller.
3. Normalise dan skor:
   ```
   python $S normalize --platform ig -o growth/<slug>/data/videos.jsonl growth/<slug>/data/raw/ig-*.json
   python $S normalize --platform tiktok --append -o growth/<slug>/data/videos.jsonl growth/<slug>/data/raw/tiktok-*.json
   python $S score growth/<slug>/data/videos.jsonl -o growth/<slug>/data/scored.jsonl
   ```
4. Laporkan: bilangan video setiap akaun, berapa dibuang dan kenapa (output `score`), 5 outlier teratas. Akaun dengan < 5 video dalam tempoh: tanda `status: "sedikit data"`.

## Kemas kini kemudian

Watch list hidup: bila dia jumpa akaun baru, tambah ke `watchlist.json` dan tarik datanya sahaja (`normalize --append`, kemudian `score` semula). Imbas semula seluruh niche sebulan sekali.

Seterusnya: `growth-positioning`.
