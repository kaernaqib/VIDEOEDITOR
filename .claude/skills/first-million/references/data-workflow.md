# Workflow data (ganti Sandcastles dengan alat yang ada)

Kallaway guna Sandcastles + Claude MCP. Dalam setup ni, guna:

| Keperluan | Alat |
|---|---|
| Scrape video pesaing IG / TikTok + outlier score, kelas topik / hook / format | skill `growth-system` (langkah `growth-watchlist` → `growth-top50`); actor Apify dijalankan terus dengan `growth.py apify` (akaun `vivacious_zouave`; token disimpan dalam environment cloud, di PC `APIFY_TOKEN`). Plugin `content-outlier-analyzer` lama: hanya boleh guna actor yang ada dalam connector, jadi guna growth-system. |
| Transkrip + metadata YouTube / Shorts | connector YTPuller (`ytpuller_get_transcript`, `ytpuller_get_metadata`, `ytpuller_get_channel`) |
| Data post sendiri (IG / TikTok yang dah bersambung) | Zernio `analytics_get_analytics`, `analytics_get_post_timeline` (semak `accounts_list` dulu, ikut CLAUDE.md) |
| Muat turun TikTok | Apify melalui `growth.py apify` |

## Langkah

1. **Watch list**: 8-12 akaun (tier A: tepat ICP, tier B: bersebelahan), 10k-1M follower. Tanya dia sahkan senarai.
2. **Tarik video**: 3 bulan terakhir. Kira:
   - `outlier = views / purata views channel tu dalam 3 bulan sebelum video` (rolling)
   - `engagement = (likes + comments) / views`; buang < 2% (kemungkinan di-boost / brand deal)
   - had atas outlier (cth. 200x) untuk buang video awal channel kecil
3. **Tapis relevan**: buang lifestyle, topik luar tawaran, gelang biru gelap.
4. **Deep analyze 50-100 teratas** (transkrip): bucket topik, topik spesifik, take contrarian, fakta teras, hook verbatim + formula, format (struktur cerita), layout visual, CTA / lead magnet.
5. **Analisis pukal**: bucket topik ikut purata outlier, formula hook menang / kalah, format menang, ruang kosong dalam matriks format (struktur × visual), corak non-obvious.
6. **Senarai pendek**: setiap video teratas yang padan bucket yang dia lulus → dia tanda "ada take unik" atau langkau.
7. Hasilkan laporan sebagai **dynamic HTML** (Artifact) kalau dia nak visual; data mentah simpan dalam `D:\CLAUDE\kerja\first-million\<slug>\data\`.

## Rutin

- Channel sendiri: setiap 2 minggu (boleh `create_scheduled_task`). Soalan: video mana menang, kenapa, apa ulang, apa berhenti (cth. CTA / aset yang dah over-run), 7 idea batch seterusnya.
- Niche: sebulan atau 3 minggu sekali.
- Tanya data dengan soalan spesifik ("14 video, 2 menang, apa beza hook 12 yang lain?"), bukan "analyze".
