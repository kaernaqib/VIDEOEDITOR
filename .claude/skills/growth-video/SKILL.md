---
name: growth-video
description: Fasa 2 Growth System (Kallaway "topic workflow"): satu topik jadi satu script siap rakam. Ambil topik dari top50.md / plan, kumpul brain dump jurucakap (voice note, teks, atau cerita dalam fail character), research video pesaing yang sentuh topik sama (growth.py research), tulis substance sheet, kemudian 3 hook bercakap + 3 hook teks dari bank hook dan 2 script (A: konteks jurucakap sahaja, B: dengan research), semak compliance. Guna bila dia kata "buat video hari X", "script untuk topik ni", "brain dump", "substance sheet", "workflow satu video", atau pilih satu topik dari Top 50 / pelan batch.
---

# Growth Video (fasa 2: satu topik → satu script)

Input: `growth/<slug>/` yang dah ada `profile.md`, `bullseye.json`, `top50.md` / `plan-*.md`, `hooks.md`, `data/`.
Output: `growth/<slug>/videos/<tarikh>-<slug-topik>.md` (satu fail satu video).

Prinsip Kallaway: AI tak boleh one-shot script yang lebih baik dari manusia. Sasaran 80-90%. Dia edit, versi dia masuk balik ke `hooks.json.approved` dan contoh script, ulang 20-30 kali sampai bunyi macam dia.

## Langkah

### 1. Topik
Ambil dari `plan-*.md` (hari N) atau nombor dalam `top50.md`. Tulis: bucket, gelang, jurucakap, video rujukan (akaun, outlier, link).

### 2. Brain dump jurucakap
Soalan kepada jurucakap (atau baca dari bahan yang dah ada): **"Apa yang kau tahu / percaya pasal topik ni yang orang lain tak tahu / tak percaya?"**
Sumber, ikut keutamaan:
1. Voice note / rakaman baru jurucakap untuk topik ni (transkrip guna faster-whisper dalam sesi, atau WhisperAI).
2. Bahagian "Cerita sebenar" dalam fail character (`social-video-scripts/references/characters/`).
3. Kalau tiada langsung: berhenti dan minta voice note 1-2 minit. **Jangan reka cerita atau pengalaman orang betul.** Jangan pinjam cerita satu jurucakap untuk jurucakap lain.

Petik ayat dia sendiri (betulkan ejaan sahaja).

### 3. Research (pangkalan video, bukan web)
```
python .claude/skills/growth-system/scripts/growth.py research growth/<slug>/data <kata kunci...> --min-match 2 -n 10
```
Kata kunci: 5-8 perkataan BM yang penonton guna (cth. "kena sl", "mc", "revenge", "tengok chart"). Kalau hasil < 3 video, kurangkan `--min-match` atau tambah sinonim. Kalau topik tiada langsung dalam data: tulis "ruang kosong" (itu bagus), dan tarik 5-10 video dari carian / hashtag kalau perlu bukti.

Catat: apa pesaing cakap, sudut mana yang menang / kalah, dan **apa yang takde siapa cakap**.

### 4. Substance sheet
- **Claim teras** (3-5, dari brain dump).
- **Take non-obvious**: satu ayat. Zon Goldilocks: tak obvious, tapi sebaik dengar terasa obvious.
- **2 momen mentol**: dua benda dalam video yang buat penonton "oh, betul jugak".
- **Fakta sokongan** (hanya yang benar: matematik, definisi, peraturan market). Bukan angka result.
- **Contoh / cerita** (sebenar, dari langkah 2).
- **Beza dengan pesaing** (dari langkah 3).
- **Jangan claim**: senarai benda dalam brain dump yang tak boleh masuk content (profit, angka student, cerita sensitif). Ikut `compliance.md`.

### 5. Hook
Baca `hooks.md` (bank) dan `hooks.json.approved` (versi yang dia suka). Tulis **3 hook bercakap + 3 hook teks skrin**, setiap satu bingkai / jenis berbeza. **Bahasa bercakap, bukan script** (contoh dia dalam `growth-system/SKILL.md`). Tanda bingkai yang dipakai (S1..S12, T1..T6). Elak perkataan yang kalah dalam bank (cth. "sifu" di ayat pertama, buka dengan "Lepas ...").

### 6. Dua script
- **Script A: konteks jurucakap sahaja.** Cerita dan ayat dia, struktur ringkas.
- **Script B: dengan research.** Tambah satu fakta / sudut dari langkah 3 yang menguatkan (bukan salin ayat pesaing).

Format: baris pendek, satu nafas satu baris; teks skrin dalam `[TEKS: ...]`, visual dalam `[VISUAL: ...]`. 30-45 s (lebih kurang 80-120 perkataan VO). Tutup dengan CTA satu ayat ke channel Telegram (ikut brand). Caption + disclaimer.

### 7. Semakan
- Hook faham dalam 2 saat tanpa bunyi?
- Bunyi macam orang bercakap? (baca kuat-kuat)
- Satu video, satu idea?
- Tiada janji profit / win rate, tiada angka result, tiada broker, tiada CTA deposit (`social-video-scripts/references/compliance.md`).
- Semua cerita / ayat jurucakap dari sumber sebenar (sebut sumber dalam fail).

### 8. Lepas dia semak
- Versi yang dia edit: simpan hook dalam `hooks.json.approved`; script lulus dalam `scripts/<niche>/<tarikh>-<tajuk>.md` (peraturan repo: script lulus sahaja).
- Cadang buat kad Agent Studio untuk video tu supaya masuk pipeline rakam / edit.
