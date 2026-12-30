---
name: viral-content
description: Cipta script video viral (Reels, TikTok, Shorts) untuk APA-APA niche dan APA-APA character, lengkap dengan hook, struktur badan, teks skrin dan pelan editing. Berasaskan analisis ~1,000 hook viral (7 kategori, 40 archetype) dan 3 struktur storytelling, serta framework Jun Yuh (Creator Vision, 3P, story selling, launch 4 fasa). Guna bila user minta "content viral", "hook viral", "script reels/tiktok", "idea video", "content calendar organic", "content yang convert", "launch", "grow account", "naikkan follower", "signature series", "trial reels", atau taip /viral-content, untuk niche apa pun (F&B, kecantikan, fitness, hartanah, coaching, forex, Amway, kedai, servis, personal brand).
---

# Viral Content

Skill umum untuk hasilkan video short-form yang direka untuk tahan scroll dan ditonton sampai habis.
Tak terikat pada satu niche atau character. Untuk forex (The Rollers: Abang G, Sir Arif) dan Amway, guna kedua-dua skill: `social-video-scripts` pegang peraturan niche, house style, character dan kempen; skill ni tambah enjin hook, struktur, story selling, launch dan editing. Kalau bercanggah, peraturan niche menang.

## Fail rujukan

| Fail | Bila baca |
|---|---|
| `references/hook-archetypes.md` | **Setiap kali.** 40 archetype hook dalam 7 kategori: formula BM, kenapa jalan, format video dan gaya editing yang padan |
| `references/body-structures.md` | **Setiap kali.** Struktur badan (storytelling, edu, comparison, demo, series) dan teknik retention |
| `references/editing-styles.md` | Bila tulis pelan editing / brief untuk editor. 10 resipi editing + peraturan teks skrin, caption, audio |
| `references/creator-vision.md` | Bila rancang batch / calendar untuk satu character, atau idea dah kering. Framework Jun Yuh: mesej → 3 tiang (skill, perspektif, lifestyle) + lapisan cerita, avatar, lombong cerita (roda LIFE, 3 kedalaman, sudut), kajian format 3×3, nisbah usaha 5:2 |
| `references/story-selling.md` | Bila objektif leads / jualan / launch / event. 3P versi jualan (usaha = tawaran), CTA kata kunci, launch 4 fasa (tunjuk → kunci → jual → skala), semakan identifikasi-kepercayaan-keyakinan |
| `references/grow-account.md` | Bila objektif follower / grow account, bina siri, atau uji trial reels. 5 tuas (kualiti, mengajar, kredibiliti, signature series, trial reels) + pelan 30 hari |
| `references/kajian-jadyncsmith.md` | Bila nak format siri mengajar, DITL kerja, skit teks pendek, atau gaya cakap "kawan yang tahu". Kajian 90 reel: 6 format, 7 hook, cara bercakap, strategi trial, bank idea |
| `templates/output.md` | Format output |

Rujukan luar (kalau perlu contoh asal): PDF "1,000 Viral Hooks (PBL)" dalam Google Drive user, fail ID `1JH3O0hHLbQt81R7dNQruZYp1jxT95B--`. Setiap hook ada link reel Instagram. Claude boleh baca link, tapi tak boleh tonton reel.

## Input (tanya hanya yang tiada; selebihnya guna default)

| Input | Default |
|---|---|
| Niche + produk/servis | **Wajib**, tanya kalau tiada |
| Character / jurucakap | Kalau ada fail dalam `.claude/skills/social-video-scripts/references/characters/`, baca. Kalau character baru: tanya ringkas (kata ganti diri & penonton, nada, satu cerita sebenar) atau guna suara neutral |
| Audience | Orang awam yang berminat dengan niche tu |
| Objektif | Views / follow (organic). Leads / jualan hanya kalau user sebut |
| Platform & durasi | TikTok / Reels, 20–45s |
| Bahasa | BM santai, selit English yang orang Malaysia memang guna |
| Bilangan | 5 script, setiap satu kategori hook yang berbeza |
| Setting shoot | Tanya dulu kalau user nak shoot sendiri (cth. office sahaja, rumah, kedai). Pelan editing ikut apa yang boleh dirakam |

## Workflow

