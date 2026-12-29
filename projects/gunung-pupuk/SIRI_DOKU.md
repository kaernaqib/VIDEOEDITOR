# Siri dokumentari TikTok: Gunung Pupuk (5 part)

25 Dis 2026. Ganti pelan 9 reel (dia kata terlalu banyak). Gaya sama dengan siri `gunung-baling-pulai`.
Narator AI ElevenLabs: **DakStone - Warm Malaysian Storyteller** (`A25nd4FfvMM8RUpuDPmV`, pilihan dia), `eleven_multilingual_v2`, speed 1.12.
VO satu part ~1,300 aksara (~1,000-1,300 kredit).

Render (dari `projects/gunung-pupuk`), `PUPUK_MUSIC` = fail lagu:
`python scripts/render_doc.py data/doc/partN.json <folder footage> <folder kerja> <out.mp4>`
Klip dirujuk ikut id dalam `data/clips.json` (P = Pupuk/Bubu 2024, G = Gap/Semangkok 2022). Subtitle bunyi asal: `data/doc/subs.json`.
Lagu: `music.cues` + `music.drop` (drop lagu jatuh tepat pada beat yang dipilih).

| Part | Cerita | Dari pelan lama | Ilmu (freeze / kad) |
|---|---|---|---|
| 1 | Kejar lautan awan: 11:44 malam, jeti, puncak 4:58 pagi, awan buka | 01 | Bukit atau gunung (had lama British 305 m lawan Pupuk 400 m); macam mana lautan awan jadi; 3 syarat kejar awan |
| 2 | TikTok atas puncak, turun, naik bot balik, durian, BBQ | 02 + 03 | Asal nama Gerik: bunyi dekan gigit akar buluh, Kampung Gerit |
| 3 | Gunung Bubu 619 m: 4x4, hujan, puncak gelap, maggi, awan "nak datang tapi tak sampai lagi" | 04 + 05 | Kenapa kadang lautan awan tak menjadi (sambung ilmu Part 1) |
| 4 | Turun ikut hutan lumut Bubu, "dilarang pijak" | 06 | Lumut: span hutan, simpan air berkali ganda berat keringnya |
| 5 | Kilas balik 2022: Gap + Ulu Semangkok, 2 puncak sekali jalan, kasut lumpur, makan | 07 + 08 + 09 | Hutan ikut ketinggian; penutup siri: jaga gunung |

## Sumber fakta

- Tinggi Pupuk 400 m, Bubu 619 m: papan tanda puncak dalam footage.
- Takrif gunung: USGS FAQ "What is the difference between mountain, hill, and peak". Tiada takrif rasmi; Ordnance Survey pernah guna 1,000 kaki, digugurkan sekitar 1920-an.
- Lautan awan: National Weather Service, Mountain/Valley Fog (weather.gov/safety/fog-mountain-valley) dan Radiation Fog.
- Nama Gerik: Pejabat Daerah dan Tanah Hulu Perak (pdtgerik.perak.gov.my). Raja Reman dengar bunyi pelik dari perdu buluh dekat Kuala Kenderong, rupanya dekan makan akar buluh; Kampung Gerit, jadi Grik, jadi Gerik.
- Lumut: PMC12430300 (2025), simpanan air 300-700% berat kering. Itu spesies kawasan separa gersang, BUKAN lumut Bubu; jangan sebut seolah-olah angka Bubu.
- JANGAN guna: "hutan 130 juta tahun" (tiada bukti saintifik kukuh), asal nama Pupuk (tak jumpa sumber), ketinggian Ulu Semangkok tanpa semak papan tanda (sumber bercanggah).

## Audio (25 Dis, komen dia: "bila orang bercakap, slow kan music")

Lagu mesti ~15 dB bawah suara bila narator ATAU orang dalam video bercakap: `vo_duck` 0.18, `speech_duck` 0.14. Suara asal yang perlahan dinaikkan dengan `vol` per klip.
`REMIX=ukur` cetak beza suara lawan lagu; `REMIX=<video siap>` tukar audio sahaja tanpa encode semula video.

## Status (25 Dis 2026)

- Part 1 LULUS, final 1080p di Zernio (`projects/gunung-pupuk-p1.mediaUrl`).
- Part 2-5 siap dirender, tunggu semakan. Skrip semua part dalam `scripts/build_parts.py` (ubah di situ, bukan terus dalam JSON; `subs.json` pun dibina dari situ).
- Lagu Part 2-5: `"cues": "auto"` + `drops` (beat yang kena drop). Ukur dulu guna `REMIX=ukur`; lagu mesti sekurang-kurangnya ~15 dB bawah suara.
- Elak: klip orang bersandar atas lumut (bercanggah dengan mesej Part 4), P046 9-19 s (skrin hampir gelap), freeze lebih ~6 s.
- Sumber tambahan: makan lepas hiking = ISSN nutrient timing 2017 (PMC5596471).
- **Warna (dia minta 25 Dis: hijau cantik, nampak premium):** `"grade": 1.0` dalam spesifikasi guna `scripts/grade_lut.py`. Sebahagian klip ialah HDR HLG (kebanyakannya Part 5) dan perlu LUT `hlg`; sebelum ini tak ditukar, jadi nampak pudar. Sampel = Part 4, tunggu kelulusan sebelum render part lain (termasuk Part 1 semula).
- **Transition + footage (dia minta 25 Dis):** klip guna `"tr": ["fade", 0.7]` (jenis xfade ffmpeg, saat); klip sebelum terus bergerak masa bertukar. Jangan guna shot yang nampak sama dua kali: P085/P086/P087 ialah 3 take shot yang sama, begitu juga P069/P070/P071 (lumut), P082/P084 (pokok condong), P066-P068, P072-P081.
- **Status 26 Dis:** Part 4 lulus, final 1080p di Zernio (kad `-p4`). Part 1, 2, 3, 5 dipotong semula ikut gaya sama, tunggu semakan. Belum dijadualkan. Semak masa tanpa render: `KIRA=1` pada `render_doc.py`. Klip melintang: tambah `penuh` dalam `VO_CLIPS`.
- **Status 27 Dis:** kelima-lima part LULUS, final 1080p di Zernio (`mediaUrl` pada kad `-p1` sampai `-p5`). Belum dijadualkan. Warna lumut teduh: ex `"lumut": 0-1` (`LUMUT` dalam `build_parts.py`, `grade_lut.lumut`).
- **Dijadualkan 29 Dis** ke IG @kaernaqib + TikTok @ceocarbo (Zernio 2, `externalId` AP-pupuk-pN, dokumen `autopost/pupuk-p1..p5`): 30 Dis 10:00 dan 14:00, 31 Dis 10:00 dan 14:00, 1 Jan 10:00.
