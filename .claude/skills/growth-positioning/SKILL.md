---
name: growth-positioning
description: Langkah 3 Growth System (Kallaway "unique positioning builder"). Petakan setiap pesaing dalam watch list pada 7 atribut pembeza (topik, kedalaman, bukti, avatar, penyampaian, struktur, visual) dari video teratas mereka, cari ruang kosong, dan pilih lorong unik yang padan dengan kelebihan tak adil dia. Hasil positioning.md + positioning.json (data roda positioning). Guna bila dia kata "positioning", "lorong unik", "counter position", "beza aku dengan pesaing", "white space", atau langkah 3 growth-system.
---

# Growth Positioning (langkah 3)

Input: `profile.md`, `watchlist.json`, `data/scored.jsonl`.
Output: `positioning.md`, `positioning.json`.

Tujuan: tahu di mana niche sesak, di mana kosong, dan **gabungan 2-3 atribut** di mana kelebihan tak adil dia boleh isi ruang kosong. Lorong tak perlu sempurna hari pertama, tapi lebih jelas lorong, lebih laju membesar (kalau content bagus).

## A. Sampel setiap pesaing

Untuk setiap akaun tier A (dan tier B kalau masa cukup), ambil **5 video outlier tertinggi** dari `scored.jsonl` (bukan yang paling banyak views: outlier menunjukkan apa yang menang *untuk akaun tu*). Baca caption, dan transkrip kalau ada (YTPuller untuk YouTube; untuk IG / TikTok cukup caption + hook pada peringkat ni, transkrip penuh datang di langkah 5).

## B. Petakan 7 atribut (definisi: `growth-system/references/taxonomy.md`)

Untuk setiap akaun, tulis satu frasa pendek setiap atribut berdasarkan 5 video tu:

| Atribut | Soalan |
|---|---|
| topik | Topik apa dia ulang? Apa yang dia tak pernah sentuh? |
| kedalaman | Tahap piramid biasa (1-4)? Beginner atau advanced (level / 10)? |
| bukti | Bukti apa dia guna (nombor, klien, hasil sendiri, tiada)? |
| avatar | Siapa sebenarnya dia cakap? Umur, tahap, situasi |
| penyampaian | Nada, rentak, persona (serius, kelakar, abang, guru, kawan) |
| struktur | Struktur cerita yang paling kerap |
| visual | Layout visual yang paling kerap |

Kemudian untuk setiap atribut, rumus seluruh niche:
- **Sesak**: apa yang ≥ 50% akaun buat.
- **Kosong**: pilihan munasabah yang ≤ 1 akaun buat (sertakan sebab kenapa mungkin kosong: tiada siapa terfikir, atau susah dibuat, atau tak jalan).

## C. Pilih lorong

1. Padankan ruang kosong dengan **kelebihan tak adil** dalam `profile.md`. Ruang kosong yang dia tak boleh isi dengan jujur = buang.
2. Cadang **2-3 gabungan lorong** (cth. *avatar*: trader 35+ yang dah rugi + *bukti*: rekod sebenar trainer + *visual*: lukis atas carta). Untuk setiap satu: kenapa kosong, kenapa dia boleh menang, risiko.
3. Cadang satu **positioning statement** setiap lorong: "Satu-satunya [siapa] yang [buat apa] untuk [avatar] dengan [cara berbeza]."
4. **Counter-position** terhadap 2-3 pesaing terbesar tier A: "Dia buat X, kita buat Y."

## D. Output

`positioning.md`:
1. Jadual akaun × 7 atribut.
2. Setiap atribut: sesak / kosong.
3. 2-3 lorong + statement + counter-position.
4. Lorong yang dicadangkan (satu) dan kenapa.
5. Julat data: bilangan akaun, video, tarikh.

`positioning.json` (untuk roda positioning di dashboard nanti):
```json
{"updated": "YYYY-MM-DD", "attributes": ["topik","kedalaman","bukti","avatar","penyampaian","struktur","visual"],
 "accounts": [{"handle": "...", "tier": "A", "values": {"topik": "...", "kedalaman": "...", "...": "..."}}],
 "summary": {"topik": {"sesak": ["..."], "kosong": ["..."]}},
 "lanes": [{"name": "...", "attributes": {"avatar": "...", "visual": "..."}, "statement": "...", "why": "...", "risk": "..."}],
 "chosen": 0}
```

## Gate

Tunjuk lorong, minta dia pilih satu (atau gabung / ubah). Simpan pilihan dalam `positioning.json.chosen` dan kemas kini bahagian "Tekaan awal positioning" dalam `profile.md`.

Seterusnya: `growth-bullseye`.
