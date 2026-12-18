# Taksonomi bersama (semua skill growth-*)

Guna label ni tepat (huruf kecil, ejaan sama) dalam `analysis.jsonl`, supaya `growth.py` boleh kira. Kalau satu video tak padan, guna label terdekat dan tulis butiran dalam `notes`. Label baru dibenarkan hanya bila jelas berulang (≥ 3 video); tambah di sini.

## Medan `analysis.jsonl` (satu baris = satu video)

| Medan | Isi |
|---|---|
| `relevant` | `true` / `false`: video ni boleh bawa avatar kita ke tawaran kita? |
| `exclude_reason` | kalau false: `lifestyle`, `luar tawaran`, `gelang 5`, `brand deal`, `bukan bahasa sasaran`, `lain: ...` |
| `bucket` | bucket topik (dari `bullseye.json`; kalau belum ada, bucket bebas yang konsisten) |
| `topic` | topik spesifik satu ayat |
| `angle` | take non-obvious / contrarian satu ayat. Kalau tiada: `tiada (fakta biasa)` |
| `hook_spoken` | ayat pertama verbatim (0-3 s) |
| `hook_text` | teks skrin frame pertama verbatim (kosong kalau tiada) |
| `hook_type` | lihat senarai bawah |
| `structure` | lihat senarai bawah |
| `visual` | lihat senarai bawah |
| `pyramid` | 1-4 |
| `ring` | 1-5 relatif kepada avatar dalam `profile.md` |
| `proof` | bukti yang dipakai (nombor, hasil, before/after) atau `tiada` |
| `cta` | CTA / lead magnet / kata kunci komen, atau `tiada` |
| `power_phrases` | senarai 1-4 frasa paling kuat dalam hook (verbatim) |
| `notes` | apa-apa yang tak muat |

## `hook_type`

| Label | Contoh corak |
|---|---|
| `nombor transformasi` | "dari 0 ke 75k follower dalam 4 bulan" (hasil berubah, bukan kredensial) |
| `nombor kredensial` | "aku dah buat 13 tahun" (biasanya kalah) |
| `mekanisme bernama` | "lock-in zone", "kaedah 3-2-1" |
| `klausa mustahil` | "secara saintifik mustahil di-skip" |
| `ketagihan` | "penonton ketagih dengan content kau" |
| `benda baru` | "AI ni baru keluar dan ubah semua" |
| `konfrontasi` | "kau rugi sebab benda ni" (orang kedua, terus) |
| `negasi` | "berhenti buat X", "jangan Y" |
| `kesilapan` | "kesilapan paling besar trader baru" (framing takut / silap) |
| `soalan` | "kenapa 90% ... ?" |
| `bersyarat` | "kalau kau ..." (biasanya kalah) |
| `senarai` | "3 benda ..." |
| `tutorial` | "cara buat X dalam Y minit" |
| `cerita` | "tahun lepas aku hampir ..." |
| `kontras` | "semua orang buat X, aku buat Y" |
| `rahsia` | "benda yang tak ada orang ajar" |
| `suara penonton` | ayat sakit penonton dalam petikan atas gambar: “asyik mc trade xauusd” “sekali entry, floating ratus pips” (slideshow forex BM, Dis 2026) |

## `structure` (cara susun maklumat)

`kes kajian`, `masalah-penyelesaian`, `senarai`, `tutorial`, `cerita`, `a vs b`, `mitos`, `soal jawab`, `reaksi`, `hari dalam hidup`, `ramalan`, `breakdown` (bedah video / event orang lain).

## `visual` (cara tayang)

`talking head`, `slideshow foto + teks`, `klip podcast`, `green screen`, `rakaman skrin`, `skrin carta`, `b-roll vo`, `teks skrin sahaja`, `dua orang`, `tunjuk / lukis` (whiteboard, cermin, atas carta), `jalanan / temubual`, `pov`, `demo produk`.

`format` = `structure` × `visual`.

## `pyramid` (Kallaway)

1. **fakta**: senarai, ranking, tiada insight
2. **penerangan**: fakta + pendapat / breakdown
3. **aplikasi**: tunjuk cara guna untuk dapat hasil (kes, senario, "kalau aku kena bawa X dari kosong...")
4. **cerita**: pengalaman sendiri 1-of-1

Niche sesak: tahap 1 mati, tahap 2 hampir. Peluang = 3 dan 4.

## `ring` (bullseye)

1. ICP tepat (terlalu sempit kalau semua video di sini)
2. sedar masalah, satu langkah dari tawaran
3. pertimbang kategori tawaran
4. berminat dengan topik luas yang berkait (bucket luas)
5. semua orang dalam kategori besar → **jangan**: viral salah orang, algoritma keliru

## 7 atribut positioning (Kallaway)

1. `topik`: topik yang pesaing tak sentuh
2. `kedalaman`: topik biasa, tapi lebih dalam / lebih taktikal
3. `bukti`: cerita / klien / kes yang orang lain tak boleh dakwa tanpa menipu
4. `avatar`: hiris pasaran yang tak dilayan
5. `penyampaian`: suara, rentak, nada, persona
6. `struktur`: format cerita yang orang tak buat
7. `visual`: cara tayang yang orang tak buat (cth. lukis atas cermin / carta)
