---
name: growth-interviewer
description: Langkah 1 Growth System (Kallaway "niche interviewer"). Temuduga 6 soalan untuk satu brand / niche dan hasilkan profile.md: avatar bernama, authority statement, pain points verbatim, dream outcome, unfair advantage, kata kunci pesaing, dan tekaan awal positioning 7 atribut. Guna bila dia kata "niche interviewer", "temuduga niche", "siapa avatar aku", "authority statement", atau mula growth-system untuk niche baru.
---

# Growth Interviewer (langkah 1)

Semua langkah lain bergantung pada fail ni. **Lebih dalam jawapan, lebih tepat sasaran** untuk pesaing, bucket, topik dan hook. Kallaway minta 5-10 minit jawapan terperinci; jawapan satu baris = hasil generik.

## Sebelum tanya

1. Tetapkan `slug` (brand-niche, cth. `therollers-forex`, `kaernaqib-personal`). Folder: `growth/<slug>/`.
2. Kalau `growth/<slug>/profile.md` dah ada: tunjuk ringkasan, tanya apa berubah sahaja.
3. Baca dulu apa yang repo dah tahu, jangan tanya semula:
   - The Rollers: `.claude/skills/social-video-scripts/references/brands/the-rollers.md`, fail character (`abang-g.md`, `arif.md`), `compliance.md`, niche forex.
   - Amway: fail niche amway.
   - Personal brand / bisnes lain: `plans/first-million/<slug>/` kalau ada.
   Isi jawapan draf dari sumber tu dan minta dia sahkan / betulkan.

## 6 soalan (satu blok pada satu masa)

1. **Konteks bisnes.** Apa yang dijual, siapa bayar, harga, apa yang buat paling banyak revenue, apa yang **tak** dibuat (cth. "muka sahaja, tiada BBL"). Matlamat content: views, follower, leads, atau jualan terus?
2. **Ujian kerusi.** Satu penonton sempurna duduk depan kau. Nama, umur, tempat tinggal, kerja / pendapatan, keluarga, apa dia dah cuba dan habis duit, apa dia percaya, apa dia takut, di mana dia scroll. Beri **nama** (cth. "Elizabeth, 52, Brentwood").
3. **Hasil impian.** Apa dia betul-betul mahu (perasaan / status / hidup), bukan ciri produk.
4. **Titik sakit.** Perkataan **sebenar** yang kau dengar dalam DM, komen, consult, group Telegram. Minimum 5. Ini jadi bahan topik, hook dan lead magnet.
5. **Authority statement.** Satu ayat: "Aku [buat apa] untuk [siapa] yang [situasi]". Cth. "Facial plastic surgery explained honestly for women who've spent years on injectables and are quietly wondering if it's time for something real."
6. **Kelebihan tak adil.** Apa yang kau ada / buat yang pesaing tak boleh dakwa tanpa menipu: pengalaman, bukti, akses, cara kerja, persona.

Tambahan ringkas (perlu untuk langkah seterusnya):
- **Kata kunci niche** 3-5 perkataan (BM + English) untuk cari pesaing.
- **Platform** utama (IG / TikTok / YT) dan akaun sendiri (handle + akaun Zernio).
- **Bahasa** content dan pasaran (Malaysia sahaja? Nusantara? global?).
- **Kekangan**: muka / faceless, siapa bercakap depan kamera, setting rakaman, editor, berapa video seminggu realistik.
- **Peraturan niche** (compliance).

Kalau dia tak pasti, tawar 2-3 jawapan draf untuk dia pilih (Kallaway sendiri guna Claude untuk deraf jawapan), tapi jangan reka fakta bisnes, angka atau bukti: `[ISI SEBENAR]`.

## Output: `growth/<slug>/profile.md`

Fail ni masuk git. **Angka bisnes dalaman** (harga dalaman, revenue, bilangan klien, margin) jangan tulis di sini: simpan dalam `growth/<slug>/data/private.md` (tak masuk git) dan tulis `[lihat data/private.md]` dalam profil. Untuk The Rollers ini wajib (CLAUDE.md: angka bisnes dalaman tak masuk repo).

```markdown
# Profil: <brand> (<niche>)
Dikemas kini: <tarikh>

## Bisnes
<jual apa, harga, revenue utama, apa yang TAK dibuat, matlamat content>

## Avatar: <Nama>, <umur>
<demografi, psikografi, kepercayaan, apa dah cuba, takut, di mana scroll>

## Hasil impian
## Titik sakit (verbatim)
- "..."
## Authority statement
> ...
## Kelebihan tak adil
1. ...
## Kata kunci pesaing
BM: ... | EN: ...
## Platform & akaun
## Kekangan rakaman
## Compliance

## Tekaan awal positioning (sebelum data pesaing)
| Atribut | Tekaan lorong kita |
|---|---|
| topik | |
| kedalaman | |
| bukti | |
| avatar | |
| penyampaian | |
| struktur | |
| visual | |
```

Tekaan awal = hipotesis sahaja; `growth-positioning` akan sahkan dengan data.

## Gate

Tunjuk profil, tanya: "Avatar dan authority statement ni betul?" Bila dia OK, commit fail dan teruskan ke `growth-watchlist`.
