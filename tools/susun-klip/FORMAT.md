# Lima format dari satu kolam footage

Dibaca masa `[Agent Studio · Cadang video]` dan `[Agent Studio · Buat video]`. Satu kolam footage boleh jadi beberapa video dengan format berbeza. Format = isi dan susunan. Rupa datang dari `style`.

Medan `format` dalam cadangan dan kad: `education`, `bts`, `highlight`, `quote`, `meme` (lama: `vlog`, `dos`, `ba` kekal). Sebelum tulis teks, subtitle, VO atau caption, jalankan skill `humanizer`.

| format | Footage yang sesuai | style | Panjang |
|---|---|---|---|
| `education` | Orang bercakap menerangkan sesuatu, atau klip yang tunjuk langkah / keadaan sebenar | `utama` (ada cakap), `montage` (teks sahaja) | 45-90 s (vlog bercerita 60-120 s) |
| `bts` | Persiapan, bangun pagi, packing, setup kamera, silap, tunggu, penat | `utama` (ada cakap), `montage` (tiada cakap) | 60-120 s |
| `highlight` | Banyak klip cantik atau seronok, tak perlu cakap | `montage` | 30-60 s |
| `quote` | Pemandangan stabil, seorang diri, suasana tenang | `quote` | 7-15 s, atau 30-45 s |
| `meme` | Reaksi muka, benda tak jadi, jangkaan lawan realiti | `utama` atau `montage` | 7-20 s |

`montage` = skill `beat-montage`, `quote` = skill `cinematic-quote`. Peraturan "vlog 60-120 s, satu situasi penuh" kena pada video bercerita (education dan bts dari vlog), bukan pada highlight, quote dan meme.

## Masa cadang

1. Tengok semua klip dulu dan transkrip yang bercakap. Baru tentukan format.
2. Cadang format yang dia tanda dalam komen sahaja. **Footage tak cukup untuk satu format: jangan paksa.** Tinggalkan, dan beritahu dalam balasan apa yang kurang (contoh: "education tak boleh, tiada klip bercakap. Rakam 30 saat VO").
3. Setiap cadangan: `{id, title, format, style, length, why, on: true}`. `title` = hook yang orang nampak, bukan "Highlight 1". `why` = satu ayat: klip mana yang buat ia jadi (nombor klip) dan kenapa orang nak tengok.
4. Klip yang sama boleh masuk format lain, tapi **3 saat pertama setiap video mesti klip berbeza**. Elak dua video dengan cerita yang sama.
5. Susun ikut yang paling kuat dulu. Biasanya 1-3 video setiap format dah cukup.

## Resipi

### Education
- 0-2 s hook: soalan atau kesilapan yang orang selalu buat. 2-6 s kenapa penting. Kemudian 3 poin paling banyak, setiap poin ada klip yang tunjuk benda tu. Tutup dengan satu benda untuk dibuat.
- Fakta mesti dari apa yang dia cakap dalam footage atau yang dia bagi. Jarak, masa, kos, tahap susah yang tak pasti: `[ISI SEBENAR]`, tanya dia.
- Niche forex dan Amway: ikut `social-video-scripts` dan compliance.

### Behind the scene
- 0-2 s tunjuk hasil siap atau saat paling kacau dulu. Kemudian mula balik: persiapan → masalah → macam mana selesai → balik ke hasil.
- Kekalkan bunyi asal (`vol`) masa orang bercakap atau gelak. Jangan licin sangat; klip goyang dan tak sempurna boleh, asal faham apa jadi.
- Teks pendek ikut masa atau turutan ("4.10 pagi", "lupa bateri"), hanya kalau masa tu sahih dari metadata atau dia sahkan.
- Klip customer, student, skrin akaun, dokumen, nombor telefon: jangan guna tanpa izin dia.

### Highlight
- Ikut skill `beat-montage`: shot paling cantik dulu, potong ikut beat, drop 1 dan drop 2, tutup tenang.
- Teks 4 kali paling banyak. Bunyi asal hanya masa sorak atau gelak.

### Quote
- Ikut skill `cinematic-quote`. Satu idea satu video. Quote ditulis sendiri, kena dengan apa yang nampak dalam klip.
- Jangan letak nama orang terkenal pada quote kecuali sumbernya dah disahkan. Jangan ulang quote yang dah dipakai (semak kad lain).

### Meme
- Satu lawak sahaja: **setup** (teks atas, 2-3 s) → **punchline** (klip reaksi). Habis cepat selepas lawak, supaya orang ulang tengok.
- Bentuk yang jalan: jangkaan lawan realiti, "bila kau...", muka reaksi selepas ayat yakin, "cakap nak rehat 5 minit" → sejam kemudian.
- Guna footage dia sahaja. Tiada potongan filem, gambar meme atau muka orang lain dari internet.
- Lawak pada situasi, bukan pada rupa badan, bangsa, agama atau orang yang tak setuju dirakam. Orang lain jadi punchline: tanda dalam `why` supaya dia sahkan.
- Editor belum ada freeze frame dan trek SFX. Guna `punch` pada saat punchline dan bunyi asal. Kalau lawak perlukan SFX, beritahu dia ia dipasang masa render akhir guna skill `poster-frame-reel` (fail `_sfx/meme`, di PC).

## Masa buat

- Tulis `format` ke kad `projects/<id>-rNN` (sama dengan cadangan), supaya nanti boleh banding format mana yang jalan.
- Satu sampel dulu: yang pertama dalam senarai. Kalau dia tanda beberapa format, sampel seterusnya satu untuk setiap format baru, sebab lulus highlight tak bermakna lulus meme.