1. **Brief.** Kumpul input di atas. Kalau niche ada peraturan khas (forex, Amway, kesihatan, kewangan), baca `social-video-scripts/references/compliance.md` dan fail niche berkaitan.
2. **Pilih archetype.** Dari `hook-archetypes.md`, pilih archetype yang sesuai dengan niche + objektif. Untuk batch, campur kategori (contoh 5 script: Educational, Storytelling, Myth busting, Comparison, Authority/Day in the life). Jangan guna archetype yang sama dua kali dalam satu batch.
3. **Tulis hook.** Isi formula dalam suara character. Hook = ayat pertama (0–3s) + teks skrin + visual frame pertama, disusun serentak (lihat "Susun hook" dalam `hook-archetypes.md`). Hook mesti sentuh kesakitan/keinginan avatar. Beri 3 variasi hook setiap script untuk A/B test.
4. **Pilih struktur badan** dari `body-structures.md` yang padan dengan archetype. Kalau ragu, guna **ST4 3P** (masalah → usaha → hasil). Letak satu open loop dan payoff di hujung. Objektif jualan: ikut `story-selling.md` (usaha = tawaran, CTA kata kunci di hujung).
5. **Tulis script** ikut `templates/output.md`: jadual masa, VO, teks skrin, visual, arahan editing.
6. **Pelan editing** dari `editing-styles.md`: resipi, pacing, teks skrin, B-roll, audio, caption.
7. **Semak** (jalankan juga skill `humanizer`):
   - Hook faham dalam 2 saat tanpa bunyi (teks skrin cukup sendiri)?
   - Ada sebab untuk tonton sampai habis (open loop / payoff / senarai bernombor)?
   - Satu video, satu idea?
   - Buka dengan masalah / perjuangan, bukan flex kejayaan?
   - Objektif jualan: lulus semakan identifikasi → kepercayaan → keyakinan (`story-selling.md` bahagian 6)?
   - **Tiada angka, testimoni, result, "before/after" atau cerita yang direka.** Guna `[ISI ANGKA/CERITA SEBENAR]`. Hook Authority dan Storytelling paling berisiko; jangan isi sendiri.
   - Niche berperaturan: ikut compliance (contoh: Amway tiada ads, tiada claim kesihatan; forex tiada janji profit).
8. **Label** setiap script: `[NICHE] › [CHARACTER] › [KATEGORI HOOK › ARCHETYPE] › [PLATFORM] › [DURASI]`.

## Mod lain

- **"Gaya jadyn" / siri mengajar dengan shot list dan angle** → load skill `content-jadyn`; skill ni bagi archetype hook dan struktur cerita. Kalau tak dipasang, guna `references/kajian-jadyncsmith.md`.
- **"Bagi idea / hook je"** → senarai hook (archetype + ayat + teks skrin + visual frame pertama), tanpa script penuh.
- **Launch / event / produk baru** → `story-selling.md` bahagian 5: rancang content ikut 4 fasa (tunjuk → kunci → jual → skala) dengan tarikh, kemudian script untuk setiap fasa.
- **"Grow account" / "naikkan follower"** → `grow-account.md`: ayat kredibiliti, satu signature series (10 episod), ujian trial reel, ukur follow ÷ 1,000 views.
- **Idea dah habis** → lombong cerita (`creator-vision.md` bahagian 5: roda LIFE × 3 kedalaman × sudut) dan matriks idea.
- **Content calendar** → mula dengan kad Creator Vision character (`creator-vision.md`; kalau fail character belum ada kad, isi dulu). Imbangkan tiang skill / perspektif / lifestyle + cerita, dan nisbah usaha rendah : tinggi = 5 : 2 seminggu. Kemudian jadual (tarikh, kategori, archetype, hook, format), kemudian script untuk yang dipilih. Seimbangkan: ~40% Educational, ~25% Storytelling, ~15% Myth busting/Comparison, ~10% Authority, ~10% Day in the life/Random.
- **"Ubah video/script sedia ada jadi viral"** → kenal pasti archetype yang paling dekat, tulis semula hook + 3 saat pertama, tambah open loop, cadang pelan editing.
- **Series** → guna archetype S6/D3 (Day N), tetapkan format tetap supaya penonton kenal.

## Gaya bahasa

- Ayat pendek, macam bercakap. Satu nafas satu ayat.
- Teks skrin maksimum ~7 perkataan sebaris, 2 baris.
- Hook English dalam PDF ialah corak, bukan ayat untuk diterjemah terus. Tulis semula ikut cara orang Malaysia bercakap.
