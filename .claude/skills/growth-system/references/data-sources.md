# Sumber data (pengganti Sandcastles)

| Data | Alat | Nota |
|---|---|---|
| Reel IG pesaing | Apify `apify/instagram-reel-scraper` | Jalankan melalui `growth.py apify` (REST). |
| Video TikTok pesaing | Apify `clockworks/tiktok-profile-scraper` (ada transkrip) atau `apidojo/tiktok-profile-scraper` (murah, tiada transkrip) | Sama, `growth.py apify`. |
| Cari akaun ikut kata kunci | Apify `clockworks/tiktok-scraper` (`searchQueries`; semak `fetch-actor-details` untuk pilihan cari akaun), atau Google via `apify--rag-web-browser` ("site:instagram.com <kata kunci>") | rag-web-browser dah ada. |
| Facebook Reels / video | Apify `apify/facebook-posts-scraper` (`startUrls` page, `resultsLimit`), `normalize --platform fb` | Ujian 25 Dis: 5 post $0.009, ada views tepat, like, komen, share. Jumlah like dalam `likes` (`topReactionsCount` ialah bilangan jenis reaksi). Transkrip belum tentu ada (0 daripada 4 video dalam ujian). Page awam sahaja; tak boleh cari ikut kata kunci (perlu link page: dari dia, atau carian web). Post bukan video dibuang sendiri. Engagement FB rendah: guna `score --min-eng 0.005`. `facebook-reels-scraper` tak bagi like / komen. |
| Ads pesaing FB / IG (Meta Ad Library) | Apify `apify/facebook-ads-scraper` (`startUrls` = link carian Ad Library: `country=MY&media_type=video&q=...` atau link page, `resultsLimit`) | Ujian 25 Dis: 10 ads $0.042. Ada link video, copy, CTA, tarikh mula, masih aktif, `collationCount`. TIADA views / spend untuk Malaysia, jadi outlier tak boleh dikira; susun ikut lama ads jalan. TikTok ads: actor pihak ketiga, belum diuji. Amway: rujukan sahaja, tiada ads. |
| YouTube / Shorts | YTPuller: `ytpuller_get_channel`, `ytpuller_get_metadata`, `ytpuller_get_transcript` | Dah ada. Kadang-kadang `fetch_failed`: cuba semula kemudian. |
| Channel sendiri | Zernio: `accounts_list` → `analytics_get_analytics` / `analytics_get_post_timeline` | Dah ada. Semak workspace ikut CLAUDE.md (Zernio 1/2/3), jangan guna ID tetap. |
| Transkrip IG yang tiada | WhisperAI `transcribe_url` (URL video dari scraper) | Guna minit plan; untuk top 50 sahaja. |

## Cara jalankan actor: REST terus (bukan connector)

Token Apify (akaun `vivacious_zouave`, plan SCALE) disimpan sebagai network secret untuk `api.apify.com` dalam environment cloud Default (17 Dis 2026); proxy suntik token secara automatik. Di PC, set `APIFY_TOKEN`. Jadi **mana-mana actor** boleh dijalankan tanpa ditambah ke connector:

```
python .claude/skills/growth-system/scripts/growth.py apify <actor> <input.json | 'JSON'> -o growth/<slug>/data/raw/<platform>-<tarikh>.json --max-usd <had>
```

Skrip mula run, tunggu, ambil dataset ikut halaman, tulis ke fail, dan cetak kos sebenar. Sentiasa beri `--max-usd` (had caj). Connector Apify (`mcp__Apify__*`) cuma untuk `search-actors` / `fetch-actor-details` (semak input dan harga) dan web browser.

Ujian 17 Dis: `apify/instagram-reel-scraper`, 3 reel, $0.001.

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

## Anggaran kos (harga tier FREE, Dis 2026; akaun kita SCALE jadi lebih murah, dan `growth.py apify` cetak kos sebenar)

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

## Cari channel IG / Facebook (pengajaran 28 Dis, niche growing-with-gab)

- IG: `apify/instagram-hashtag-scraper` (`resultsType: reels`, hashtag Malaysia) paling banyak bagi channel tempatan. `instagram-search-scraper` ikut kata kunci banyak bagi akaun mati / Indonesia. Handle TikTok jarang sama di IG: semak dengan `instagram-profile-scraper` (~$0.002 satu).
- Facebook: `facebook-search-scraper` `pages` boleh cari page ikut nama orang, tapi page forex Malaysia hampir tiada video organik (post lama, atau page ads sahaja). Semak dulu dengan `resultsLimit` kecil, dan guna baki kos untuk IG + tab Ads.
- `instagram-reel-scraper` bagi reel kolaborasi atas nama pemilik lain: tukar `handle` ikut `inputUrl` selepas `normalize`.
- Transkrip IG percuma: muat turun `audioUrl` terus lepas tarik (link luput), faster-whisper small dengan `language` dipaksa, `temperature=0`, `condition_on_previous_text=False`; tanpa tu ia tersangkut pada video muzik. Tamil small tak boleh dipakai: buang.
- Ads satu page: `ads.py pick --by-video` (copy sama, video lain), `tx --lang en` bila jurucakap Inggeris loghat Singapura / Malaysia.
