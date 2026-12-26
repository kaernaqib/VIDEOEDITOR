# Siri dokumentari TikTok: 2 Gunung 2 Hari (Baling & Pulai)

18 Dis 2026. Ganti 6 reel + vlog panjang (dia kata terlalu banyak) dengan **5 part**.
Narator AI ElevenLabs: suara "Daud M – Deep & Confident Narrator" (Melayu), model `eleven_v3`.
Kunci API disimpan sebagai network secret persekitaran (host api.elevenlabs.io), bukan dalam repo.

Render: `python scripts/render_doc.py data/doc/partN.json <footage> <kerja> <out.mp4>`.
Yang ada dalam setiap part:
- hook di atas;
- VO dengan caption ikut perkataan (y 76%);
- bunyi asal untuk momen lawak (subtitle ayat sebenar);
- freeze frame + kad infografik untuk ilmu;
- lagu dijana ElevenLabs Music ikut bahagian (`music.eleven.sections`, setiap bahagian tamat pada `to_beat`, `gain` sendiri): adventurous masa mendaki, hopeful dan melonjak masa sampai puncak, piano reflektif masa freeze ilmu. Lagu turun sendiri bila VO bercakap. Epidemic Sound tak boleh dimuat turun (akaun tiada hak muat turun, 18 Dis);
- -14 LUFS.

## Status (18 Dis)

Part 1 v5 diluluskan sebagai gaya. Part 2-5 dirender dengan gaya sama dari `scripts/build_doc_specs.py`, dan menunggu semakan. Kad Agent Studio: `projects/aermlkblkw55kz2a097y-p1` hingga `-p5`. Footage dari Google Drive, jadi video siap disimpan dalam Google Drive (CLAUDE.md, 22 Dis): folder `FINAL · 2 Gunung 2 Hari (siri doku)` (https://drive.google.com/drive/folders/1a0KHi_iyweLvv6NRPE33njoog5P2oeoR) dalam folder sumber. Fail penuh (>7 MB, had connector) ada di storan Zernio; link dalam `LINK FAIL PENUH · 2 Gunung 2 Hari.txt` dalam folder tu, untuk disalin ke Drive dari PC. VO dan lagu dicache dalam folder kerja; kalau folder kerja baru, ia dijana semula guna kredit ElevenLabs.

## Jadual post (22 Dis)

Akaun: Zernio 2 (API zernio.com): IG @kaernaqib + TikTok @ceocarbo. Caption A (hook) untuk semua part, teks dalam kad Agent Studio (`captions`, `caption`). Fail penuh 1080p dari sesi cloud diupload ke storan Zernio.

| Part | Masa (MYT) | Zernio post |
|---|---|---|
| 1 | 24 Dis 10:00 | 6b2a009e488887291fa69914 |
| 2 | 24 Dis 14:00 | 6b2a00a49b61259330a3be94 |
| 3 | 25 Dis 10:00 | 6b2a00a9488887291fa69954 |
| 4 | 25 Dis 14:00 | 6b2a00ae9b61259330a3beca |
| 5 | 26 Dis 10:00 | 6b2a00b39b61259330a3bee1 |

## Status post (26 Dis)

Kelima-lima part dah keluar di IG @kaernaqib dan TikTok @ceocarbo ikut jadual. Kad Agent Studio p1-p5 ada stage `posted`, `postedAt` dan url setiap platform. Fail penuh dah disalin ke folder Drive FINAL oleh sesi PC.

| Part | Instagram | TikTok |
|---|---|---|
| 1 | https://www.instagram.com/reel/DhUFNq5hPZH/ | https://www.tiktok.com/@ceocarbo/video/7722684714355559732 |
| 2 | https://www.instagram.com/reel/DhUgwraRoSn/ | https://www.tiktok.com/@ceocarbo/video/7722746733058641158 |
| 3 | https://www.instagram.com/reel/DhWqFakN6Nv/ | https://www.tiktok.com/@ceocarbo/video/7723055808505810194 |
| 4 | https://www.instagram.com/reel/DhXFnJZTDEm/ | https://www.tiktok.com/@ceocarbo/video/7723117749123222802 |
| 5 | https://www.instagram.com/reel/DhZO55VBTKi/ | https://www.tiktok.com/@ceocarbo/video/7723426911229119764 |

## Pelan

| Part | Tajuk | Footage | Ilmu (kad / freeze) |
|---|---|---|---|
| 1 | Misi Gunung Baling | 01:33 pagi, warm-up, daki gelap, "kambing bakar", Gua Kambing, laut awan, papan 546 m | Trek CP2 Gua Kambing 224 m → CP3 376 m → puncak 546 m; **asal nama Baling**: mitos Raja Bersiong vs Ban Ling (Siam) = Kampung Kera |
| 2 | Atas Puncak Baling | Alhamdulillah, stop-motion, "sebelah sini Baling, sana Pulai", "macam mana nak live", tahniah, turun berhati-hati | Bukit batu kapur = gudang biodiversiti: ~14% flora Semenanjung ada di bukit batu kapur, ~21% daripadanya endemik; Baling & Pulai ~3 km |
| 3 | Carbo Loading & Malam Hujan | Carbo loading #1–#4, mantap, hujan lebat malam, "jadi tak jadi?" | Peristiwa Baling (Dis 1955): Tunku Abdul Rahman jumpa Chin Peng di Baling, rundingan damai tak berjaya |
| 4 | Gunung Pulai | Warm-up lagi, daki gelap licin + tali, "nak nampak muka", puncak 620 m, photoshoot → photobomb, kilas balik Baling | Gua Gunung Pulai: >100 artifak Paleolitik ~17,000 tahun; legenda Sang Kelembai di Gua Kelambu; Pulai perlukan guide + permit perhutanan |
| 5 | Jambatan Dah Roboh | Jambatan dihanyut, redah air, "swimming pool, intelligent people", terjatuh, carbo loading #5, driver siapa | Jambatan asal ke trailhead Pulai memang pernah dihanyut arus; kuari ancam Gunung Pulai, penduduk bantah sejak 2018 ("gunung bagai nyawa orang Baling"); penutup: jaga gunung, bawa balik sampah |

## Sumber fakta

- Nor Azlah Sham Rambely (2026), "Sejarah Baling: Kritikan terhadap mitos dan evolusi penempatan masyarakat", Applied History Journal of Merong Mahawangsa 4:105–121, UUM. Kandungan:
  - Ban Ling / Kampung Kera;
  - Raja Bersiong;
  - Peristiwa Baling 1955;
  - Masjid Tok Bandar di Gunung Pulai.
- Gunung Bagging, Pulai-Baling (2024). Kandungan:
  - ketinggian 546 m & 620 m;
  - batu kapur;
  - Gua Kambing CP2 224 m, CP3 376 m;
  - guide + permit;
  - jambatan trailhead dihanyut;
  - bunyi kuari;
  - enggang & siamang.
- Kosmo, "Gunung bagai nyawa orang Baling" (6 Mei 2024): bantahan kuari sejak 2018, 620 m.
- Sinar Harian: artifak ~17,000 tahun di gua Gunung Pulai (Jabatan Warisan Negara).
- Kosmo: legenda Sang Kelembai, Gua Kelambu.
- Clements et al. (2006), "Limestone Karsts of Southeast Asia: Imperiled Arks of Biodiversity", BioScience. Kandungan: 1,216 spesies, 14% flora Malaya, 21% endemik.

Tiada angka rekaan. Kalau sumber bercanggah, guna angka papan tanda dalam footage (546 M / 620 M).
