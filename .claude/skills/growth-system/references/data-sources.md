# Sumber data (pengganti Sandcastles)

| Data | Alat | Nota |
|---|---|---|
| Reel IG pesaing | Apify `apify/instagram-reel-scraper` | **Perlu ditambah** ke connector Apify (mcp.apify.com → tambah actor → sambung semula connector). |
| Video TikTok pesaing | Apify `clockworks/tiktok-profile-scraper` (ada transkrip) atau `apidojo/tiktok-profile-scraper` (murah, tiada transkrip) | Sama, perlu ditambah. |
| Cari akaun ikut kata kunci | Apify `clockworks/tiktok-scraper` (`searchQueries`; semak `fetch-actor-details` untuk pilihan cari akaun), atau Google via `apify--rag-web-browser` ("site:instagram.com <kata kunci>") | rag-web-browser dah ada. |
| YouTube / Shorts | YTPuller: `ytpuller_get_channel`, `ytpuller_get_metadata`, `ytpuller_get_transcript` | Dah ada. Kadang-kadang `fetch_failed`: cuba semula kemudian. |
| Channel sendiri | Zernio: `accounts_list` → `analytics_get_analytics` / `analytics_get_post_timeline` | Dah ada. Semak workspace ikut CLAUDE.md (Zernio 1/2/3), jangan guna ID tetap. |
| Transkrip IG yang tiada | WhisperAI `transcribe_url` (URL video dari scraper) | Guna minit plan; untuk top 50 sahaja. |

Kalau actor tak wujud sebagai tool dalam sesi, **berhenti** dan beritahu dia untuk tambah actor tu dalam config Apify MCP di mcp.apify.com. Jangan cuba jalan lain.

## Input standard

**IG (`apify/instagram-reel-scraper`)**
```json
{"username": ["akaun1", "akaun2"], "resultsLimit": 50, "onlyPostsNewerThan": "<180 hari lepas, YYYY-MM-DD>",
 "skipPinnedPosts": true, "includeTranscript": false, "includeSharesCount": false}
```
Transkrip: jalankan semula pada URL top 50 sahaja dengan `includeTranscript: true`.

**TikTok (`clockworks/tiktok-profile-scraper`)**
```json
{"profiles": ["akaun1"], "resultsPerPage": 50, "oldestPostDateUnified": "<YYYY-MM-DD>",
 "excludePinnedPosts": true}
```
Subtitle / transkrip: `downloadSubtitlesOptions` (semak nilai yang sah dengan `fetch-actor-details`), hanya untuk top 50.

Simpan output mentah setiap run dalam `growth/<slug>/data/raw/<platform>-<tarikh>.json` (baca dataset ikut halaman, tulis ke fail; jangan tampal dataset besar dalam chat), kemudian `growth.py normalize`.

## Anggaran kos (tier FREE, Dis 2026; semak `fetch-actor-details` sebelum run)

| Item | Harga | Satu imbasan niche biasa |
|---|---|---|
| Reel IG | ~$0.0026 / reel | 12 akaun × 35 = ~420 reel ≈ **$1.10** |
| Video TikTok (clockworks) | ~$0.003 / video (+ $0.0013 penapis tarikh) | 400 ≈ **$1.70** |
| Video TikTok (apidojo) | ~$0.0003 / video | 400 ≈ **$0.12** |
| Transkrip IG / TikTok | ~$0.048 / minit setiap video | 50 × 1 min ≈ **$2.40** |
| YTPuller | kredit YTPuller | |

Satu imbasan penuh (satu platform + 50 transkrip) ≈ **USD 3-4**. Beritahu dia sebelum jalan; lebih $5 tanya dulu.

## Zernio → coach

`analytics_get_analytics` untuk akaun dia (IG + TikTok @therollersmy di Zernio 1). Simpan JSON → `growth.py normalize --platform zernio --handle <akaun>` → `score` (dengan `--min-eng 0` dan `--days 365`, kerana ni channel sendiri) → isi `analysis.jsonl` (bucket, hook, format dari caption / script yang diluluskan) → `growth.py coach`.
