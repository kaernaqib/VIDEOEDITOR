---
name: story-sell
description: Rancang dan tulis konten storytelling yang convert untuk client (skrip reel ikut saat, hook, headline poster-frame, caption, pelan mingguan 5 mudah + 2 berat, pelan pelancaran 4S) berdasarkan framework Jun Yuh yang diperhalusi, profil client, dan data Zernio akaun tu. Juga bedah analytics akaun untuk cari hook/angle yang menang. Guna bila dia kata "tulis skrip", "idea konten", "content plan", "hook untuk video ni", "skrip untuk Abang G / Sir Arif", "The Rollers", "storytelling", "konten yang convert", "bedah analytics akaun", "launch produk", atau sebut nama client yang ada dalam folder clients/.
---

# Story-Sell

Enjin konten storytelling yang convert, untuk banyak client. Framework penuh (dengan label BARU/ULANG/CANGGAH/TAMBAH): `references/framework.md`. Senarai semak skrip: `references/checklist.md`.

## Prinsip (ringkas)

- Orang beli orang dulu. Cerita jual 3 benda: "ni aku", percaya, "kalau dia boleh, aku boleh".
- Setiap post = **Hook + Story (3P: Problem → Pursuit → Payoff) + Visual**.
- **Pursuit = produk.** Setiap skrip mesti tahu Pursuit tu menghala ke produk mana dalam tangga produk client.
- Format tiada pemilik, mesej ada. Ulang format yang menang, tukar mesej.
- Seminggu: 5 mudah (jangkauan, CTA lembut) + 2 berat (kepercayaan + convert, CTA keras).
- Jangan tiru angka/skala Jun. Akaun kecil guna bukti sosial yang jujur.

## Langkah

1. **Muat profil client:** `clients/<client>/profile.md`. Kalau tiada, salin `clients/_template/profile.md`, isi bersama dia. Jangan tulis skrip sebelum medan WAJIB diisi (suara/watak, tangga produk, sasaran convert, penonton, bank cerita minimum 3). Kalau bank cerita kosong, tulis konten mudah sahaja dan senaraikan soalan untuk watak.
2. **Data dulu (sekali sebulan, atau bila diminta):**
   - `mcp__Zernio__accounts_list` (cari ikut username; jangan guna ID tetap, lihat skill `autopost-zernio` untuk workspace).
   - `mcp__Zernio__analytics_get_analytics` (account_id, from_date 90-180 hari, sort_by views, limit 40, semua page). Fail besar disimpan ke tool-results: jalankan `python3 -I scripts/analyze.py <fail.json> [<fail2.json>...]`.
   - Label setiap post: jenis hook (7 jenis dalam framework), ada 3P?, mudah/berat, jenis CTA. Cari corak: post atas vs bawah ikut **follow/1k, share/1k, save/1k, purata tontonan**, bukan view sahaja.
   - Kemas kini bahagian "Data" dalam profil client (tarikh + dapatan utama).
3. **Pilih jenis kerja:**
   - *Skrip satu reel* → templat di bawah + senarai semak.
   - *Pelan mingguan* → 7 slot: 5 mudah + 2 berat, ikut 3 tiang client; setiap slot: tiang, watak, hook, Problem/Pursuit/Payoff (1 baris setiap satu), produk sasaran, CTA.
   - *Pelancaran produk* → 4S (framework §5). Sesuaikan tempoh dengan saiz akaun; Showcase dulu, jangan countdown kosong.
   - *Headline poster-frame* → 2 baris Impact (baris 1 ungu, baris 2 putih), ikut formula hook. Lihat skill `poster-frame-reel`.
   - *Caption autopost* → 3 pilihan A (hook), B (pendek), C (cerita 3P mini), setiap satu tutup dengan satu CTA. Lihat skill `autopost-zernio`.
4. **Semak** setiap skrip dengan `references/checklist.md`. Skor < 8/10 → tulis semula sebelum hantar.
5. **Satu sampel dulu.** Hantar SATU skrip / satu reel untuk dia semak sebelum buat batch (peraturan CLAUDE.md).
6. **Gelung belajar:** 7-14 hari selepas post, tarik analytics post tu, banding dengan purata akaun, catat dalam profil client (bahagian "Log ujian"): hook apa, menang/kalah, kenapa.

## Templat skrip reel 60-90 s

Tulis dalam bahasa dan gaya cakap watak (lihat profil). Format output:

```
WATAK: <nama>      JENIS: mudah | berat      TIANG: <tiang>      PRODUK SASARAN: <produk>
HEADLINE (teks atas skrin, 2 baris): <baris 1> / <baris 2>

[0-3 s]  HOOK
  Cakap:  ...
  Teks:   ...
  Visual: ... (aktiviti / sudut / visual bergerak)
[3-8 s]  Tunai janji hook (+1 baris kelayakan kalau perlu)
[8-20 s] PROBLEM: spesifik (tempat, angka, perasaan)
[~20 s]  HOOK SEMULA: ...
[20-50 s] PURSUIT: 2-3 langkah (inilah bayangan produk)
[~45 s]  HOOK SEMULA: ...
[50-70 s] PAYOFF + 1 ayat lapis raw
[akhir]  BUKTI (jujur) + SATU CTA: ...

CAPTION: ...
NOTA SHOOT: lokasi, prop, B-roll milik sendiri
```

Konten mudah boleh 15-40 s: hook → satu point → CTA lembut.

## Fakta tetap

- Output skrip simpan dalam `clients/<client>/scripts/YYYY-MM-DD-<slug>.md` (repo; tiada video).
- Kalau client dalam niche kewangan/trading: ikut bahagian "Pematuhan" dalam profil client. Tiada janji pulangan, tiada skrin profit sebagai umpan.
- Selepas ubah skill ni, salin ke `~/.claude/skills/story-sell/` (CLAUDE.md).
