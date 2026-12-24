# Copy dan CTA (langkah 2 dan 7)

Copy dulu, design kemudian. Dia lulus copy sebagai teks biasa sebelum satu baris HTML ditulis. Tukar ayat dalam teks murah; tukar selepas design mahal.

## A. Bahan (tanya sekali, bersama brief)
1. Siapa pembeli, dan situasi dia sekarang (ayat yang dia sendiri guna dalam DM / komen).
2. Tawaran: apa dia dapat, harga, tarikh / seat, jaminan sebenar kalau ada.
3. Kenapa pilih dia: bukti sebenar (hasil kerja, tahun, sijil, testimoni dengan izin).
4. 3 sebab orang tak jadi beli.
5. **Destinasi CTA:** WhatsApp (nombor), Telegram (username), borang (dihantar ke mana), atau checkout (link).
6. Trafik dari mana: ads (hook yang mana), organic, bio.

Tawaran masih kabur ("kursus saya", tiada harga atau hasil)? Kemaskan dulu dengan skill `first-million` (Grand Slam Offer). Copy cantik tak selamatkan tawaran lemah.
Bahan tiada: tulis `[ISI SEBENAR: ...]`. Jangan reka angka, testimoni, seat atau tarikh tutup.

## B. Satu halaman, satu tindakan
- Satu CTA utama, ayat sama di nav, hero, selepas bukti / harga, dan penutup. CTA kedua hanya untuk orang belum sedia ("Tengok jadual"), gaya lebih ringan.
- Hero sambung janji ads: kalau ads cakap "kelas 2 hari", headline cakap benda sama.

## C. Draf copy (hantar dalam chat, tunggu OK)
Tulis ikut seksyen; susunan ikut jenis halaman dalam `sections.md`.

| Seksyen | Tugas | Isi |
|---|---|---|
| Hero | "Ini untuk aku" dalam 5 saat | **3 pilihan headline**: hasil, situasi / masalah, tawaran terus. Sub 1-2 ayat (apa, untuk siapa). Butang. Satu fakta keras |
| Masalah | Pembaca rasa difahami | 2-4 situasi spesifik guna ayat dia, bukan menakutkan |
| Penyelesaian | Macam mana ia jalan | 3-4 langkah, bermula dari saat dia tekan butang |
| Apa dapat | Setiap ciri jadi manfaat | "Ciri, supaya [kesan pada dia]" |
| Bukti | Hilangkan ragu | Bahan sebenar sahaja; tiada, buang seksyen |
| Harga | Jelas, tiada kejutan | Harga, apa termasuk, apa tak termasuk |
| FAQ | Jawab bantahan | 5-8, mula dengan 3 sebab tak jadi beli |
| Penutup | Satu tolakan akhir | Tawaran satu ayat, butang, apa jadi lepas tekan |

**Butang** = kata kerja + objek ("WhatsApp untuk tempah", "Daftar kelas 19 Dis"). Bawahnya satu baris kecil yang buang ragu dan BENAR ("Balas dalam waktu pejabat"). Bukan "Hantar", "Klik sini", "Ketahui lebih lanjut".

**Semak sebelum hantar:** larangan copy dalam `anti-slop.md`; baca kuat, buang ayat yang pesaing pun boleh guna; setiap dakwaan ada bukti. Forex / Amway: ikut `.claude/skills/social-video-scripts/references/compliance.md` (tiada janji profit atau pendapatan, amaran risiko dalam footer).

Hantar: copy penuh + senarai `[ISI SEBENAR]` + headline cadangan. Ayat yang dia lulus dikunci: design ikut copy. Kalau tak muat, cadangkan potongan, jangan ubah senyap-senyap.

## D. Sambung CTA (selepas halaman penuh lulus)
Letak `data-cta="utama"` pada setiap butang CTA utama, `data-cta="kedua"` pada yang kedua.

| Destinasi | Cara | Perhatian |
|---|---|---|
| WhatsApp | `https://wa.me/60123456789?text=<mesej encoded>` | Kod negara, tiada `+`, sengkang atau 0 depan. Mesej siap tulis, sebut tawaran |
| Telegram | `https://t.me/<username>` | Channel, group atau admin: sahkan yang mana |
| Checkout | Link sebenar gerbang bayaran | Dia yang buat akaun dan bekalkan link; harga di page = harga di checkout |
| Borang | `<form action="..." method="post">` ke servis yang dia pilih | Nama + telefon sahaja kalau cukup; label, ralat sebenar, mesej berjaya HANYA selepas server sahkan; notis privasi (PDPA) |

- Link luar: `target="_blank" rel="noopener"`. Mesti link biasa (`<a href>`) yang jalan tanpa JS.
- Butang nav / hero boleh ke `#pricing` atau `#cta` kalau pembeli perlu baca dulu, asalkan seksyen tu ada butang ke destinasi sebenar.
- Telefon: butang ≥ 48px tinggi. Bar CTA melekat di bawah hanya untuk halaman panjang, dan tak menutup kandungan.
- Nombor / link belum ada: `[ISI SEBENAR]`, jangan letak nombor contoh.

**Tracking (hanya bila dia ada ID dan minta).** Satu event setiap klik: WhatsApp / Telegram `Contact`, borang berjaya `Lead`, checkout `InitiateCheckout`.
```html
<script>
document.addEventListener('click', e => {
  const a = e.target.closest('[data-cta="utama"]');
  if (a && window.fbq) fbq('track', 'Contact', { content_name: a.dataset.pos || 'cta' });
});
</script>
```
`Contact` = orang tekan, bukan orang mesej; terangkan beza ni bila lapor. Untuk tahu mesej dari page mana, letak kod pendek dalam mesej WhatsApp ("Hi, nak tempah (LP1)").

## E. Uji CTA (wajib sebelum kata "siap")
1. `node scripts/check_cta.mjs <fail.html>`: tiada FAIL.
2. Browser 390 dan 1440: buka setiap destinasi, sahkan nama akaun / nombor betul dan mesej terisi. JANGAN hantar mesej, borang atau bayaran sebenar.
3. Minta dia tekan sekali dari telefon sendiri dan sahkan mesej sampai. Belum dibuat = tulis "belum diuji hujung ke hujung" dalam laporan.

Artifact sekat skrip dan penghantaran ke luar: link boleh disemak, tapi pixel dan borang hanya boleh diuji pada site live.

## F. Live (hanya bila dia minta)
Tanya: domain ada? hosting mana? Cadangan paling ringkas untuk satu fail HTML: hosting statik (Cloudflare Pages, Netlify). Akaun, bayaran dan DNS dia buat sendiri; Claude sediakan folder dan langkah. Sebelum live: `<title>`, meta description, imej `og:image`, favicon, gambar dimampatkan. Selepas live: ulang bahagian E pada URL sebenar.
